"""Offset-gap wall task for the 2D drone world.

A vertical wall with one gap sits between a seeded left-side start and a
right-side target. The gap is below the target line, so a target-only controller
flies into the wall; a local range controller must find the opening and climb
back to the target.
"""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_local import LocalPotentialPolicy
from fabline.harness.drone_waypoint import (
    DEFAULT_SEEDS,
    HoverPolicy,
    PDPolicy,
    RandomPolicy,
)
from fabline.worlds.drone import (
    DroneBody,
    DroneConfig,
    DroneReplay,
    DroneState,
    DroneWorld,
)

DRONE_GAP_TASK_ID = "world.drone.gap-waypoint.v1"
DRONE_GAP_EXPERIMENT = "0170"


class GapPolicy(Protocol):
    name: str

    def act(self, world: DroneWorld) -> np.ndarray: ...


@dataclass(frozen=True)
class DroneGapConfig:
    seeds: tuple[int, ...] = DEFAULT_SEEDS
    width: float = 100.0
    height: float = 100.0
    max_steps: int = 2_500
    target_radius: float = 1.0
    wall_x: float = 50.0
    gap_center: float = 40.0
    gap_width: float = 12.0
    obstacle_radius: float = 3.0
    obstacle_spacing: float = 5.0
    start_x: tuple[float, float] = (35.0, 45.0)
    start_y: tuple[float, float] = (10.0, 25.0)
    target: tuple[float, float] = (82.0, 50.0)
    sensor_range: float = 20.0
    rays: int = 16
    kp: float = 0.1
    kd: float = 0.5
    repulsion: float = 1.0

    def __post_init__(self) -> None:
        if not self.seeds:
            raise ValueError("seeds must not be empty")
        if self.width <= 0 or self.height <= 0:
            raise ValueError("width and height must be positive")
        if self.max_steps <= 0:
            raise ValueError("max_steps must be positive")
        if self.target_radius <= 0 or self.obstacle_radius <= 0:
            raise ValueError("radii must be positive")
        if self.obstacle_spacing <= 0:
            raise ValueError("obstacle_spacing must be positive")
        if not 0.0 <= self.wall_x <= self.width:
            raise ValueError("wall_x out of bounds")
        if not 0.0 < self.gap_width < self.height:
            raise ValueError("gap_width out of bounds")
        if not 0.0 <= self.gap_center <= self.height:
            raise ValueError("gap_center out of bounds")
        if not 0.0 <= self.start_x[0] < self.start_x[1] <= self.width:
            raise ValueError("start_x must be an ordered in-bounds range")
        if not 0.0 <= self.start_y[0] < self.start_y[1] <= self.height:
            raise ValueError("start_y must be an ordered in-bounds range")
        if not 0.0 <= self.target[0] <= self.width:
            raise ValueError("target x out of bounds")
        if not 0.0 <= self.target[1] <= self.height:
            raise ValueError("target y out of bounds")
        if self.sensor_range <= 0 or self.rays <= 0:
            raise ValueError("sensor_range and rays must be positive")
        if self.kp <= 0 or self.kd < 0 or self.repulsion < 0:
            raise ValueError("invalid controller gains")


def _world_config(cfg: DroneGapConfig) -> DroneConfig:
    return DroneConfig(
        width=cfg.width,
        height=cfg.height,
        n_drones=1,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        obstacle_count=0,
    )


def gap_obstacles(cfg: DroneGapConfig) -> tuple[tuple[float, float, float], ...]:
    lower_end = cfg.gap_center - cfg.gap_width / 2.0
    upper_start = cfg.gap_center + cfg.gap_width / 2.0
    obstacles: list[tuple[float, float, float]] = []
    y = cfg.obstacle_radius
    while y <= lower_end - cfg.obstacle_radius + 0.1:
        obstacles.append((cfg.wall_x, y, cfg.obstacle_radius))
        y += cfg.obstacle_spacing
    y = upper_start + cfg.obstacle_radius
    while y <= cfg.height - cfg.obstacle_radius + 0.1:
        obstacles.append((cfg.wall_x, y, cfg.obstacle_radius))
        y += cfg.obstacle_spacing
    return tuple(obstacles)


def make_gap_state(
    seed: int,
    cfg: DroneGapConfig,
    world_config: DroneConfig,
) -> DroneState:
    rng = random.Random(seed)
    x = rng.uniform(*cfg.start_x)
    y = rng.uniform(*cfg.start_y)
    obstacles = gap_obstacles(cfg)
    for ox, oy, radius in obstacles:
        if np.hypot(x - ox, y - oy) <= radius + world_config.drone_radius:
            raise ValueError("start position is inside the wall")
        if np.hypot(
            cfg.target[0] - ox,
            cfg.target[1] - oy,
        ) <= radius + world_config.drone_radius:
            raise ValueError("target is inside the wall")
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
        obstacles=obstacles,
        wind=world_config.wind,
    )


def _evaluate(
    cfg: DroneGapConfig,
    world_config: DroneConfig,
    policy: GapPolicy,
    seed: int,
) -> dict[str, Any]:
    world = DroneWorld(world_config)
    world.state = make_gap_state(seed, cfg, world_config)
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


def _record_replay(
    cfg: DroneGapConfig,
    world_config: DroneConfig,
    seed: int,
    policy: GapPolicy,
) -> tuple[DroneReplay, str]:
    world = DroneWorld(world_config)
    world.state = make_gap_state(seed, cfg, world_config)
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
            "task": DRONE_GAP_TASK_ID,
            "layout": "offset_gap",
            "wall_x": cfg.wall_x,
            "gap_center": cfg.gap_center,
            "gap_width": cfg.gap_width,
            "obstacle_radius": cfg.obstacle_radius,
            "target": list(cfg.target),
        },
    )
    return replay, world.state_hash()


def _replay_world(
    cfg: DroneGapConfig,
    world_config: DroneConfig,
    replay: DroneReplay,
) -> DroneWorld:
    world = DroneWorld(world_config)
    world.state = make_gap_state(replay.seed, cfg, world_config)
    for step in replay.actions:
        world.step([[x, y] for x, y in step])
    return world


def run_drone_gap(
    cfg: DroneGapConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneGapConfig()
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
        policies: dict[str, GapPolicy] = {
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
        "experiment": DRONE_GAP_EXPERIMENT,
        "task": DRONE_GAP_TASK_ID,
        "config": {
            "seeds": list(cfg.seeds),
            "width": cfg.width,
            "height": cfg.height,
            "max_steps": cfg.max_steps,
            "target_radius": cfg.target_radius,
            "wall_x": cfg.wall_x,
            "gap_center": cfg.gap_center,
            "gap_width": cfg.gap_width,
            "obstacle_radius": cfg.obstacle_radius,
            "obstacle_spacing": cfg.obstacle_spacing,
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


def write_drone_gap_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_gap_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone offset-gap waypoint",
        "",
        f"- seeds: {len(report['config']['seeds'])}",
        f"- wall: x={report['config']['wall_x']}, "
        f"gap center={report['config']['gap_center']}, "
        f"width={report['config']['gap_width']}",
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
    path = out / "drone_gap_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
