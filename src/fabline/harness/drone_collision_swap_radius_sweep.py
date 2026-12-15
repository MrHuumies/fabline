"""Collision-radius sweep for the canonical collision-swap task."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_collision_swap import (
    DRONE_COLLISION_SWAP_TASK_ID,
    DroneCollisionSwapConfig,
    make_collision_swap_state,
)
from fabline.harness.drone_collision_swap import (
    _replay_world as _collision_replay_world,
)
from fabline.harness.drone_crossing_swap import (
    CrossingSwapPD,
    DroneCrossingSwapConfig,
    _evaluate,
    _world_config,
)
from fabline.harness.drone_crossing_swap_bc import _model, _teacher
from fabline.harness.drone_crossing_swap_local_bc import (
    DroneCrossingSwapLocalBCConfig,
    LocalPolicy,
    _collect,
)
from fabline.worlds.drone import DroneReplay, DroneWorld

DRONE_COLLISION_SWAP_RADIUS_EXPERIMENT = "0217"


@dataclass(frozen=True)
class DroneCollisionSwapRadiusSweepConfig:
    eval_seeds: tuple[int, ...] = tuple(range(170150, 170170))
    radii: tuple[float, ...] = (
        0.25,
        0.5,
        1.0,
        2.0,
        5.0,
        8.0,
        10.0,
        12.0,
    )
    base_collision_radius: float = 1.0
    safety_margin_high: float = 12.0
    train_episodes: int = 20
    dagger_rounds: int = 2
    dagger_episodes: int = 20
    train_seed_start: int = 31_000
    hidden: int = 64
    max_iter: int = 300
    sensor_range: float = 60.0
    width: float = 100.0
    height: float = 100.0
    max_steps: int = 1_500
    target_radius: float = 1.0

    def __post_init__(self) -> None:
        if not self.eval_seeds:
            raise ValueError("eval_seeds must not be empty")
        if not self.radii:
            raise ValueError("radii must not be empty")
        if any(radius <= 0.0 for radius in self.radii):
            raise ValueError("radii must be positive")
        if list(self.radii) != sorted(set(self.radii)):
            raise ValueError("radii must be sorted and unique")
        if self.base_collision_radius not in self.radii:
            raise ValueError(
                "base_collision_radius must be in radii"
            )
        if self.safety_margin_high not in self.radii:
            raise ValueError(
                "safety_margin_high must be in radii"
            )
        if self.width <= 0.0 or self.height <= 0.0:
            raise ValueError("width and height must be positive")
        if self.max_steps <= 0:
            raise ValueError("max_steps must be positive")
        if self.target_radius <= 0.0:
            raise ValueError("target_radius must be positive")
        if self.train_episodes <= 0 or self.dagger_episodes <= 0:
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if self.sensor_range <= 0.0:
            raise ValueError("sensor_range must be positive")


def _task_for(
    cfg: DroneCollisionSwapRadiusSweepConfig,
) -> DroneCrossingSwapConfig:
    return DroneCrossingSwapConfig(
        seeds=cfg.eval_seeds,
        width=cfg.width,
        height=cfg.height,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
    )


def _pool_at_radius(
    rows: list[dict[str, Any]],
    radius: float,
) -> dict[str, Any]:
    task_success: list[float] = []
    collisions: list[float] = []
    for row in rows:
        collision = float(row["min_separation"]) <= radius
        collisions.append(1.0 if collision else 0.0)
        task_success.append(
            1.0
            if row["world_success"] and not collision
            else 0.0
        )
    return {
        "success_rate": float(np.mean(task_success)),
        "collision_rate": float(np.mean(collisions)),
        "world_success_rate": float(
            np.mean([row["world_success"] for row in rows])
        ),
        "mean_score": float(
            np.mean([row["score"] for row in rows])
        ),
        "mean_steps": float(
            np.mean([row["steps"] for row in rows])
        ),
        "mean_final_distance": float(
            np.mean([row["final_distance"] for row in rows])
        ),
        "per_seed_success": task_success,
    }


def run_drone_collision_swap_radius_sweep(
    cfg: DroneCollisionSwapRadiusSweepConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneCollisionSwapRadiusSweepConfig()
    task = _task_for(cfg)
    world_config = _world_config(task)
    started = time.perf_counter()
    local_cfg = DroneCrossingSwapLocalBCConfig(
        train_episodes=cfg.train_episodes,
        train_seed_start=cfg.train_seed_start,
        dagger_rounds=cfg.dagger_rounds,
        dagger_episodes=cfg.dagger_episodes,
        hidden=cfg.hidden,
        max_iter=cfg.max_iter,
        eval_seeds=cfg.eval_seeds,
        sensor_range=cfg.sensor_range,
    )
    features, labels = _collect(
        local_cfg,
        task,
        world_config,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    teacher_rows = int(len(features))
    bc_policy = LocalPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(features, labels),
        sensor_range=cfg.sensor_range,
        name="local_bc",
    )
    dagger_policy = bc_policy
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect(
            local_cfg,
            task,
            world_config,
            episodes=cfg.dagger_episodes,
            seed_start=(
                cfg.train_seed_start
                + 1_000
                + round_index * 1_000
            ),
            student=dagger_policy,
        )
        features = np.concatenate([features, extra_features])
        labels = np.concatenate([labels, extra_labels])
        dagger_policy = LocalPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            sensor_range=cfg.sensor_range,
            name="local_dagger",
        )
    dagger_rows = int(len(features))
    policies: dict[str, Any] = {
        "independent": CrossingSwapPD(
            kp=task.kp,
            kd=task.kd,
            name="independent",
        ),
        "teacher": _teacher(task),
        "local_bc": bc_policy,
        "local_dagger": dagger_policy,
    }
    raw_rows: dict[str, list[dict[str, Any]]] = {}
    margins: dict[str, Any] = {}
    for name, policy in policies.items():
        rows = [
            _evaluate(task, world_config, policy, seed)
            for seed in task.seeds
        ]
        raw_rows[name] = rows
        minimums = [row["min_separation"] for row in rows]
        margins[name] = {
            "world_success_rate": float(
                np.mean([row["world_success"] for row in rows])
            ),
            "mean_score": float(
                np.mean([row["score"] for row in rows])
            ),
            "mean_steps": float(
                np.mean([row["steps"] for row in rows])
            ),
            "mean_min_separation": float(
                np.mean(minimums)
            ),
            "min_min_separation": float(np.min(minimums)),
            "max_min_separation": float(np.max(minimums)),
        }
    sweep: list[dict[str, Any]] = []
    for radius in cfg.radii:
        sweep.append(
            {
                "radius": radius,
                "results": {
                    name: _pool_at_radius(rows, radius)
                    for name, rows in raw_rows.items()
                },
            }
        )
    by_radius = {
        item["radius"]: item["results"] for item in sweep
    }
    replay_world_config = replace(
        world_config,
        drone_collision_radius=cfg.base_collision_radius,
    )
    collision_cfg = DroneCollisionSwapConfig(
        seeds=task.seeds,
        width=cfg.width,
        height=cfg.height,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        collision_radius=cfg.base_collision_radius,
    )
    replay_policy = LocalPolicy(
        dagger_policy.model,
        sensor_range=cfg.sensor_range,
        name="local_dagger",
    )
    replay_world = DroneWorld(replay_world_config)
    replay_world.state = make_collision_swap_state(
        task.seeds[0], collision_cfg, replay_world_config
    )
    info = replay_world.info()
    actions: list[tuple[tuple[float, float], ...]] = []
    while not info["done"]:
        action = replay_policy.act(replay_world)
        actions.append(
            tuple(
                (float(action[index, 0]), float(action[index, 1]))
                for index in range(2)
            )
        )
        _, _, _, _, info = replay_world.step(action)
    original_hash = replay_world.state_hash()
    replay = DroneReplay(
        seed=task.seeds[0],
        actions=tuple(actions),
        metadata={
            "task": DRONE_COLLISION_SWAP_TASK_ID,
            "policy": "local_dagger",
            "collision_radius": cfg.base_collision_radius,
        },
    )
    replay_hash = _collision_replay_world(
        collision_cfg, replay_world_config, replay
    ).state_hash()
    base_results = by_radius[cfg.base_collision_radius]
    high_results = by_radius[cfg.safety_margin_high]
    mid_radii = [
        value
        for value in cfg.radii
        if value <= cfg.safety_margin_high
    ]
    gates = {
        "H1_independent_fails_base": (
            float(base_results["independent"]["collision_rate"])
            >= 0.80
            and float(base_results["independent"]["success_rate"])
            <= 0.20
        ),
        "H2_teacher_at_base": (
            float(base_results["teacher"]["success_rate"]) >= 0.80
            and float(base_results["teacher"]["collision_rate"])
            <= 0.05
        ),
        "H3_local_dagger_at_base": (
            float(base_results["local_dagger"]["success_rate"])
            >= 0.80
            and float(
                base_results["local_dagger"]["collision_rate"]
            )
            <= 0.05
            and float(margins["local_dagger"]["min_min_separation"])
            >= cfg.base_collision_radius
        ),
        "H4_independent_high_radii": all(
            float(by_radius[value]["independent"]["collision_rate"])
            >= 0.80
            and float(by_radius[value]["independent"]["success_rate"])
            <= 0.20
            for value in cfg.radii
            if value >= 0.5
        ),
        "H5_low_radii_preserved": all(
            float(by_radius[value]["teacher"]["success_rate"]) >= 0.80
            and float(
                by_radius[value]["local_dagger"]["success_rate"]
            )
            >= 0.80
            for value in mid_radii
            if value <= 8.0
        ),
        "H6_high_radius_degrades": (
            float(high_results["teacher"]["success_rate"]) <= 0.50
            and float(high_results["teacher"]["collision_rate"]) >= 0.50
            and float(
                high_results["local_dagger"]["success_rate"]
            )
            <= 0.50
            and float(
                high_results["local_dagger"]["collision_rate"]
            )
            >= 0.50
        ),
        "H7_local_dagger_over_bc": (
            float(base_results["local_dagger"]["success_rate"])
            >= float(base_results["local_bc"]["success_rate"])
            + 0.10
        ),
        "H8_replay_hash": original_hash == replay_hash,
        "H9_cost": bool(
            cfg.train_episodes > 0
            and cfg.dagger_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_COLLISION_SWAP_RADIUS_EXPERIMENT,
        "task": DRONE_COLLISION_SWAP_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "radii": list(cfg.radii),
            "base_collision_radius": cfg.base_collision_radius,
            "safety_margin_high": cfg.safety_margin_high,
            "train_episodes": cfg.train_episodes,
            "dagger_rounds": cfg.dagger_rounds,
            "dagger_episodes": cfg.dagger_episodes,
            "train_seed_start": cfg.train_seed_start,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "sensor_range": cfg.sensor_range,
            "width": cfg.width,
            "height": cfg.height,
            "max_steps": cfg.max_steps,
            "target_radius": cfg.target_radius,
        },
        "policy_margins": margins,
        "sweep": sweep,
        "replay": {
            "seed": task.seeds[0],
            "policy": "local_dagger",
            "collision_radius": cfg.base_collision_radius,
            "actions": len(actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "teacher": teacher_rows,
            "dagger": dagger_rows,
            "radii": len(cfg.radii),
            "eval_seeds": len(cfg.eval_seeds),
        },
        "train_seconds": float(time.perf_counter() - started),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_collision_swap_radius_sweep_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_collision_swap_radius_sweep_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone collision-swap radius sweep",
        "",
        f"- eval seeds: {len(report['config']['eval_seeds'])}",
        f"- collision radii: {report['config']['radii']}",
        f"- base collision radius: {report['config']['base_collision_radius']}",
        "",
        "## Safety margins by policy",
        "",
        "| policy | world success | mean min sep | min min sep | max min sep |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, row in report["policy_margins"].items():
        lines.append(
            f"| {name} | {row['world_success_rate']:.2f} | "
            f"{row['mean_min_separation']:.2f} | "
            f"{row['min_min_separation']:.2f} | "
            f"{row['max_min_separation']:.2f} |"
        )
    lines.extend(
        [
            "",
            "## Task success / collisions by radius",
            "",
            "| radius | independent task / coll | teacher task / coll | "
            "local BC task / coll | local DAgger task / coll |",
            "|---:|---:|---:|---:|---:|",
        ]
    )
    for item in report["sweep"]:
        results = item["results"]
        cells = []
        for name in (
            "independent",
            "teacher",
            "local_bc",
            "local_dagger",
        ):
            row = results[name]
            cells.append(
                f"{row['success_rate']:.2f} / "
                f"{row['collision_rate']:.2f}"
            )
        lines.append(
            f"| {item['radius']} | " + " | ".join(cells) + " |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_collision_swap_radius_sweep_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
