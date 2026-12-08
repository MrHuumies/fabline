"""Two-drone, two-target search task for the 2D drone world."""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_gap import gap_obstacles
from fabline.harness.drone_local import ray_distances
from fabline.harness.drone_random_search import (
    DRONE_RANDOM_SEARCH_TASK_ID,
    DroneRandomSearchConfig,
)
from fabline.harness.drone_waypoint import (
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

DRONE_MULTITARGET_TASK_ID = "world.drone.multitarget-search.v1"
DRONE_MULTITARGET_EXPERIMENT = "0181"


class MultiTargetPolicy(Protocol):
    name: str

    def act(self, world: DroneWorld) -> np.ndarray: ...


@dataclass(frozen=True)
class DroneMultiTargetConfig(DroneRandomSearchConfig):
    n_drones: int = 2
    target_ys: tuple[float, ...] = (30.0, 70.0)

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.n_drones < 1 or self.n_drones > 4:
            raise ValueError("n_drones must be in 1..4")
        if len(self.target_ys) != self.n_drones:
            raise ValueError("target_ys must have one entry per drone")
        for target_y in self.target_ys:
            if not 0.0 <= target_y <= self.height:
                raise ValueError("target_y out of bounds")


def _world_config(cfg: DroneMultiTargetConfig) -> DroneConfig:
    return DroneConfig(
        width=cfg.width,
        height=cfg.height,
        n_drones=cfg.n_drones,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        obstacle_count=0,
    )


def make_multitarget_state(
    seed: int,
    cfg: DroneMultiTargetConfig,
    world_config: DroneConfig,
) -> DroneState:
    rng = random.Random(seed)
    drones: list[DroneBody] = []
    targets: list[tuple[float, float]] = []
    for index in range(cfg.n_drones):
        x = rng.uniform(*cfg.start_x)
        y = rng.uniform(*cfg.start_y)
        drones.append(
            DroneBody(
                id=index,
                x=x,
                y=y,
                vx=0.0,
                vy=0.0,
                battery=world_config.battery_capacity,
            )
        )
        targets.append((cfg.target_x, cfg.target_ys[index]))
    obstacles = gap_obstacles(cfg)
    for drone in drones:
        for ox, oy, radius in obstacles:
            if np.hypot(
                drone.x - ox, drone.y - oy
            ) <= radius + world_config.drone_radius:
                raise ValueError("start position is inside the wall")
    for tx, ty in targets:
        for ox, oy, radius in obstacles:
            if np.hypot(
                tx - ox, ty - oy
            ) <= radius + world_config.drone_radius:
                raise ValueError("target is inside the wall")
    return DroneState(
        seed=seed,
        tick=0,
        width=cfg.width,
        height=cfg.height,
        drones=tuple(drones),
        targets=tuple(targets),
        obstacles=obstacles,
        wind=world_config.wind,
    )


class MultiSweepPolicy:
    name = "multi_sweep"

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
        self.directions: list[float] = []

    def act(self, world: DroneWorld) -> np.ndarray:
        state = world.state
        if state is None:
            raise RuntimeError("reset() must be called before act()")
        ranges = ray_distances(
            world, rays=self.rays, sensor_range=self.sensor_range
        )
        if len(self.directions) != len(state.drones):
            self.directions = [1.0] * len(state.drones)
        directions = self.directions
        actions = np.zeros(
            (len(state.drones), 2), dtype=np.float64
        )
        for index, drone in enumerate(state.drones):
            target = state.targets[index]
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
                    directions[index] = -1.0
                elif drone.y < self.sweep_trigger[0]:
                    directions[index] = 1.0
                tx = self.sweep_x
                ty = (
                    self.sweep_y[1]
                    if directions[index] > 0
                    else self.sweep_y[0]
                )
            ax = self.kp * (tx - drone.x) - self.kd * drone.vx
            ay = self.kp * (ty - drone.y) - self.kd * drone.vy
            for ray_index, distance in enumerate(ranges[index]):
                closeness = 1.0 - float(distance) / self.sensor_range
                if closeness <= 0.0:
                    continue
                angle = 2.0 * np.pi * ray_index / self.rays
                strength = self.search_repulsion * closeness * closeness
                ax -= strength * np.cos(angle)
                ay -= strength * np.sin(angle)
            actions[index] = (ax, ay)
        return np.clip(actions, -1.0, 1.0)


def _evaluate(
    cfg: DroneMultiTargetConfig,
    world_config: DroneConfig,
    policy: MultiTargetPolicy,
    seed: int,
) -> dict[str, Any]:
    world = DroneWorld(world_config)
    world.state = make_multitarget_state(seed, cfg, world_config)
    info = world.info()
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
        "collision": 0.0
        if all(drone.alive for drone in state.drones)
        else 1.0,
        "steps": float(info["tick"]),
        "final_distance": distance,
    }


def _record_replay(
    cfg: DroneMultiTargetConfig,
    world_config: DroneConfig,
    seed: int,
    policy: MultiTargetPolicy,
) -> tuple[DroneReplay, str]:
    world = DroneWorld(world_config)
    world.state = make_multitarget_state(seed, cfg, world_config)
    info = world.info()
    actions: list[tuple[tuple[float, float], ...]] = []
    while not info["done"]:
        action = policy.act(world)
        actions.append(
            tuple(
                (float(action[index, 0]), float(action[index, 1]))
                for index in range(cfg.n_drones)
            )
        )
        _, _, _, _, info = world.step(action)
    replay = DroneReplay(
        seed=seed,
        actions=tuple(actions),
        metadata={
            "task": DRONE_MULTITARGET_TASK_ID,
            "source_task": DRONE_RANDOM_SEARCH_TASK_ID,
            "target_ys": list(cfg.target_ys),
            "target_sensor_range": cfg.target_sensor_range,
        },
    )
    return replay, world.state_hash()


def _replay_world(
    cfg: DroneMultiTargetConfig,
    world_config: DroneConfig,
    replay: DroneReplay,
) -> DroneWorld:
    world = DroneWorld(world_config)
    world.state = make_multitarget_state(
        replay.seed, cfg, world_config
    )
    for step in replay.actions:
        world.step([[x, y] for x, y in step])
    return world


def _targets_hidden_at_reset(
    cfg: DroneMultiTargetConfig,
    world_config: DroneConfig,
) -> float:
    hidden = 0
    for seed in cfg.seeds:
        state = make_multitarget_state(seed, cfg, world_config)
        if all(
            np.hypot(
                target[0] - drone.x, target[1] - drone.y
            )
            > cfg.target_sensor_range
            for drone, target in zip(
                state.drones, state.targets, strict=False
            )
        ):
            hidden += 1
    return hidden / max(1, len(cfg.seeds))


def run_drone_multitarget(
    cfg: DroneMultiTargetConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneMultiTargetConfig()
    world_config = _world_config(cfg)
    rows: dict[str, list[dict[str, Any]]] = {
        "hover": [],
        "random": [],
        "pd_privileged": [],
        "multi_sweep": [],
    }
    for seed in cfg.seeds:
        policies: dict[str, MultiTargetPolicy] = {
            "hover": HoverPolicy(),
            "random": RandomPolicy(seed),
            "pd_privileged": PDPolicy(),
            "multi_sweep": MultiSweepPolicy(
                beacon_range=cfg.target_sensor_range,
                pass_x=cfg.search_pass_x,
                sweep_x=cfg.search_sweep_x,
                sweep_y=cfg.sweep_y,
                sweep_trigger=cfg.sweep_trigger,
                virtual_target=cfg.virtual_target,
                search_repulsion=cfg.search_repulsion,
                sensor_range=cfg.sensor_range,
                rays=cfg.rays,
            ),
        }
        for name, policy in policies.items():
            rows[name].append(
                _evaluate(cfg, world_config, policy, seed)
            )
    results = {name: _pool(value) for name, value in rows.items()}
    replay, original_hash = _record_replay(
        cfg, world_config, cfg.seeds[0], MultiSweepPolicy(
            beacon_range=cfg.target_sensor_range,
            pass_x=cfg.search_pass_x,
            sweep_x=cfg.search_sweep_x,
            sweep_y=cfg.sweep_y,
            sweep_trigger=cfg.sweep_trigger,
            virtual_target=cfg.virtual_target,
            search_repulsion=cfg.search_repulsion,
            sensor_range=cfg.sensor_range,
            rays=cfg.rays,
        )
    )
    replay_hash = _replay_world(
        cfg, world_config, replay
    ).state_hash()
    search_success = float(results["multi_sweep"]["success_rate"])
    random_success = float(results["random"]["success_rate"])
    hidden = _targets_hidden_at_reset(cfg, world_config)
    gates = {
        "H1_search_success": search_success >= 0.80,
        "H2_search_gap": search_success >= random_success + 0.50,
        "H3_random_not_trivial": random_success <= 0.20,
        "H4_all_targets_hidden": hidden == 1.0,
        "H5_replay_hash": original_hash == replay_hash,
        "H6_cost": bool(
            cfg.seeds and cfg.max_steps > 0 and cfg.rays > 0
        ),
    }
    return {
        "experiment": DRONE_MULTITARGET_EXPERIMENT,
        "task": DRONE_MULTITARGET_TASK_ID,
        "config": {
            "seeds": list(cfg.seeds),
            "n_drones": cfg.n_drones,
            "target_ys": list(cfg.target_ys),
            "target_x": cfg.target_x,
            "target_sensor_range": cfg.target_sensor_range,
            "sensor_range": cfg.sensor_range,
            "rays": cfg.rays,
            "max_steps": cfg.max_steps,
        },
        "results": results,
        "targets_hidden_at_reset": hidden,
        "replay": {
            "seed": cfg.seeds[0],
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_multitarget_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_multitarget_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone two-target search",
        "",
        f"- drones: {report['config']['n_drones']}",
        f"- target ys: {report['config']['target_ys']}",
        f"- targets hidden at reset: "
        f"{report['targets_hidden_at_reset']:.2f}",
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
    path = out / "drone_multitarget_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
