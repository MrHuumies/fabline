"""Randomized-target search task for the 2D drone world."""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_gap import (
    _world_config,
    make_gap_state,
)
from fabline.harness.drone_local import ray_distances
from fabline.harness.drone_search import (
    DRONE_SEARCH_TASK_ID,
    DroneSearchConfig,
)
from fabline.harness.drone_waypoint import (
    HoverPolicy,
    PDPolicy,
    RandomPolicy,
)
from fabline.worlds.drone import (
    DroneConfig,
    DroneReplay,
    DroneState,
    DroneWorld,
)

DRONE_RANDOM_SEARCH_TASK_ID = "world.drone.random-search.v1"
DRONE_RANDOM_SEARCH_EXPERIMENT = "0173"


class RandomSearchPolicy(Protocol):
    name: str

    def act(self, world: DroneWorld) -> np.ndarray: ...


@dataclass(frozen=True)
class DroneRandomSearchConfig(DroneSearchConfig):
    target_x: float = 82.0
    target_y_range: tuple[float, float] = (20.0, 80.0)
    search_pass_x: float = 55.0
    search_sweep_x: float = 72.0
    sweep_y: tuple[float, float] = (15.0, 85.0)
    sweep_trigger: tuple[float, float] = (18.0, 82.0)
    virtual_target: tuple[float, float] = (100.0, 40.0)

    def __post_init__(self) -> None:
        super().__post_init__()
        if not 0.0 <= self.target_x <= self.width:
            raise ValueError("target_x out of bounds")
        if not 0.0 <= self.target_y_range[0] < self.target_y_range[1] <= self.height:
            raise ValueError("target_y_range must be an ordered in-bounds range")
        if not 0.0 <= self.search_pass_x <= self.width:
            raise ValueError("search_pass_x out of bounds")
        if not 0.0 <= self.search_sweep_x <= self.width:
            raise ValueError("search_sweep_x out of bounds")
        if not 0.0 <= self.sweep_y[0] < self.sweep_y[1] <= self.height:
            raise ValueError("sweep_y must be an ordered in-bounds range")
        if not 0.0 <= self.sweep_trigger[0] < self.sweep_trigger[1] <= self.height:
            raise ValueError("sweep_trigger must be an ordered in-bounds range")


def _target_y(seed: int, cfg: DroneRandomSearchConfig) -> float:
    rng = random.Random(seed ^ 0x5EED)
    return rng.uniform(*cfg.target_y_range)


def make_random_search_state(
    seed: int,
    cfg: DroneRandomSearchConfig,
    world_config: DroneConfig,
) -> DroneState:
    base = make_gap_state(seed, cfg, world_config)
    return DroneState(
        seed=base.seed,
        tick=0,
        width=base.width,
        height=base.height,
        drones=base.drones,
        targets=((cfg.target_x, _target_y(seed, cfg)),),
        obstacles=base.obstacles,
        wind=base.wind,
    )


class SweepPotentialPolicy:
    name = "sweep_potential"

    def __init__(
        self,
        *,
        beacon_range: float = 30.0,
        pass_x: float = 55.0,
        sweep_x: float = 72.0,
        sweep_y: tuple[float, float] = (15.0, 85.0),
        sweep_trigger: tuple[float, float] = (18.0, 82.0),
        virtual_target: tuple[float, float] = (100.0, 40.0),
        search_repulsion: float = 4.0,
        kp: float = 0.1,
        kd: float = 0.5,
        sensor_range: float = 20.0,
        rays: int = 16,
    ) -> None:
        self.beacon_range = beacon_range
        self.pass_x = pass_x
        self.sweep_x = sweep_x
        self.sweep_y = sweep_y
        self.sweep_trigger = sweep_trigger
        self.virtual_target = virtual_target
        self.search_repulsion = search_repulsion
        self.kp = kp
        self.kd = kd
        self.sensor_range = sensor_range
        self.rays = rays
        self.direction = 1.0

    def act(self, world: DroneWorld) -> np.ndarray:
        state = world.state
        if state is None:
            raise RuntimeError("reset() must be called before act()")
        drone = state.drones[0]
        target = state.targets[0]
        visible = (
            np.hypot(target[0] - drone.x, target[1] - drone.y)
            <= self.beacon_range
        )
        if visible:
            tx, ty = target
        elif drone.x < self.pass_x:
            tx, ty = self.virtual_target
        elif drone.x < self.sweep_x - 2.0:
            tx, ty = (self.sweep_x, 40.0)
        else:
            if drone.y > self.sweep_trigger[1]:
                self.direction = -1.0
            elif drone.y < self.sweep_trigger[0]:
                self.direction = 1.0
            tx = self.sweep_x
            ty = self.sweep_y[1] if self.direction > 0 else self.sweep_y[0]
        ax = self.kp * (tx - drone.x) - self.kd * drone.vx
        ay = self.kp * (ty - drone.y) - self.kd * drone.vy
        ranges = ray_distances(
            world, rays=self.rays, sensor_range=self.sensor_range
        )[0]
        for ray_index, distance in enumerate(ranges):
            closeness = 1.0 - float(distance) / self.sensor_range
            if closeness <= 0.0:
                continue
            angle = 2.0 * np.pi * ray_index / self.rays
            strength = self.search_repulsion * closeness * closeness
            ax -= strength * np.cos(angle)
            ay -= strength * np.sin(angle)
        return np.asarray(
            np.clip(np.array([[ax, ay]]), -1.0, 1.0),
            dtype=np.float64,
        )


def _policy(cfg: DroneRandomSearchConfig) -> SweepPotentialPolicy:
    return SweepPotentialPolicy(
        beacon_range=cfg.target_sensor_range,
        pass_x=cfg.search_pass_x,
        sweep_x=cfg.search_sweep_x,
        sweep_y=cfg.sweep_y,
        sweep_trigger=cfg.sweep_trigger,
        virtual_target=cfg.virtual_target,
        search_repulsion=cfg.search_repulsion,
        kp=cfg.kp,
        kd=cfg.kd,
        sensor_range=cfg.sensor_range,
        rays=cfg.rays,
    )


def _evaluate(
    cfg: DroneRandomSearchConfig,
    world_config: DroneConfig,
    policy: RandomSearchPolicy,
    seed: int,
) -> dict[str, Any]:
    world = DroneWorld(world_config)
    world.state = make_random_search_state(seed, cfg, world_config)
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
    cfg: DroneRandomSearchConfig,
    world_config: DroneConfig,
    seed: int,
    policy: RandomSearchPolicy,
) -> tuple[DroneReplay, str]:
    world = DroneWorld(world_config)
    world.state = make_random_search_state(seed, cfg, world_config)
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
            "task": DRONE_RANDOM_SEARCH_TASK_ID,
            "layout": "offset_gap_random_target",
            "target_x": cfg.target_x,
            "target_y_range": list(cfg.target_y_range),
            "target_sensor_range": cfg.target_sensor_range,
            "source_task": DRONE_SEARCH_TASK_ID,
        },
    )
    return replay, world.state_hash()


def _random_target_state(
    cfg: DroneRandomSearchConfig,
    world_config: DroneConfig,
    seed: int,
) -> DroneState:
    return make_random_search_state(seed, cfg, world_config)


def _replay_random_search(
    cfg: DroneRandomSearchConfig,
    world_config: DroneConfig,
    replay: DroneReplay,
) -> DroneWorld:
    world = DroneWorld(world_config)
    world.state = _random_target_state(cfg, world_config, replay.seed)
    for step in replay.actions:
        world.step([[x, y] for x, y in step])
    return world


def _target_hidden_at_reset(
    cfg: DroneRandomSearchConfig,
    world_config: DroneConfig,
) -> float:
    hidden = 0
    for seed in cfg.seeds:
        state = make_random_search_state(seed, cfg, world_config)
        drone = state.drones[0]
        target = state.targets[0]
        if np.hypot(
            target[0] - drone.x, target[1] - drone.y
        ) > cfg.target_sensor_range:
            hidden += 1
    return hidden / max(1, len(cfg.seeds))


def run_drone_random_search(
    cfg: DroneRandomSearchConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneRandomSearchConfig()
    world_config = _world_config(cfg)
    rows: dict[str, list[dict[str, Any]]] = {
        "hover": [],
        "random": [],
        "pd_privileged": [],
        "sweep": [],
    }
    for seed in cfg.seeds:
        policies: dict[str, RandomSearchPolicy] = {
            "hover": HoverPolicy(),
            "random": RandomPolicy(seed),
            "pd_privileged": PDPolicy(),
            "sweep": _policy(cfg),
        }
        for name, policy in policies.items():
            rows[name].append(_evaluate(cfg, world_config, policy, seed))
    results = {name: _pool(value) for name, value in rows.items()}
    sweep_policy = _policy(cfg)
    replay, original_hash = _record_replay(
        cfg, world_config, cfg.seeds[0], sweep_policy
    )
    replay_hash = _replay_random_search(
        cfg, world_config, replay
    ).state_hash()
    sweep_success = float(results["sweep"]["success_rate"])
    random_success = float(results["random"]["success_rate"])
    hidden = _target_hidden_at_reset(cfg, world_config)
    gates = {
        "H1_sweep_success": sweep_success >= 0.80,
        "H2_sweep_gap": sweep_success >= random_success + 0.50,
        "H3_random_not_trivial": random_success <= 0.20,
        "H4_target_hidden_at_reset": hidden == 1.0,
        "H5_replay_hash": original_hash == replay_hash,
        "H6_cost": bool(cfg.seeds and cfg.max_steps > 0 and cfg.rays > 0),
    }
    return {
        "experiment": DRONE_RANDOM_SEARCH_EXPERIMENT,
        "task": DRONE_RANDOM_SEARCH_TASK_ID,
        "config": {
            "seeds": list(cfg.seeds),
            "width": cfg.width,
            "height": cfg.height,
            "max_steps": cfg.max_steps,
            "target_radius": cfg.target_radius,
            "wall_x": cfg.wall_x,
            "gap_center": cfg.gap_center,
            "gap_width": cfg.gap_width,
            "start_x": list(cfg.start_x),
            "start_y": list(cfg.start_y),
            "target_x": cfg.target_x,
            "target_y_range": list(cfg.target_y_range),
            "target_sensor_range": cfg.target_sensor_range,
            "virtual_target": list(cfg.virtual_target),
            "search_repulsion": cfg.search_repulsion,
            "rays": cfg.rays,
        },
        "results": results,
        "target_hidden_at_reset": hidden,
        "replay": {
            "seed": cfg.seeds[0],
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_random_search_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_random_search_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone randomized-target search",
        "",
        f"- seeds: {len(report['config']['seeds'])}",
        f"- target y: {report['config']['target_y_range']}",
        f"- beacon range: {report['config']['target_sensor_range']}",
        f"- target hidden at reset: "
        f"{report['target_hidden_at_reset']:.2f}",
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
    path = out / "drone_random_search_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
