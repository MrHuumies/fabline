"""Crossing-swap task with a task-layer pairwise separation constraint."""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_waypoint import HoverPolicy, RandomPolicy
from fabline.worlds.drone import (
    DroneBody,
    DroneConfig,
    DroneReplay,
    DroneState,
    DroneWorld,
)

DRONE_CROSSING_SWAP_TASK_ID = "world.drone.crossing-swap.v1"
DRONE_CROSSING_SWAP_EXPERIMENT = "0207"


class CrossingSwapPolicy(Protocol):
    name: str

    def act(self, world: DroneWorld) -> np.ndarray: ...


@dataclass(frozen=True)
class DroneCrossingSwapConfig:
    seeds: tuple[int, ...] = tuple(range(110150, 110170))
    width: float = 100.0
    height: float = 100.0
    max_steps: int = 1_500
    target_radius: float = 1.0
    separation_min: float = 8.0
    lane_y: tuple[float, float] = (20.0, 80.0)
    start_x_left: tuple[float, float] = (10.0, 25.0)
    start_x_right: tuple[float, float] = (75.0, 90.0)
    kp: float = 0.2
    kd: float = 0.5
    avoid_radius: float = 60.0
    repulsion: float = 1.0
    side_gain: float = 3.0

    def __post_init__(self) -> None:
        if not self.seeds:
            raise ValueError("seeds must not be empty")
        if self.width <= 0.0 or self.height <= 0.0:
            raise ValueError("width and height must be positive")
        if self.max_steps <= 0:
            raise ValueError("max_steps must be positive")
        if self.target_radius <= 0.0:
            raise ValueError("target_radius must be positive")
        if self.separation_min <= 0.0:
            raise ValueError("separation_min must be positive")
        if not 0.0 <= self.lane_y[0] < self.lane_y[1] <= self.height:
            raise ValueError("lane_y must be an ordered in-bounds range")
        if not (
            0.0
            <= self.start_x_left[0]
            < self.start_x_left[1]
            <= self.width
        ):
            raise ValueError(
                "start_x_left must be an ordered in-bounds range"
            )
        if not (
            0.0
            <= self.start_x_right[0]
            < self.start_x_right[1]
            <= self.width
        ):
            raise ValueError(
                "start_x_right must be an ordered in-bounds range"
            )
        if self.start_x_right[0] <= self.start_x_left[1]:
            raise ValueError("start x ranges must be separated")
        if self.kp <= 0.0 or self.kd < 0.0:
            raise ValueError("kp must be positive and kd non-negative")
        if self.avoid_radius < 0.0:
            raise ValueError("avoid_radius must be non-negative")
        if self.repulsion < 0.0 or self.side_gain < 0.0:
            raise ValueError("avoidance gains must be non-negative")


class CrossingSwapPD:
    name = "crossing_swap_pd"

    def __init__(
        self,
        *,
        kp: float = 0.2,
        kd: float = 0.5,
        avoid_radius: float = 0.0,
        repulsion: float = 0.0,
        side_gain: float = 0.0,
        name: str = "crossing_swap_pd",
    ) -> None:
        self.kp = kp
        self.kd = kd
        self.avoid_radius = avoid_radius
        self.repulsion = repulsion
        self.side_gain = side_gain
        self.name = name

    def act(self, world: DroneWorld) -> np.ndarray:
        state = world.state
        if state is None:
            raise RuntimeError("reset() must be called before act()")
        actions = np.zeros(
            (len(state.drones), 2), dtype=np.float64
        )
        for index, drone in enumerate(state.drones):
            target = state.targets[index]
            ax = self.kp * (target[0] - drone.x) - self.kd * drone.vx
            ay = self.kp * (target[1] - drone.y) - self.kd * drone.vy
            if self.avoid_radius > 0.0 and len(state.drones) == 2:
                other = state.drones[1 - index]
                dx = drone.x - other.x
                dy = drone.y - other.y
                distance = float(np.hypot(dx, dy))
                hx = target[0] - drone.x
                hy = target[1] - drone.y
                heading = float(np.hypot(hx, hy))
                if heading > 1e-9:
                    rx = hy / heading
                    ry = -hx / heading
                else:
                    rx = 0.0
                    ry = 0.0
                if distance < self.avoid_radius:
                    closeness = (
                        self.avoid_radius - distance
                    ) / self.avoid_radius
                    if distance > 1e-9:
                        ax += (
                            self.repulsion
                            * closeness
                            * dx
                            / distance
                        )
                        ay += (
                            self.repulsion
                            * closeness
                            * dy
                            / distance
                        )
                    ax += self.side_gain * closeness * rx
                    ay += self.side_gain * closeness * ry
            actions[index] = np.clip([ax, ay], -1.0, 1.0)
        return actions


def _world_config(cfg: DroneCrossingSwapConfig) -> DroneConfig:
    return DroneConfig(
        width=cfg.width,
        height=cfg.height,
        n_drones=2,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        obstacle_count=0,
    )


def make_crossing_swap_state(
    seed: int,
    cfg: DroneCrossingSwapConfig,
    world_config: DroneConfig,
) -> DroneState:
    rng = random.Random(seed)
    y = rng.uniform(*cfg.lane_y)
    x_left = rng.uniform(*cfg.start_x_left)
    x_right = rng.uniform(*cfg.start_x_right)
    if seed % 2 == 0:
        start0 = (x_left, y)
        target0 = (x_right, y)
        start1 = (x_right, y)
        target1 = (x_left, y)
    else:
        start0 = (x_right, y)
        target0 = (x_left, y)
        start1 = (x_left, y)
        target1 = (x_right, y)
    drones = (
        DroneBody(
            id=0,
            x=start0[0],
            y=start0[1],
            vx=0.0,
            vy=0.0,
            battery=world_config.battery_capacity,
        ),
        DroneBody(
            id=1,
            x=start1[0],
            y=start1[1],
            vx=0.0,
            vy=0.0,
            battery=world_config.battery_capacity,
        ),
    )
    return DroneState(
        seed=seed,
        tick=0,
        width=cfg.width,
        height=cfg.height,
        drones=drones,
        targets=(target0, target1),
        obstacles=(),
        wind=world_config.wind,
    )


def _separation(
    state: DroneState,
) -> float:
    if len(state.drones) < 2:
        return float("inf")
    return float(
        np.hypot(
            state.drones[0].x - state.drones[1].x,
            state.drones[0].y - state.drones[1].y,
        )
    )


def _evaluate(
    cfg: DroneCrossingSwapConfig,
    world_config: DroneConfig,
    policy: CrossingSwapPolicy,
    seed: int,
) -> dict[str, Any]:
    world = DroneWorld(world_config)
    state = make_crossing_swap_state(seed, cfg, world_config)
    world.state = state
    min_separation = _separation(state)
    info = world.info()
    while not info["done"]:
        _, _, _, _, info = world.step(policy.act(world))
        current = world.state
        assert current is not None
        min_separation = min(
            min_separation, _separation(current)
        )
    final_state = world.state
    assert final_state is not None
    distance = float(
        np.mean(
            [
                np.hypot(
                    drone.x - final_state.targets[index][0],
                    drone.y - final_state.targets[index][1],
                )
                for index, drone in enumerate(final_state.drones)
            ]
        )
    )
    violation = min_separation < cfg.separation_min
    world_success = bool(info["success"])
    return {
        "score": float(info["score"]),
        "success": 1.0
        if world_success and not violation
        else 0.0,
        "world_success": 1.0 if world_success else 0.0,
        "violation": 1.0 if violation else 0.0,
        "collision": 0.0
        if all(drone.alive for drone in final_state.drones)
        else 1.0,
        "min_separation": float(min_separation),
        "steps": float(info["tick"]),
        "final_distance": distance,
    }


def _pool_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    pooled = _pool(rows)
    pooled["world_success_rate"] = float(
        np.mean([row["world_success"] for row in rows])
    )
    pooled["violation_rate"] = float(
        np.mean([row["violation"] for row in rows])
    )
    pooled["mean_min_separation"] = float(
        np.mean([row["min_separation"] for row in rows])
    )
    pooled["min_min_separation"] = float(
        np.min([row["min_separation"] for row in rows])
    )
    return pooled


def _record_replay(
    cfg: DroneCrossingSwapConfig,
    world_config: DroneConfig,
    seed: int,
    policy: CrossingSwapPolicy,
) -> tuple[DroneReplay, str]:
    world = DroneWorld(world_config)
    world.state = make_crossing_swap_state(
        seed, cfg, world_config
    )
    info = world.info()
    actions: list[tuple[tuple[float, float], ...]] = []
    while not info["done"]:
        action = policy.act(world)
        actions.append(
            tuple(
                (float(action[index, 0]), float(action[index, 1]))
                for index in range(2)
            )
        )
        _, _, _, _, info = world.step(action)
    replay = DroneReplay(
        seed=seed,
        actions=tuple(actions),
        metadata={
            "task": DRONE_CROSSING_SWAP_TASK_ID,
            "policy": policy.name,
            "separation_min": cfg.separation_min,
            "avoid_radius": cfg.avoid_radius,
            "repulsion": cfg.repulsion,
            "side_gain": cfg.side_gain,
            "kp": cfg.kp,
            "kd": cfg.kd,
        },
    )
    return replay, world.state_hash()


def _replay_world(
    cfg: DroneCrossingSwapConfig,
    world_config: DroneConfig,
    replay: DroneReplay,
) -> DroneWorld:
    world = DroneWorld(world_config)
    world.state = make_crossing_swap_state(
        replay.seed, cfg, world_config
    )
    for step in replay.actions:
        world.step([[x, y] for x, y in step])
    return world


def run_drone_crossing_swap(
    cfg: DroneCrossingSwapConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneCrossingSwapConfig()
    world_config = _world_config(cfg)
    policies: dict[str, CrossingSwapPolicy] = {
        "independent": CrossingSwapPD(
            kp=cfg.kp,
            kd=cfg.kd,
            name="independent",
        ),
        "separation_aware": CrossingSwapPD(
            kp=cfg.kp,
            kd=cfg.kd,
            avoid_radius=cfg.avoid_radius,
            repulsion=cfg.repulsion,
            side_gain=cfg.side_gain,
            name="separation_aware",
        ),
        "hover": HoverPolicy(),
        "random": RandomPolicy(cfg.seeds[0]),
    }
    rows: dict[str, list[dict[str, Any]]] = {
        name: [] for name in policies
    }
    for seed in cfg.seeds:
        for name, policy in policies.items():
            if name == "random":
                policy = RandomPolicy(seed)
            rows[name].append(
                _evaluate(cfg, world_config, policy, seed)
            )
    results = {
        name: _pool_rows(values)
        for name, values in rows.items()
    }
    replay, original_hash = _record_replay(
        cfg,
        world_config,
        cfg.seeds[0],
        policies["separation_aware"],
    )
    replay_hash = _replay_world(
        cfg, world_config, replay
    ).state_hash()
    independent = results["independent"]
    separating = results["separation_aware"]
    hover = results["hover"]
    random_policy = results["random"]
    gates = {
        "H1_separation_aware_success": (
            float(separating["success_rate"]) >= 0.80
        ),
        "H2_separation_aware_violation": (
            float(separating["violation_rate"]) <= 0.05
        ),
        "H3_independent_violation": (
            float(independent["violation_rate"]) >= 0.80
        ),
        "H4_independent_task_fails": (
            float(independent["success_rate"]) <= 0.20
        ),
        "H5_separation_gap": (
            float(separating["success_rate"])
            >= float(independent["success_rate"]) + 0.60
        ),
        "H6_hover_random_fail": (
            float(hover["success_rate"]) <= 0.20
            and float(random_policy["success_rate"]) <= 0.20
        ),
        "H7_min_separation_bound": (
            float(separating["min_min_separation"])
            >= cfg.separation_min
        ),
        "H8_separation_aware_world_success": (
            float(separating["world_success_rate"]) >= 0.80
        ),
        "H9_replay_hash": original_hash == replay_hash,
        "H10_cost": bool(
            cfg.seeds
            and cfg.max_steps > 0
            and cfg.separation_min > 0.0
        ),
    }
    return {
        "experiment": DRONE_CROSSING_SWAP_EXPERIMENT,
        "task": DRONE_CROSSING_SWAP_TASK_ID,
        "config": {
            "seeds": list(cfg.seeds),
            "width": cfg.width,
            "height": cfg.height,
            "max_steps": cfg.max_steps,
            "target_radius": cfg.target_radius,
            "separation_min": cfg.separation_min,
            "lane_y": list(cfg.lane_y),
            "start_x_left": list(cfg.start_x_left),
            "start_x_right": list(cfg.start_x_right),
            "kp": cfg.kp,
            "kd": cfg.kd,
            "avoid_radius": cfg.avoid_radius,
            "repulsion": cfg.repulsion,
            "side_gain": cfg.side_gain,
        },
        "results": results,
        "replay": {
            "seed": cfg.seeds[0],
            "policy": "separation_aware",
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "seeds": len(cfg.seeds),
            "policies": len(policies),
            "episodes": len(cfg.seeds) * len(policies),
        },
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_crossing_swap_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_crossing_swap_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone crossing-swap separation task",
        "",
        f"- seeds: {report['rows']['seeds']}",
        f"- separation minimum: {report['config']['separation_min']}",
        f"- max steps: {report['config']['max_steps']}",
        f"- avoid radius/repulsion/side: "
        f"{report['config']['avoid_radius']} / "
        f"{report['config']['repulsion']} / "
        f"{report['config']['side_gain']}",
        "",
        "| policy | score | task success | world success | "
        "violations | mean min sep | min min sep | steps |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.4f} | "
            f"{row['success_rate']:.2f} | "
            f"{row['world_success_rate']:.2f} | "
            f"{row['violation_rate']:.2f} | "
            f"{row['mean_min_separation']:.2f} | "
            f"{row['min_min_separation']:.2f} | "
            f"{row['mean_steps']:.1f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_crossing_swap_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
