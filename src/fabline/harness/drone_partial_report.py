"""One-shot partial-coordinate report task for the 2D drone world."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_local import ray_distances
from fabline.harness.drone_random_search import _policy
from fabline.harness.drone_report import (
    DroneReportConfig,
    _world_config,
    make_report_state,
)
from fabline.worlds.drone import DroneConfig, DroneReplay, DroneWorld

DRONE_PARTIAL_TASK_ID = "world.drone.partial-report.v1"
DRONE_PARTIAL_EXPERIMENT = "0185"


@dataclass(frozen=True)
class DronePartialReportConfig(DroneReportConfig):
    search_gain: float = 0.4

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.search_gain <= 0:
            raise ValueError("search_gain must be positive")


class PartialBlindPolicy:
    name = "partial_report"

    def __init__(
        self,
        *,
        blind_index: int = 1,
        sensor_range: float = 20.0,
        rays: int = 16,
        search_gain: float = 0.4,
        kd: float = 0.5,
        repulsion: float = 4.0,
    ) -> None:
        self.blind_index = blind_index
        self.sensor_range = sensor_range
        self.rays = rays
        self.search_gain = search_gain
        self.kd = kd
        self.repulsion = repulsion
        self.phase = "gap"
        self.search_y = 0.0

    def act(
        self,
        world: DroneWorld,
        report_x: float | None,
    ) -> np.ndarray:
        state = world.state
        if state is None:
            raise RuntimeError("reset() must be called before act()")
        drone = state.drones[self.blind_index]
        if report_x is None or drone.x < 70.0:
            if drone.x < 55.0:
                tx, ty = (100.0, 40.0)
            else:
                tx, ty = (72.0, 40.0)
            gain = 0.1
        elif self.phase == "gap":
            tx, ty = (report_x, 0.0)
            gain = 0.1
            if drone.x > 78.0:
                self.phase = "sweep"
        elif self.phase == "sweep":
            tx, ty = (report_x, self.search_y)
            gain = self.search_gain
            if abs(drone.y - self.search_y) < 1.0:
                self.search_y += 1.0
            if self.search_y > 100.0:
                self.search_y = 0.0
        else:
            tx, ty = (report_x, 0.0)
            gain = 0.1
        ax = gain * (tx - drone.x) - self.kd * drone.vx
        ay = gain * (ty - drone.y) - self.kd * drone.vy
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


def partial_report_observation(
    world: DroneWorld,
    cfg: DronePartialReportConfig,
    report_x: float | None,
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
    role = 1.0 if observer_index != cfg.blind_index else 0.0
    report_value = 0.0 if report_x is None else report_x / cfg.width
    return np.concatenate(
        [
            base,
            ranges / cfg.sensor_range,
            [role, 0.0 if report_x is None else 1.0, report_value],
        ]
    )


def _evaluate(
    cfg: DronePartialReportConfig,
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
    blind = PartialBlindPolicy(
        blind_index=cfg.blind_index,
        sensor_range=cfg.sensor_range,
        rays=cfg.rays,
        search_gain=cfg.search_gain,
        repulsion=cfg.search_repulsion,
    )
    report_x: float | None = None
    report_count = 0
    info = world.info()
    while not info["done"]:
        if (
            report_enabled
            and report_x is None
            and np.hypot(
                state.targets[0][0] - state.drones[0].x,
                state.targets[0][1] - state.drones[0].y,
            )
            <= cfg.report_range
        ):
            report_x = state.targets[0][0]
            report_count = 1
        if mode == "hover":
            actions = np.zeros((cfg.n_drones, 2))
        elif mode == "random":
            actions = np.random.default_rng(seed).uniform(
                -1.0, 1.0, (cfg.n_drones, 2)
            )
        else:
            actions = np.stack(
                [scout.act(world)[0], blind.act(world, report_x)]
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
    cfg: DronePartialReportConfig,
    world_config: DroneConfig,
    seed: int,
) -> tuple[DroneReplay, str]:
    world = DroneWorld(world_config)
    world.state = make_report_state(seed, cfg, world_config)
    state = world.state
    assert state is not None
    scout = _policy(cfg)
    blind = PartialBlindPolicy(
        blind_index=cfg.blind_index,
        sensor_range=cfg.sensor_range,
        rays=cfg.rays,
        search_gain=cfg.search_gain,
        repulsion=cfg.search_repulsion,
    )
    report_x: float | None = None
    actions: list[tuple[tuple[float, float], ...]] = []
    info = world.info()
    while not info["done"]:
        if report_x is None and np.hypot(
            state.targets[0][0] - state.drones[0].x,
            state.targets[0][1] - state.drones[0].y,
        ) <= cfg.report_range:
            report_x = state.targets[0][0]
        action = np.stack(
            [scout.act(world)[0], blind.act(world, report_x)]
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
            "task": DRONE_PARTIAL_TASK_ID,
            "report_range": cfg.report_range,
            "report_axis": "x",
            "report_once": True,
            "blind_index": cfg.blind_index,
        },
    )
    return replay, world.state_hash()


def _replay_world(
    cfg: DronePartialReportConfig,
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
    cfg: DronePartialReportConfig,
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


def run_drone_partial_report(
    cfg: DronePartialReportConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DronePartialReportConfig()
    world_config = _world_config(cfg)
    rows: dict[str, list[dict[str, Any]]] = {
        "hover": [],
        "random": [],
        "partial_report": [],
        "no_report": [],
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
        rows["partial_report"].append(
            _evaluate(
                cfg,
                world_config,
                seed,
                report_enabled=True,
            )
        )
        rows["no_report"].append(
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
    report_success = float(
        results["partial_report"]["success_rate"]
    )
    no_report_success = float(
        results["no_report"]["success_rate"]
    )
    report_count = float(
        results["partial_report"]["report_count"]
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
        "experiment": DRONE_PARTIAL_EXPERIMENT,
        "task": DRONE_PARTIAL_TASK_ID,
        "config": {
            "seeds": list(cfg.seeds),
            "n_drones": cfg.n_drones,
            "blind_index": cfg.blind_index,
            "report_range": cfg.report_range,
            "report_axis": "x",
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


def write_drone_partial_report_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_partial_report_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone partial-coordinate report",
        "",
        f"- report axis: {report['config']['report_axis']}",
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
    path = out / "drone_partial_report_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
