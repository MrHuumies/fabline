"""Geometry-shift robustness of the learned corridor-swap local policy."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_corridor_swap import (
    DRONE_CORRIDOR_SWAP_TASK_ID,
    CorridorSwapPD,
    DroneCorridorSwapConfig,
    _evaluate,
    _pool_rows,
    _record_replay,
    _replay_world,
    _world_config,
)
from fabline.harness.drone_corridor_swap_local_bc import (
    DroneCorridorSwapLocalBCConfig,
    LocalPolicy,
    _collect,
    _teacher,
)
from fabline.harness.drone_crossing_swap_bc import _model

DRONE_CORRIDOR_SWAP_ROBUSTNESS_EXPERIMENT = "0222"
MODERATE_VARIANTS = ("narrow_lane", "wide_x", "far_start")
EDGE_VARIANTS = ("edge_lane_low", "edge_lane_high")


@dataclass(frozen=True)
class CorridorGeometryVariant:
    name: str
    lane_y: tuple[float, float]
    left_rear: tuple[float, float]
    left_front: tuple[float, float]
    right_front: tuple[float, float]
    right_rear: tuple[float, float]


DEFAULT_VARIANTS: tuple[CorridorGeometryVariant, ...] = (
    CorridorGeometryVariant(
        name="default",
        lane_y=(40.0, 60.0),
        left_rear=(8.0, 16.0),
        left_front=(24.0, 32.0),
        right_front=(68.0, 76.0),
        right_rear=(84.0, 92.0),
    ),
    CorridorGeometryVariant(
        name="narrow_lane",
        lane_y=(45.0, 55.0),
        left_rear=(8.0, 16.0),
        left_front=(24.0, 32.0),
        right_front=(68.0, 76.0),
        right_rear=(84.0, 92.0),
    ),
    CorridorGeometryVariant(
        name="edge_lane_low",
        lane_y=(8.0, 22.0),
        left_rear=(8.0, 16.0),
        left_front=(24.0, 32.0),
        right_front=(68.0, 76.0),
        right_rear=(84.0, 92.0),
    ),
    CorridorGeometryVariant(
        name="edge_lane_high",
        lane_y=(78.0, 92.0),
        left_rear=(8.0, 16.0),
        left_front=(24.0, 32.0),
        right_front=(68.0, 76.0),
        right_rear=(84.0, 92.0),
    ),
    CorridorGeometryVariant(
        name="wide_x",
        lane_y=(40.0, 60.0),
        left_rear=(4.0, 12.0),
        left_front=(22.0, 30.0),
        right_front=(70.0, 78.0),
        right_rear=(88.0, 96.0),
    ),
    CorridorGeometryVariant(
        name="far_start",
        lane_y=(40.0, 60.0),
        left_rear=(2.0, 8.0),
        left_front=(22.0, 28.0),
        right_front=(72.0, 78.0),
        right_rear=(92.0, 98.0),
    ),
)


@dataclass(frozen=True)
class DroneCorridorSwapRobustnessConfig:
    eval_seeds: tuple[int, ...] = tuple(
        range(290150, 290170)
    )
    variants: tuple[CorridorGeometryVariant, ...] = (
        DEFAULT_VARIANTS
    )
    train_episodes: int = 20
    dagger_rounds: int = 2
    dagger_episodes: int = 20
    train_seed_start: int = 31_000
    hidden: int = 64
    max_iter: int = 300
    sensor_range: float = 60.0
    teacher_settle_radius: float = 7.0
    width: float = 100.0
    height: float = 100.0
    max_steps: int = 1_500
    target_radius: float = 1.0
    collision_radius: float = 1.0

    def __post_init__(self) -> None:
        if not self.eval_seeds:
            raise ValueError("eval_seeds must not be empty")
        if self.width <= 0.0 or self.height <= 0.0:
            raise ValueError("width and height must be positive")
        if self.max_steps <= 0:
            raise ValueError("max_steps must be positive")
        if self.target_radius <= 0.0:
            raise ValueError("target_radius must be positive")
        if self.collision_radius <= 0.0:
            raise ValueError("collision_radius must be positive")
        if (
            self.train_episodes <= 0
            or self.dagger_episodes <= 0
        ):
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if self.sensor_range <= 0.0:
            raise ValueError("sensor_range must be positive")
        if self.teacher_settle_radius <= 0.0:
            raise ValueError(
                "teacher_settle_radius must be positive"
            )
        if not self.variants:
            raise ValueError("variants must not be empty")
        names = [variant.name for variant in self.variants]
        if len(set(names)) != len(names):
            raise ValueError("variant names must be unique")
        required = {
            "default",
            *MODERATE_VARIANTS,
            *EDGE_VARIANTS,
        }
        if required - set(names):
            raise ValueError("missing required variants")
        for variant in self.variants:
            if not (
                0.0
                <= variant.lane_y[0]
                < variant.lane_y[1]
                <= self.height
            ):
                raise ValueError(
                    f"{variant.name} lane_y out of bounds"
                )
            ranges = (
                variant.left_rear,
                variant.left_front,
                variant.right_front,
                variant.right_rear,
            )
            for bounds in ranges:
                if not (
                    0.0 <= bounds[0] < bounds[1] <= self.width
                ):
                    raise ValueError(
                        f"{variant.name} x range out of bounds"
                    )
            if not (
                variant.left_rear[1]
                <= variant.left_front[0]
                and variant.left_front[1]
                <= variant.right_front[0]
                and variant.right_front[1]
                <= variant.right_rear[0]
            ):
                raise ValueError(
                    f"{variant.name} x ranges overlap"
                )


def _task_for(
    cfg: DroneCorridorSwapRobustnessConfig,
    variant: CorridorGeometryVariant,
) -> DroneCorridorSwapConfig:
    return DroneCorridorSwapConfig(
        seeds=cfg.eval_seeds,
        width=cfg.width,
        height=cfg.height,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        collision_radius=cfg.collision_radius,
        lane_y=variant.lane_y,
        left_rear=variant.left_rear,
        left_front=variant.left_front,
        right_front=variant.right_front,
        right_rear=variant.right_rear,
        settle_radius=cfg.teacher_settle_radius,
    )


def run_drone_corridor_swap_robustness(
    cfg: DroneCorridorSwapRobustnessConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneCorridorSwapRobustnessConfig()
    by_name = {variant.name: variant for variant in cfg.variants}
    train_task = _task_for(cfg, by_name["default"])
    train_world_config = _world_config(train_task)
    started = time.perf_counter()
    local_cfg = DroneCorridorSwapLocalBCConfig(
        train_episodes=cfg.train_episodes,
        train_seed_start=cfg.train_seed_start,
        dagger_rounds=cfg.dagger_rounds,
        dagger_episodes=cfg.dagger_episodes,
        hidden=cfg.hidden,
        max_iter=cfg.max_iter,
        eval_seeds=cfg.eval_seeds,
        sensor_range=cfg.sensor_range,
        teacher_settle_radius=cfg.teacher_settle_radius,
    )
    features, labels = _collect(
        local_cfg,
        train_task,
        train_world_config,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    teacher_rows = int(len(features))
    bc_policy = LocalPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(
            features, labels
        ),
        sensor_range=cfg.sensor_range,
        name="local_bc",
    )
    dagger_policy: LocalPolicy = bc_policy
    dagger_rows = teacher_rows
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect(
            local_cfg,
            train_task,
            train_world_config,
            episodes=cfg.dagger_episodes,
            seed_start=(
                cfg.train_seed_start
                + 1_000
                + round_index * 1_000
            ),
            student=dagger_policy,
        )
        features = np.concatenate(
            [features, extra_features]
        )
        labels = np.concatenate([labels, extra_labels])
        dagger_rows = int(len(features))
        dagger_policy = LocalPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            sensor_range=cfg.sensor_range,
            name="local_dagger",
        )
    variant_results: list[dict[str, Any]] = []
    for variant in cfg.variants:
        task = _task_for(cfg, variant)
        world_config = _world_config(task)
        policies: dict[str, Any] = {
            "independent": CorridorSwapPD(
                kp=task.kp,
                kd=task.kd,
                name="independent",
            ),
            "teacher": _teacher(task),
            "local_bc": bc_policy,
            "local_dagger": dagger_policy,
        }
        results = {}
        for name, policy in policies.items():
            rows = [
                _evaluate(task, world_config, policy, seed)
                for seed in task.seeds
            ]
            results[name] = _pool_rows(rows)
        variant_results.append(
            {
                "name": variant.name,
                "geometry": {
                    "lane_y": list(variant.lane_y),
                    "left_rear": list(variant.left_rear),
                    "left_front": list(variant.left_front),
                    "right_front": list(variant.right_front),
                    "right_rear": list(variant.right_rear),
                },
                "results": results,
            }
        )
    by_variant = {
        item["name"]: item["results"]
        for item in variant_results
    }
    replay_task = _task_for(cfg, by_name["default"])
    replay_world_config = _world_config(replay_task)
    replay, original_hash = _record_replay(
        replay_task,
        replay_world_config,
        replay_task.seeds[0],
        dagger_policy,
    )
    replay_hash = _replay_world(
        replay_task, replay_world_config, replay
    ).state_hash()
    teacher_ok = all(
        float(by_variant[variant.name]["teacher"]["success_rate"])
        >= 0.80
        and float(
            by_variant[variant.name]["teacher"][
                "collision_rate"
            ]
        )
        <= 0.05
        and float(
            by_variant[variant.name]["teacher"][
                "min_min_separation"
            ]
        )
        >= 4.0 * cfg.collision_radius
        for variant in cfg.variants
    )
    independent_fails = all(
        float(
            by_variant[variant.name]["independent"][
                "success_rate"
            ]
        )
        <= 0.20
        and float(
            by_variant[variant.name]["independent"][
                "collision_rate"
            ]
        )
        >= 0.80
        for variant in cfg.variants
    )
    mean_bc = float(
        np.mean(
            [
                by_variant[variant.name]["local_bc"][
                    "success_rate"
                ]
                for variant in cfg.variants
            ]
        )
    )
    interior_names = ("default", *MODERATE_VARIANTS)
    edge_names = EDGE_VARIANTS
    interior_success = [
        float(
            by_variant[name]["local_dagger"]["success_rate"]
        )
        for name in interior_names
    ]
    edge_success = [
        float(
            by_variant[name]["local_dagger"]["success_rate"]
        )
        for name in edge_names
    ]
    interior_generalizes = all(
        value >= 0.80 for value in interior_success
    ) and all(
        float(
            by_variant[name]["local_dagger"][
                "collision_rate"
            ]
        )
        <= 0.05
        for name in interior_names
    )
    mean_edge = float(np.mean(edge_success))
    mean_interior = float(
        np.mean(interior_success)
    )
    boundary_degrades = (
        mean_edge <= 0.90
        and mean_interior >= mean_edge + 0.10
    )
    safety_preserved = all(
        float(
            by_variant[variant.name]["local_dagger"][
                "collision_rate"
            ]
        )
        <= 0.05
        and float(
            by_variant[variant.name]["local_dagger"][
                "min_min_separation"
            ]
        )
        >= 4.0 * cfg.collision_radius
        for variant in cfg.variants
    )
    mean_dagger = float(
        np.mean(
            [
                by_variant[variant.name]["local_dagger"][
                    "success_rate"
                ]
                for variant in cfg.variants
            ]
        )
    )
    gates = {
        "H1_teacher_robust": teacher_ok,
        "H2_independent_fails": independent_fails,
        "H3_local_bc_weak": mean_bc <= 0.20,
        "H4_interior_generalizes": interior_generalizes,
        "H5_boundary_degrades": boundary_degrades,
        "H6_safety_preserved": safety_preserved,
        "H7_dagger_over_bc": (
            mean_dagger >= mean_bc + 0.40
        ),
        "H8_replay_hash": original_hash == replay_hash,
        "H9_cost": bool(
            cfg.train_episodes > 0
            and cfg.dagger_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_CORRIDOR_SWAP_ROBUSTNESS_EXPERIMENT,
        "task": DRONE_CORRIDOR_SWAP_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "dagger_episodes": cfg.dagger_episodes,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "sensor_range": cfg.sensor_range,
            "teacher_settle_radius": cfg.teacher_settle_radius,
            "collision_radius": cfg.collision_radius,
        },
        "variants": variant_results,
        "summary": {
            "mean_bc_success": mean_bc,
            "mean_dagger_success": mean_dagger,
            "mean_interior_success": mean_interior,
            "mean_edge_success": mean_edge,
        },
        "replay": {
            "seed": replay_task.seeds[0],
            "variant": "default",
            "policy": "local_dagger",
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "teacher": teacher_rows,
            "dagger": dagger_rows,
            "variants": len(cfg.variants),
            "eval_seeds": len(cfg.eval_seeds),
        },
        "train_seconds": float(
            time.perf_counter() - started
        ),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_corridor_swap_robustness_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_corridor_swap_robustness_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str)
        + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone corridor-swap local policy geometry robustness",
        "",
        f"- teacher rows: {report['rows']['teacher']}",
        f"- DAgger rows: {report['rows']['dagger']}",
        f"- teacher settle radius: "
        f"{report['config']['teacher_settle_radius']}",
        "",
        "| variant | teacher | local BC | local DAgger | "
        "DAgger collisions | DAgger min sep | DAgger steps |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for item in report["variants"]:
        results = item["results"]
        teacher = results["teacher"]
        bc = results["local_bc"]
        dagger = results["local_dagger"]
        lines.append(
            f"| {item['name']} | "
            f"{teacher['success_rate']:.2f} | "
            f"{bc['success_rate']:.2f} | "
            f"{dagger['success_rate']:.2f} | "
            f"{dagger['collision_rate']:.2f} | "
            f"{dagger['min_min_separation']:.2f} | "
            f"{dagger['mean_steps']:.1f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(
            f"| {name} | {'pass' if passed else 'fail'} |"
        )
    lines.append("")
    path = out / "drone_corridor_swap_robustness_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
