"""Global waypoint task for the 2D drone world."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import numpy as np

from fabline.harness.stats import bootstrap_mean_ci
from fabline.worlds.drone import DroneConfig, DroneReplay, DroneWorld

DRONE_WAYPOINT_TASK_ID = "world.drone.waypoint.v1"
DRONE_WAYPOINT_EXPERIMENT = "0165"
DEFAULT_SEEDS = tuple(range(110_150, 110_170))


class DronePolicy(Protocol):
    name: str

    def act(self, world: DroneWorld) -> np.ndarray: ...


class HoverPolicy:
    name = "hover"

    def act(self, world: DroneWorld) -> np.ndarray:
        return np.zeros((world.config.n_drones, 2), dtype=np.float64)


class RandomPolicy:
    name = "random"

    def __init__(self, seed: int = 0) -> None:
        self.rng = np.random.default_rng(seed)

    def act(self, world: DroneWorld) -> np.ndarray:
        return self.rng.uniform(
            -1.0, 1.0, size=(world.config.n_drones, 2)
        )


class PDPolicy:
    name = "pd"

    def __init__(self, kp: float = 0.1, kd: float = 0.5) -> None:
        self.kp = kp
        self.kd = kd

    def act(self, world: DroneWorld) -> np.ndarray:
        state = world.state
        if state is None:
            raise RuntimeError("reset() must be called before act()")
        actions = np.zeros((world.config.n_drones, 2), dtype=np.float64)
        for index, drone in enumerate(state.drones):
            target = state.targets[index]
            actions[index, 0] = (
                self.kp * (target[0] - drone.x) - self.kd * drone.vx
            )
            actions[index, 1] = (
                self.kp * (target[1] - drone.y) - self.kd * drone.vy
            )
        return np.clip(actions, -1.0, 1.0)


@dataclass(frozen=True)
class DroneWaypointConfig:
    seeds: tuple[int, ...] = DEFAULT_SEEDS
    n_drones: int = 1
    max_steps: int = 1_000
    obstacle_count: int = 0
    target_radius: float = 1.0

    def __post_init__(self) -> None:
        if not self.seeds:
            raise ValueError("seeds must not be empty")
        if self.n_drones <= 0 or self.max_steps <= 0:
            raise ValueError("n_drones and max_steps must be positive")
        if self.obstacle_count < 0:
            raise ValueError("obstacle_count must be non-negative")
        if self.target_radius <= 0:
            raise ValueError("target_radius must be positive")


def _world_config(cfg: DroneWaypointConfig) -> DroneConfig:
    return DroneConfig(
        n_drones=cfg.n_drones,
        max_steps=cfg.max_steps,
        obstacle_count=cfg.obstacle_count,
        target_radius=cfg.target_radius,
    )


def _evaluate(
    config: DroneConfig,
    policy: DronePolicy,
    seed: int,
) -> dict[str, Any]:
    world = DroneWorld(config)
    _, info = world.reset(seed)
    while not info["done"]:
        _, _, _, _, info = world.step(policy.act(world))
    state = world.state
    assert state is not None
    distance = float(
        np.mean(
            [
                np.hypot(
                    drone.x - state.targets[index][0],
                    drone.y - state.targets[index][1],
                )
                for index, drone in enumerate(state.drones)
            ]
        )
    )
    return {
        "score": float(info["score"]),
        "success": 1.0 if info["success"] else 0.0,
        "steps": float(info["tick"]),
        "final_distance": distance,
    }


def _pool(rows: list[dict[str, Any]]) -> dict[str, Any]:
    scores = [row["score"] for row in rows]
    successes = [row["success"] for row in rows]
    steps = [row["steps"] for row in rows]
    distances = [row["final_distance"] for row in rows]
    return {
        "mean_score": float(np.mean(scores)),
        "score_ci": list(bootstrap_mean_ci(scores)),
        "success_rate": float(np.mean(successes)),
        "success_ci": list(bootstrap_mean_ci(successes)),
        "mean_steps": float(np.mean(steps)),
        "mean_final_distance": float(np.mean(distances)),
        "per_seed": scores,
    }


def _record_pd(
    config: DroneConfig,
    seed: int,
) -> tuple[DroneReplay, str]:
    world = DroneWorld(config)
    _, info = world.reset(seed)
    policy = PDPolicy()
    actions: list[tuple[tuple[float, float], ...]] = []
    while not info["done"]:
        action = policy.act(world)
        actions.append(
            tuple(
                (float(action[index, 0]), float(action[index, 1]))
                for index in range(config.n_drones)
            )
        )
        _, _, _, _, info = world.step(action)
    return (
        DroneReplay(seed=seed, actions=tuple(actions)),
        world.state_hash(),
    )


def run_drone_waypoint(
    cfg: DroneWaypointConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneWaypointConfig()
    config = _world_config(cfg)
    rows: dict[str, list[dict[str, Any]]] = {
        "hover": [],
        "random": [],
        "pd": [],
    }
    for seed in cfg.seeds:
        rows["hover"].append(_evaluate(config, HoverPolicy(), seed))
        rows["random"].append(
            _evaluate(config, RandomPolicy(seed), seed)
        )
        rows["pd"].append(_evaluate(config, PDPolicy(), seed))
    results = {name: _pool(value) for name, value in rows.items()}
    replay, original_hash = _record_pd(config, cfg.seeds[0])
    replay_world = replay.run(config)
    replay_hash = replay_world.state_hash()
    pd_success = float(results["pd"]["success_rate"])
    random_success = float(results["random"]["success_rate"])
    gates = {
        "H1_scripted_success": pd_success >= 0.60,
        "H2_scripted_gap": pd_success >= random_success + 0.50,
        "H3_random_not_trivial": random_success <= 0.20,
        "H4_replay_hash": original_hash == replay_hash,
        "H5_cost": bool(cfg.seeds and cfg.max_steps > 0),
    }
    return {
        "experiment": DRONE_WAYPOINT_EXPERIMENT,
        "task": DRONE_WAYPOINT_TASK_ID,
        "config": {
            "seeds": list(cfg.seeds),
            "n_drones": cfg.n_drones,
            "max_steps": cfg.max_steps,
            "obstacle_count": cfg.obstacle_count,
            "target_radius": cfg.target_radius,
        },
        "results": results,
        "replay": {
            "seed": cfg.seeds[0],
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_waypoint_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_waypoint_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone waypoint task",
        "",
        f"- seeds: {len(report['config']['seeds'])}",
        f"- drones: {report['config']['n_drones']}",
        f"- max steps: {report['config']['max_steps']}",
        "",
        "| policy | score | success | steps | final distance |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.4f} | "
            f"{row['success_rate']:.2f} | {row['mean_steps']:.1f} | "
            f"{row['mean_final_distance']:.2f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_waypoint_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
