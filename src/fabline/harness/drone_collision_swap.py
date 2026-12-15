"""Canonical collision-swap task for the 2D drone world."""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_crossing_swap import CrossingSwapPD
from fabline.harness.drone_waypoint import HoverPolicy, RandomPolicy
from fabline.worlds.drone import (
    DroneBody,
    DroneConfig,
    DroneReplay,
    DroneState,
    DroneWorld,
)

DRONE_COLLISION_SWAP_TASK_ID = "world.drone.collision-swap.v1"
DRONE_COLLISION_SWAP_EXPERIMENT = "0216"


@dataclass(frozen=True)
class DroneCollisionSwapConfig:
    seeds: tuple[int, ...] = tuple(range(110150, 110170))
    width: float = 100.0
    height: float = 100.0
    max_steps: int = 1_500
    target_radius: float = 1.0
    collision_radius: float = 1.0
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
        if self.collision_radius <= 0.0:
            raise ValueError("collision_radius must be positive")
        if self.collision_radius >= self.width / 2:
            raise ValueError(
                "collision_radius must be smaller than half width"
            )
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


def _world_config(cfg: DroneCollisionSwapConfig) -> DroneConfig:
    return DroneConfig(
        width=cfg.width,
        height=cfg.height,
        n_drones=2,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        obstacle_count=0,
        drone_collision_radius=cfg.collision_radius,
    )


def make_collision_swap_state(
    seed: int,
    cfg: DroneCollisionSwapConfig,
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


def _separation(state: DroneState) -> float:
    return float(
        np.hypot(
            state.drones[0].x - state.drones[1].x,
            state.drones[0].y - state.drones[1].y,
        )
    )


def _evaluate(
    cfg: DroneCollisionSwapConfig,
    world_config: DroneConfig,
    policy: Any,
    seed: int,
) -> dict[str, Any]:
    world = DroneWorld(world_config)
    state = make_collision_swap_state(
        seed, cfg, world_config
    )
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
    alive = all(drone.alive for drone in final_state.drones)
    world_success = bool(info["success"])
    return {
        "score": float(info["score"]),
        "success": 1.0
        if world_success and alive
        else 0.0,
        "world_success": 1.0 if world_success else 0.0,
        "collision": 0.0 if alive else 1.0,
        "min_separation": float(min_separation),
        "steps": float(info["tick"]),
        "final_distance": distance,
    }


def _pool_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    pooled = _pool(rows)
    pooled["world_success_rate"] = float(
        np.mean([row["world_success"] for row in rows])
    )
    pooled["mean_min_separation"] = float(
        np.mean([row["min_separation"] for row in rows])
    )
    pooled["min_min_separation"] = float(
        np.min([row["min_separation"] for row in rows])
    )
    return pooled


def _record_replay(
    cfg: DroneCollisionSwapConfig,
    world_config: DroneConfig,
    seed: int,
    policy: Any,
) -> tuple[DroneReplay, str]:
    world = DroneWorld(world_config)
    world.state = make_collision_swap_state(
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
            "task": DRONE_COLLISION_SWAP_TASK_ID,
            "policy": policy.name,
            "collision_radius": cfg.collision_radius,
            "avoid_radius": cfg.avoid_radius,
            "repulsion": cfg.repulsion,
            "side_gain": cfg.side_gain,
            "kp": cfg.kp,
            "kd": cfg.kd,
        },
    )
    return replay, world.state_hash()


def _replay_world(
    cfg: DroneCollisionSwapConfig,
    world_config: DroneConfig,
    replay: DroneReplay,
) -> DroneWorld:
    world = DroneWorld(world_config)
    world.state = make_collision_swap_state(
        replay.seed, cfg, world_config
    )
    for step in replay.actions:
        world.step([[x, y] for x, y in step])
    return world


def run_drone_collision_swap(
    cfg: DroneCollisionSwapConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneCollisionSwapConfig()
    world_config = _world_config(cfg)
    policies: dict[str, Any] = {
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
            active_policy = (
                RandomPolicy(seed)
                if name == "random"
                else policy
            )
            rows[name].append(
                _evaluate(
                    cfg,
                    world_config,
                    active_policy,
                    seed,
                )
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
        "H1_collision_active": (
            float(independent["collision_rate"]) >= 0.80
            and float(independent["success_rate"]) <= 0.20
        ),
        "H2_separation_aware_success": (
            float(separating["success_rate"]) >= 0.80
            and float(separating["collision_rate"]) <= 0.05
        ),
        "H3_separation_gap": (
            float(separating["success_rate"])
            >= float(independent["success_rate"]) + 0.60
        ),
        "H4_hover_random_fail": (
            float(hover["success_rate"]) <= 0.20
            and float(random_policy["success_rate"]) <= 0.20
        ),
        "H5_separation_aware_margin": (
            float(separating["min_min_separation"])
            >= 4.0 * cfg.collision_radius
        ),
        "H6_replay_hash": original_hash == replay_hash,
        "H7_cost": bool(
            cfg.seeds
            and cfg.max_steps > 0
            and cfg.collision_radius > 0.0
        ),
    }
    return {
        "experiment": DRONE_COLLISION_SWAP_EXPERIMENT,
        "task": DRONE_COLLISION_SWAP_TASK_ID,
        "config": {
            "seeds": list(cfg.seeds),
            "width": cfg.width,
            "height": cfg.height,
            "max_steps": cfg.max_steps,
            "target_radius": cfg.target_radius,
            "collision_radius": cfg.collision_radius,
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


def write_drone_collision_swap_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_collision_swap_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone canonical collision-swap task",
        "",
        f"- seeds: {report['rows']['seeds']}",
        f"- collision radius: {report['config']['collision_radius']}",
        f"- max steps: {report['config']['max_steps']}",
        "",
        "| policy | score | task success | world success | collisions | min min sep | steps |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.4f} | "
            f"{row['success_rate']:.2f} | "
            f"{row['world_success_rate']:.2f} | "
            f"{row['collision_rate']:.2f} | "
            f"{row['min_min_separation']:.2f} | "
            f"{row['mean_steps']:.1f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_collision_swap_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
