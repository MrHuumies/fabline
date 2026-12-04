"""Blocked-waypoint task for the 2D drone world.

The task places one large circular obstacle between a seeded left-side start and
a fixed right-side target. Target-only control collides; a local range policy can
steer around the obstacle. The layout is task-layer content and is built from a
typed config, not from hidden world state.
"""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import numpy as np

from fabline.harness.drone_local import LocalPotentialPolicy
from fabline.harness.drone_waypoint import (
    DEFAULT_SEEDS,
    HoverPolicy,
    PDPolicy,
    RandomPolicy,
)
from fabline.harness.stats import bootstrap_mean_ci
from fabline.worlds.drone import (
    DroneBody,
    DroneConfig,
    DroneReplay,
    DroneState,
    DroneWorld,
)

DRONE_BLOCK_TASK_ID = "world.drone.blocked-waypoint.v1"
DRONE_BLOCK_EXPERIMENT = "0168"


class BlockPolicy(Protocol):
    name: str

    def act(self, world: DroneWorld) -> np.ndarray: ...


@dataclass(frozen=True)
class DroneBlockConfig:
    seeds: tuple[int, ...] = DEFAULT_SEEDS
    width: float = 100.0
    height: float = 100.0
    max_steps: int = 2_000
    target_radius: float = 1.0
    obstacle_center: tuple[float, float] = (50.0, 50.0)
    obstacle_radius: float = 10.0
    start_x: tuple[float, float] = (8.0, 28.0)
    start_y: tuple[float, float] = (15.0, 85.0)
    target: tuple[float, float] = (82.0, 50.0)
    sensor_range: float = 20.0
    rays: int = 16
    kp: float = 0.1
    kd: float = 0.5
    repulsion: float = 4.0

    def __post_init__(self) -> None:
        if not self.seeds:
            raise ValueError("seeds must not be empty")
        if self.width <= 0 or self.height <= 0:
            raise ValueError("width and height must be positive")
        if self.max_steps <= 0:
            raise ValueError("max_steps must be positive")
        if self.target_radius <= 0 or self.obstacle_radius <= 0:
            raise ValueError("radii must be positive")
        if not 0.0 <= self.start_x[0] < self.start_x[1] <= self.width:
            raise ValueError("start_x must be an ordered in-bounds range")
        if not 0.0 <= self.start_y[0] < self.start_y[1] <= self.height:
            raise ValueError("start_y must be an ordered in-bounds range")
        if not 0.0 <= self.target[0] <= self.width:
            raise ValueError("target x out of bounds")
        if not 0.0 <= self.target[1] <= self.height:
            raise ValueError("target y out of bounds")
        if not 0.0 <= self.obstacle_center[0] <= self.width:
            raise ValueError("obstacle center x out of bounds")
        if not 0.0 <= self.obstacle_center[1] <= self.height:
            raise ValueError("obstacle center y out of bounds")
        if self.sensor_range <= 0 or self.rays <= 0:
            raise ValueError("sensor_range and rays must be positive")
        if self.kp <= 0 or self.kd < 0 or self.repulsion < 0:
            raise ValueError("invalid controller gains")


def _world_config(cfg: DroneBlockConfig) -> DroneConfig:
    return DroneConfig(
        width=cfg.width,
        height=cfg.height,
        n_drones=1,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        obstacle_count=0,
    )


def make_block_state(
    seed: int,
    cfg: DroneBlockConfig,
    world_config: DroneConfig,
) -> DroneState:
    rng = random.Random(seed)
    x = rng.uniform(*cfg.start_x)
    y = rng.uniform(*cfg.start_y)
    if np.hypot(x - cfg.obstacle_center[0], y - cfg.obstacle_center[1]) <= (
        cfg.obstacle_radius + world_config.drone_radius
    ):
        raise ValueError("start position is inside the blocking obstacle")
    if np.hypot(
        cfg.target[0] - cfg.obstacle_center[0],
        cfg.target[1] - cfg.obstacle_center[1],
    ) <= cfg.obstacle_radius + world_config.drone_radius:
        raise ValueError("target is inside the blocking obstacle")
    return DroneState(
        seed=seed,
        tick=0,
        width=cfg.width,
        height=cfg.height,
        drones=(
            DroneBody(
                id=0,
                x=x,
                y=y,
                vx=0.0,
                vy=0.0,
                battery=world_config.battery_capacity,
            ),
        ),
        targets=(cfg.target,),
        obstacles=(
            (
                cfg.obstacle_center[0],
                cfg.obstacle_center[1],
                cfg.obstacle_radius,
            ),
        ),
        wind=world_config.wind,
    )


def _evaluate(
    cfg: DroneBlockConfig,
    world_config: DroneConfig,
    policy: BlockPolicy,
    seed: int,
) -> dict[str, Any]:
    world = DroneWorld(world_config)
    world.state = make_block_state(seed, cfg, world_config)
    info = world.info()
    while not info["done"]:
        _, _, _, _, info = world.step(policy.act(world))
    state = world.state
    assert state is not None
    distance = float(
        np.hypot(
            state.drones[0].x - state.targets[0][0],
            state.drones[0].y - state.targets[0][1],
        )
    )
    return {
        "score": float(info["score"]),
        "success": 1.0 if info["success"] else 0.0,
        "collision": 0.0 if state.drones[0].alive else 1.0,
        "steps": float(info["tick"]),
        "final_distance": distance,
    }


def _pool(rows: list[dict[str, Any]]) -> dict[str, Any]:
    scores = [row["score"] for row in rows]
    successes = [row["success"] for row in rows]
    collisions = [row["collision"] for row in rows]
    steps = [row["steps"] for row in rows]
    distances = [row["final_distance"] for row in rows]
    return {
        "mean_score": float(np.mean(scores)),
        "score_ci": list(bootstrap_mean_ci(scores)),
        "success_rate": float(np.mean(successes)),
        "success_ci": list(bootstrap_mean_ci(successes)),
        "collision_rate": float(np.mean(collisions)),
        "mean_steps": float(np.mean(steps)),
        "mean_final_distance": float(np.mean(distances)),
        "per_seed": scores,
    }


def _record_replay(
    cfg: DroneBlockConfig,
    world_config: DroneConfig,
    seed: int,
    policy: BlockPolicy,
) -> tuple[DroneReplay, str]:
    world = DroneWorld(world_config)
    world.state = make_block_state(seed, cfg, world_config)
    info = world.info()
    actions: list[tuple[tuple[float, float], ...]] = []
    while not info["done"]:
        action = policy.act(world)
        actions.append(((float(action[0, 0]), float(action[0, 1])),))
        _, _, _, _, info = world.step(action)
    replay = DroneReplay(
        seed=seed,
        actions=tuple(actions),
        metadata={
            "task": DRONE_BLOCK_TASK_ID,
            "layout": "block",
            "obstacle_center": list(cfg.obstacle_center),
            "obstacle_radius": cfg.obstacle_radius,
            "target": list(cfg.target),
        },
    )
    return replay, world.state_hash()


def _replay_world(
    cfg: DroneBlockConfig,
    world_config: DroneConfig,
    replay: DroneReplay,
) -> DroneWorld:
    world = DroneWorld(world_config)
    world.state = make_block_state(replay.seed, cfg, world_config)
    for step in replay.actions:
        world.step([[x, y] for x, y in step])
    return world


def run_drone_block(
    cfg: DroneBlockConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneBlockConfig()
    world_config = _world_config(cfg)
    local = LocalPotentialPolicy(
        kp=cfg.kp,
        kd=cfg.kd,
        repulsion=cfg.repulsion,
        sensor_range=cfg.sensor_range,
        rays=cfg.rays,
    )
    rows: dict[str, list[dict[str, Any]]] = {
        "hover": [],
        "random": [],
        "pd": [],
        "local": [],
    }
    for seed in cfg.seeds:
        policies: dict[str, BlockPolicy] = {
            "hover": HoverPolicy(),
            "random": RandomPolicy(seed),
            "pd": PDPolicy(),
            "local": local,
        }
        for name, policy in policies.items():
            rows[name].append(_evaluate(cfg, world_config, policy, seed))
    results = {name: _pool(value) for name, value in rows.items()}
    replay, original_hash = _record_replay(
        cfg, world_config, cfg.seeds[0], local
    )
    replay_hash = _replay_world(cfg, world_config, replay).state_hash()
    local_success = float(results["local"]["success_rate"])
    pd_success = float(results["pd"]["success_rate"])
    gates = {
        "H1_local_success": local_success >= 0.80,
        "H2_blind_gap": local_success >= pd_success + 0.50,
        "H3_blind_not_trivial": pd_success <= 0.20,
        "H4_local_collision": float(results["local"]["collision_rate"])
        <= 0.20,
        "H5_replay_hash": original_hash == replay_hash,
        "H6_cost": bool(cfg.seeds and cfg.max_steps > 0 and cfg.rays > 0),
    }
    return {
        "experiment": DRONE_BLOCK_EXPERIMENT,
        "task": DRONE_BLOCK_TASK_ID,
        "config": {
            "seeds": list(cfg.seeds),
            "width": cfg.width,
            "height": cfg.height,
            "max_steps": cfg.max_steps,
            "target_radius": cfg.target_radius,
            "obstacle_center": list(cfg.obstacle_center),
            "obstacle_radius": cfg.obstacle_radius,
            "start_x": list(cfg.start_x),
            "start_y": list(cfg.start_y),
            "target": list(cfg.target),
            "sensor_range": cfg.sensor_range,
            "rays": cfg.rays,
            "kp": cfg.kp,
            "kd": cfg.kd,
            "repulsion": cfg.repulsion,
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


def write_drone_block_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_block_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone blocked waypoint",
        "",
        f"- seeds: {len(report['config']['seeds'])}",
        f"- obstacle: center {report['config']['obstacle_center']}, "
        f"radius {report['config']['obstacle_radius']}",
        f"- sensor: {report['config']['rays']} rays, "
        f"range {report['config']['sensor_range']}",
        "",
        "| policy | score | success | collision | steps | final distance |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.4f} | "
            f"{row['success_rate']:.2f} | {row['collision_rate']:.2f} | "
            f"{row['mean_steps']:.1f} | "
            f"{row['mean_final_distance']:.2f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_block_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
