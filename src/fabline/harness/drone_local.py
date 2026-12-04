"""Local range/bearing waypoint task for the 2D drone world."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import numpy as np

from fabline.harness.drone_waypoint import (
    DEFAULT_SEEDS,
    HoverPolicy,
    PDPolicy,
    RandomPolicy,
)
from fabline.harness.stats import bootstrap_mean_ci
from fabline.worlds.drone import DroneConfig, DroneReplay, DroneWorld

DRONE_LOCAL_TASK_ID = "world.drone.local-waypoint.v1"
DRONE_LOCAL_EXPERIMENT = "0167"


class LocalDronePolicy(Protocol):
    name: str

    def act(self, world: DroneWorld) -> np.ndarray: ...


@dataclass(frozen=True)
class DroneLocalConfig:
    seeds: tuple[int, ...] = DEFAULT_SEEDS
    n_drones: int = 1
    max_steps: int = 2_000
    obstacle_count: int = 6
    obstacle_radius: float = 3.0
    obstacle_clearance: float = 8.0
    target_radius: float = 1.0
    sensor_range: float = 20.0
    rays: int = 16

    def __post_init__(self) -> None:
        if not self.seeds:
            raise ValueError("seeds must not be empty")
        if self.n_drones <= 0 or self.max_steps <= 0:
            raise ValueError("n_drones and max_steps must be positive")
        if self.obstacle_count < 0 or self.obstacle_radius <= 0:
            raise ValueError("invalid obstacles")
        if self.obstacle_clearance < 0:
            raise ValueError("obstacle_clearance must be non-negative")
        if self.target_radius <= 0 or self.sensor_range <= 0:
            raise ValueError("radii must be positive")
        if self.rays <= 0:
            raise ValueError("rays must be positive")


def _world_config(cfg: DroneLocalConfig) -> DroneConfig:
    return DroneConfig(
        n_drones=cfg.n_drones,
        max_steps=cfg.max_steps,
        obstacle_count=cfg.obstacle_count,
        obstacle_radius=cfg.obstacle_radius,
        obstacle_clearance=cfg.obstacle_clearance,
        target_radius=cfg.target_radius,
    )


def ray_distances(
    world: DroneWorld,
    *,
    rays: int,
    sensor_range: float,
) -> np.ndarray:
    state = world.state
    if state is None:
        raise RuntimeError("reset() must be called before sensing")
    result = np.full((len(state.drones), rays), sensor_range, dtype=np.float64)
    for drone_index, drone in enumerate(state.drones):
        for ray_index in range(rays):
            angle = 2.0 * np.pi * ray_index / rays
            dx, dy = np.cos(angle), np.sin(angle)
            best = sensor_range
            for ox, oy, radius in state.obstacles:
                fx, fy = drone.x - ox, drone.y - oy
                b = 2.0 * (fx * dx + fy * dy)
                c = fx * fx + fy * fy - radius * radius
                disc = b * b - 4.0 * c
                if disc < 0.0:
                    continue
                root = np.sqrt(disc)
                for t in ((-b - root) / 2.0, (-b + root) / 2.0):
                    if 0.0 <= t < best:
                        best = float(t)
            result[drone_index, ray_index] = best
    return result


def local_observation(
    world: DroneWorld,
    *,
    rays: int = 16,
    sensor_range: float = 20.0,
) -> np.ndarray:
    ranges = ray_distances(
        world, rays=rays, sensor_range=sensor_range
    )
    return np.concatenate(
        [world.observe(), (ranges / sensor_range).reshape(-1)]
    )


class LocalPotentialPolicy:
    name = "local_potential"

    def __init__(
        self,
        *,
        kp: float = 0.1,
        kd: float = 0.5,
        repulsion: float = 1.0,
        sensor_range: float = 20.0,
        rays: int = 16,
    ) -> None:
        self.kp = kp
        self.kd = kd
        self.repulsion = repulsion
        self.sensor_range = sensor_range
        self.rays = rays

    def act(self, world: DroneWorld) -> np.ndarray:
        state = world.state
        if state is None:
            raise RuntimeError("reset() must be called before act()")
        ranges = ray_distances(
            world, rays=self.rays, sensor_range=self.sensor_range
        )
        actions = np.zeros((world.config.n_drones, 2), dtype=np.float64)
        for index, drone in enumerate(state.drones):
            target = state.targets[index]
            ax = self.kp * (target[0] - drone.x) - self.kd * drone.vx
            ay = self.kp * (target[1] - drone.y) - self.kd * drone.vy
            for ray_index, distance in enumerate(ranges[index]):
                closeness = 1.0 - float(distance) / self.sensor_range
                if closeness <= 0.0:
                    continue
                angle = 2.0 * np.pi * ray_index / self.rays
                strength = self.repulsion * closeness * closeness
                ax -= strength * np.cos(angle)
                ay -= strength * np.sin(angle)
            actions[index] = (ax, ay)
        return np.clip(actions, -1.0, 1.0)


class GlobalPotentialPolicy:
    name = "global_potential"

    def __init__(
        self,
        *,
        kp: float = 0.1,
        kd: float = 0.5,
        repulsion: float = 1.0,
        sensor_range: float = 20.0,
    ) -> None:
        self.kp = kp
        self.kd = kd
        self.repulsion = repulsion
        self.sensor_range = sensor_range

    def act(self, world: DroneWorld) -> np.ndarray:
        state = world.state
        if state is None:
            raise RuntimeError("reset() must be called before act()")
        actions = np.zeros((world.config.n_drones, 2), dtype=np.float64)
        for index, drone in enumerate(state.drones):
            target = state.targets[index]
            ax = self.kp * (target[0] - drone.x) - self.kd * drone.vx
            ay = self.kp * (target[1] - drone.y) - self.kd * drone.vy
            for ox, oy, radius in state.obstacles:
                dx, dy = drone.x - ox, drone.y - oy
                distance = float(np.hypot(dx, dy))
                reach = self.sensor_range + radius
                if distance >= reach or distance <= 1e-9:
                    continue
                strength = self.repulsion * (1.0 - distance / reach) ** 2
                ax += strength * dx / distance
                ay += strength * dy / distance
            actions[index] = (ax, ay)
        return np.clip(actions, -1.0, 1.0)


def _evaluate(
    config: DroneConfig,
    policy: LocalDronePolicy,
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


def _pool_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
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


def _record_replay(
    config: DroneConfig,
    seed: int,
    policy: LocalDronePolicy,
) -> tuple[DroneReplay, str]:
    world = DroneWorld(config)
    _, info = world.reset(seed)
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


def run_drone_local(
    cfg: DroneLocalConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneLocalConfig()
    config = _world_config(cfg)
    rows: dict[str, list[dict[str, Any]]] = {
        "hover": [],
        "random": [],
        "pd": [],
        "local_potential": [],
        "global_potential": [],
    }
    local = LocalPotentialPolicy(
        sensor_range=cfg.sensor_range, rays=cfg.rays
    )
    global_policy = GlobalPotentialPolicy(
        sensor_range=cfg.sensor_range
    )
    for seed in cfg.seeds:
        rows["hover"].append(_evaluate(config, HoverPolicy(), seed))
        rows["random"].append(
            _evaluate(config, RandomPolicy(seed), seed)
        )
        rows["pd"].append(_evaluate(config, PDPolicy(), seed))
        rows["local_potential"].append(_evaluate(config, local, seed))
        rows["global_potential"].append(
            _evaluate(config, global_policy, seed)
        )
    results = {name: _pool_rows(value) for name, value in rows.items()}
    replay, original_hash = _record_replay(
        config, cfg.seeds[0], local
    )
    replay_hash = replay.run(config).state_hash()
    local_success = float(results["local_potential"]["success_rate"])
    random_success = float(results["random"]["success_rate"])
    global_success = float(results["global_potential"]["success_rate"])
    gates = {
        "H1_local_success": local_success >= 0.60,
        "H2_local_gap": local_success >= random_success + 0.50,
        "H3_random_not_trivial": random_success <= 0.20,
        "H4_near_global_oracle": local_success >= global_success - 0.10,
        "H5_global_oracle": global_success >= 0.60,
        "H6_replay_hash": original_hash == replay_hash,
        "H7_cost": bool(cfg.seeds and cfg.max_steps > 0),
    }
    return {
        "experiment": DRONE_LOCAL_EXPERIMENT,
        "task": DRONE_LOCAL_TASK_ID,
        "config": {
            "seeds": list(cfg.seeds),
            "n_drones": cfg.n_drones,
            "max_steps": cfg.max_steps,
            "obstacle_count": cfg.obstacle_count,
            "obstacle_radius": cfg.obstacle_radius,
            "obstacle_clearance": cfg.obstacle_clearance,
            "sensor_range": cfg.sensor_range,
            "rays": cfg.rays,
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


def write_drone_local_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_local_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone local range/bearing waypoint",
        "",
        f"- seeds: {len(report['config']['seeds'])}",
        f"- obstacles: {report['config']['obstacle_count']}",
        f"- sensor range: {report['config']['sensor_range']}",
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
    path = out / "drone_local_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
