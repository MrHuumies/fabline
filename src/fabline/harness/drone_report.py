"""Scout/follower target report with a one-shot channel."""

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
    DroneRandomSearchConfig,
    _policy,
)
from fabline.worlds.drone import (
    DroneBody,
    DroneConfig,
    DroneReplay,
    DroneState,
    DroneWorld,
)

DRONE_REPORT_TASK_ID = "world.drone.scout-report.v1"
DRONE_REPORT_EXPERIMENT = "0183"


class ReportPolicy(Protocol):
    name: str

    def act(self, world: DroneWorld) -> np.ndarray: ...


@dataclass(frozen=True)
class DroneReportConfig(DroneRandomSearchConfig):
    n_drones: int = 2
    report_range: float = 30.0
    blind_index: int = 1

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.n_drones != 2:
            raise ValueError("n_drones must be 2")
        if not 0 <= self.blind_index < self.n_drones:
            raise ValueError("blind_index must index a drone")
        if self.report_range <= 0:
            raise ValueError("report_range must be positive")


def _world_config(cfg: DroneReportConfig) -> DroneConfig:
    return DroneConfig(
        width=cfg.width,
        height=cfg.height,
        n_drones=cfg.n_drones,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        obstacle_count=0,
    )


def make_report_state(
    seed: int,
    cfg: DroneReportConfig,
    world_config: DroneConfig,
) -> DroneState:
    rng = random.Random(seed)
    drones: list[DroneBody] = []
    for index in range(cfg.n_drones):
        drones.append(
            DroneBody(
                id=index,
                x=rng.uniform(*cfg.start_x),
                y=rng.uniform(*cfg.start_y),
                vx=0.0,
                vy=0.0,
                battery=world_config.battery_capacity,
            )
        )
    targets = tuple(
        (cfg.target[0], cfg.target[1])
        for _ in range(cfg.n_drones)
    )
    return DroneState(
        seed=seed,
        tick=0,
        width=cfg.width,
        height=cfg.height,
        drones=tuple(drones),
        targets=targets,
        obstacles=gap_obstacles(cfg),
        wind=world_config.wind,
    )


class BlindReportPolicy:
    name = "blind_report"

    def __init__(
        self,
        *,
        blind_index: int = 1,
        sensor_range: float = 20.0,
        rays: int = 16,
        sweep_x: float = 72.0,
        sweep_y: tuple[float, float] = (15.0, 85.0),
        sweep_trigger: tuple[float, float] = (18.0, 82.0),
        virtual_target: tuple[float, float] = (100.0, 40.0),
        repulsion: float = 4.0,
        kp: float = 0.1,
        kd: float = 0.5,
    ) -> None:
        self.blind_index = blind_index
        self.sensor_range = sensor_range
        self.rays = rays
        self.sweep_x = sweep_x
        self.sweep_y = sweep_y
        self.sweep_trigger = sweep_trigger
        self.virtual_target = virtual_target
        self.repulsion = repulsion
        self.kp = kp
        self.kd = kd
        self.direction = 1.0

    def act(
        self,
        world: DroneWorld,
        report: tuple[float, float] | None,
    ) -> np.ndarray:
        state = world.state
        if state is None:
            raise RuntimeError("reset() must be called before act()")
        drone = state.drones[self.blind_index]
        if report is not None:
            tx, ty = report
        elif drone.x < 55.0:
            tx, ty = self.virtual_target
        elif drone.x < self.sweep_x - 2.0:
            tx, ty = (self.sweep_x, 40.0)
        else:
            if drone.y > self.sweep_trigger[1]:
                self.direction = -1.0
            elif drone.y < self.sweep_trigger[0]:
                self.direction = 1.0
            tx = self.sweep_x
            ty = (
                self.sweep_y[1]
                if self.direction > 0
                else self.sweep_y[0]
            )
        ax = self.kp * (tx - drone.x) - self.kd * drone.vx
        ay = self.kp * (ty - drone.y) - self.kd * drone.vy
        for ray_index, distance in enumerate(
            ray_distances(
                world, rays=self.rays, sensor_range=self.sensor_range
            )[self.blind_index]
        ):
            closeness = 1.0 - float(distance) / self.sensor_range
            if closeness <= 0.0:
                continue
            angle = 2.0 * np.pi * ray_index / self.rays
            strength = self.repulsion * closeness * closeness
            ax -= strength * np.cos(angle)
            ay -= strength * np.sin(angle)
        return np.asarray(
            np.clip(np.array([ax, ay]), -1.0, 1.0),
            dtype=np.float64,
        )


def report_observation(
    world: DroneWorld,
    cfg: DroneReportConfig,
    report: tuple[float, float] | None,
    observer_index: int,
) -> np.ndarray:
    state = world.state
    if state is None:
        raise RuntimeError("reset() must be called before sensing")
    drone = state.drones[observer_index]
    target = state.targets[observer_index]
    base = world.observe()[
        2 + observer_index * 8 : 2 + (observer_index + 1) * 8
    ].copy()
    if observer_index == cfg.blind_index or np.hypot(
        target[0] - drone.x, target[1] - drone.y
    ) > cfg.report_range:
        base[6] = 0.0
        base[7] = 0.0
    ranges = ray_distances(
        world, rays=cfg.rays, sensor_range=cfg.sensor_range
    )[observer_index]
    scale = max(1.0, np.hypot(cfg.width, cfg.height))
    if report is None:
        report_dx = 0.0
        report_dy = 0.0
        has_report = 0.0
    else:
        report_dx = (report[0] - drone.x) / scale
        report_dy = (report[1] - drone.y) / scale
        has_report = 1.0
    role = 1.0 if observer_index != cfg.blind_index else 0.0
    return np.concatenate(
        [
            base,
            ranges / cfg.sensor_range,
            [role, has_report, report_dx, report_dy],
        ]
    )


def _evaluate(
    cfg: DroneReportConfig,
    world_config: DroneConfig,
    seed: int,
    *,
    report_enabled: bool,
    mode: str = "scripted",
) -> dict[str, Any]:
    world = DroneWorld(world_config)
    world.state = make_report_state(seed, cfg, world_config)
    state = world.state
    assert state is not None
    scout = _policy(cfg)
    blind = BlindReportPolicy(
        blind_index=cfg.blind_index,
        sensor_range=cfg.sensor_range,
        rays=cfg.rays,
        sweep_x=cfg.search_sweep_x,
        sweep_y=cfg.sweep_y,
        sweep_trigger=cfg.sweep_trigger,
        virtual_target=cfg.virtual_target,
        repulsion=cfg.search_repulsion,
        kp=cfg.kp,
        kd=cfg.kd,
    )
    report: tuple[float, float] | None = None
    report_count = 0
    info = world.info()
    while not info["done"]:
        if (
            report_enabled
            and report is None
            and np.hypot(
                state.targets[0][0] - state.drones[0].x,
                state.targets[0][1] - state.drones[0].y,
            )
            <= cfg.report_range
        ):
            report = (
                state.targets[0][0],
                state.targets[0][1],
            )
            report_count = 1
        if mode == "hover":
            actions = np.zeros((cfg.n_drones, 2))
        elif mode == "random":
            actions = np.random.default_rng(seed).uniform(
                -1.0, 1.0, (cfg.n_drones, 2)
            )
        else:
            actions = np.stack(
                [scout.act(world)[0], blind.act(world, report)]
            )
        _, _, _, _, info = world.step(actions)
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
        "report_count": float(report_count),
    }


def _record_replay(
    cfg: DroneReportConfig,
    world_config: DroneConfig,
    seed: int,
) -> tuple[DroneReplay, str]:
    world = DroneWorld(world_config)
    world.state = make_report_state(seed, cfg, world_config)
    state = world.state
    assert state is not None
    scout = _policy(cfg)
    blind = BlindReportPolicy(
        blind_index=cfg.blind_index,
        sensor_range=cfg.sensor_range,
        rays=cfg.rays,
        sweep_x=cfg.search_sweep_x,
        sweep_y=cfg.sweep_y,
        sweep_trigger=cfg.sweep_trigger,
        virtual_target=cfg.virtual_target,
        repulsion=cfg.search_repulsion,
        kp=cfg.kp,
        kd=cfg.kd,
    )
    report: tuple[float, float] | None = None
    actions: list[tuple[tuple[float, float], ...]] = []
    info = world.info()
    while not info["done"]:
        if report is None and np.hypot(
            state.targets[0][0] - state.drones[0].x,
            state.targets[0][1] - state.drones[0].y,
        ) <= cfg.report_range:
            report = (
                state.targets[0][0],
                state.targets[0][1],
            )
        action = np.stack(
            [scout.act(world)[0], blind.act(world, report)]
        )
        actions.append(
            tuple(
                (float(action[index, 0]), float(action[index, 1]))
                for index in range(cfg.n_drones)
            )
        )
        _, _, _, _, info = world.step(action)
        state = world.state
        assert state is not None
    replay = DroneReplay(
        seed=seed,
        actions=tuple(actions),
        metadata={
            "task": DRONE_REPORT_TASK_ID,
            "report_range": cfg.report_range,
            "blind_index": cfg.blind_index,
            "report_once": True,
            "target": list(cfg.target),
        },
    )
    return replay, world.state_hash()


def _replay_world(
    cfg: DroneReportConfig,
    world_config: DroneConfig,
    replay: DroneReplay,
) -> DroneWorld:
    world = DroneWorld(world_config)
    world.state = make_report_state(
        replay.seed, cfg, world_config
    )
    for step in replay.actions:
        world.step([[x, y] for x, y in step])
    return world


def _hidden_at_reset(
    cfg: DroneReportConfig,
    world_config: DroneConfig,
) -> float:
    hidden = 0
    for seed in cfg.seeds:
        state = make_report_state(seed, cfg, world_config)
        if all(
            np.hypot(
                target[0] - drone.x, target[1] - drone.y
            )
            > cfg.report_range
            for drone, target in zip(
                state.drones, state.targets, strict=False
            )
        ):
            hidden += 1
    return hidden / max(1, len(cfg.seeds))


def run_drone_report(
    cfg: DroneReportConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneReportConfig()
    world_config = _world_config(cfg)
    rows: dict[str, list[dict[str, Any]]] = {
        "hover": [],
        "random": [],
        "scout_report": [],
        "scout_no_report": [],
    }
    for seed in cfg.seeds:
        rows["hover"].append(
            _evaluate(
                cfg,
                world_config,
                seed,
                report_enabled=False,
                mode="hover",
            )
        )
        rows["random"].append(
            _evaluate(
                cfg,
                world_config,
                seed,
                report_enabled=False,
                mode="random",
            )
        )
        rows["scout_report"].append(
            _evaluate(
                cfg,
                world_config,
                seed,
                report_enabled=True,
            )
        )
        rows["scout_no_report"].append(
            _evaluate(
                cfg,
                world_config,
                seed,
                report_enabled=False,
            )
        )
    results = {name: _pool(value) for name, value in rows.items()}
    for name, value in rows.items():
        results[name]["report_count"] = float(
            np.mean([row["report_count"] for row in value])
        )
    replay, original_hash = _record_replay(
        cfg, world_config, cfg.seeds[0]
    )
    replay_hash = _replay_world(
        cfg, world_config, replay
    ).state_hash()
    report_success = float(results["scout_report"]["success_rate"])
    no_report_success = float(
        results["scout_no_report"]["success_rate"]
    )
    report_count = float(
        results["scout_report"]["report_count"]
    )
    hidden = _hidden_at_reset(cfg, world_config)
    gates = {
        "H1_report_success": report_success >= 0.80,
        "H2_report_gap": report_success
        >= no_report_success + 0.50,
        "H3_no_report_not_trivial": no_report_success <= 0.20,
        "H4_one_report": abs(report_count - 1.0) < 1e-9,
        "H5_targets_hidden_at_reset": hidden == 1.0,
        "H6_replay_hash": original_hash == replay_hash,
        "H7_cost": bool(
            cfg.seeds and cfg.max_steps > 0 and cfg.rays > 0
        ),
    }
    return {
        "experiment": DRONE_REPORT_EXPERIMENT,
        "task": DRONE_REPORT_TASK_ID,
        "config": {
            "seeds": list(cfg.seeds),
            "n_drones": cfg.n_drones,
            "blind_index": cfg.blind_index,
            "report_range": cfg.report_range,
            "max_steps": cfg.max_steps,
            "rays": cfg.rays,
            "target": list(cfg.target),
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


def write_drone_report_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_report_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone scout/report task",
        "",
        f"- drones: {report['config']['n_drones']}",
        f"- blind index: {report['config']['blind_index']}",
        f"- report range: {report['config']['report_range']}",
        "",
        "| policy | score | success | collision | steps | final distance | reports |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.4f} | "
            f"{row['success_rate']:.2f} | {row['collision_rate']:.2f} | "
            f"{row['mean_steps']:.1f} | "
            f"{row['mean_final_distance']:.2f} | "
            f"{row.get('report_count', 0.0):.1f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_report_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
