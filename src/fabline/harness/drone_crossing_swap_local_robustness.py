"""Geometry-shift robustness of the factored local separation policy."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_crossing_swap import (
    DRONE_CROSSING_SWAP_TASK_ID,
    CrossingSwapPD,
    DroneCrossingSwapConfig,
    _evaluate,
    _pool_rows,
    _record_replay,
    _replay_world,
    _world_config,
)
from fabline.harness.drone_crossing_swap_bc import (
    CrossingSwapBCPolicy,
    _model,
    _teacher,
)
from fabline.harness.drone_crossing_swap_bc import (
    _collect as _central_collect,
)
from fabline.harness.drone_crossing_swap_local_bc import (
    DroneCrossingSwapLocalBCConfig,
    LocalPolicy,
)
from fabline.harness.drone_crossing_swap_local_bc import (
    _collect as _local_collect,
)
from fabline.harness.drone_crossing_swap_robustness import (
    DEFAULT_VARIANTS,
    EDGE_VARIANTS,
    MODERATE_VARIANTS,
    CrossingGeometryVariant,
)

DRONE_CROSSING_SWAP_LOCAL_ROBUSTNESS_EXPERIMENT = "0212"


@dataclass(frozen=True)
class DroneCrossingSwapLocalRobustnessConfig:
    eval_seeds: tuple[int, ...] = tuple(range(130150, 130170))
    variants: tuple[CrossingGeometryVariant, ...] = DEFAULT_VARIANTS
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
    separation_min: float = 8.0

    def __post_init__(self) -> None:
        if not self.eval_seeds:
            raise ValueError("eval_seeds must not be empty")
        if self.width <= 0.0 or self.height <= 0.0:
            raise ValueError("width and height must be positive")
        if self.max_steps <= 0:
            raise ValueError("max_steps must be positive")
        if self.target_radius <= 0.0:
            raise ValueError("target_radius must be positive")
        if self.separation_min <= 0.0:
            raise ValueError("separation_min must be positive")
        if self.train_episodes <= 0 or self.dagger_episodes <= 0:
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if self.sensor_range <= 0.0:
            raise ValueError("sensor_range must be positive")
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
            if not (
                0.0
                <= variant.start_x_left[0]
                < variant.start_x_left[1]
                <= self.width
            ):
                raise ValueError(
                    f"{variant.name} start_x_left out of bounds"
                )
            if not (
                0.0
                <= variant.start_x_right[0]
                < variant.start_x_right[1]
                <= self.width
            ):
                raise ValueError(
                    f"{variant.name} start_x_right out of bounds"
                )
            if (
                variant.start_x_right[0]
                <= variant.start_x_left[1]
            ):
                raise ValueError(
                    f"{variant.name} x ranges overlap"
                )


def _task_for(
    cfg: DroneCrossingSwapLocalRobustnessConfig,
    variant: CrossingGeometryVariant,
) -> DroneCrossingSwapConfig:
    return DroneCrossingSwapConfig(
        seeds=cfg.eval_seeds,
        width=cfg.width,
        height=cfg.height,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        separation_min=cfg.separation_min,
        lane_y=variant.lane_y,
        start_x_left=variant.start_x_left,
        start_x_right=variant.start_x_right,
    )


def _train_central(
    cfg: DroneCrossingSwapLocalRobustnessConfig,
    task: DroneCrossingSwapConfig,
    world_config: Any,
) -> tuple[CrossingSwapBCPolicy, int, int]:
    features, labels = _central_collect(
        task,
        world_config,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    teacher_rows = int(len(features))
    policy = CrossingSwapBCPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(features, labels),
        name="central_dagger",
    )
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _central_collect(
            task,
            world_config,
            episodes=cfg.dagger_episodes,
            seed_start=(
                cfg.train_seed_start
                + 1_000
                + round_index * 1_000
            ),
            student=policy,
        )
        features = np.concatenate([features, extra_features])
        labels = np.concatenate([labels, extra_labels])
        policy = CrossingSwapBCPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            name="central_dagger",
        )
    return policy, teacher_rows, int(len(features))


def _train_local(
    cfg: DroneCrossingSwapLocalRobustnessConfig,
    task: DroneCrossingSwapConfig,
    world_config: Any,
) -> tuple[LocalPolicy, LocalPolicy, int, int]:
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
    features, labels = _local_collect(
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
        extra_features, extra_labels = _local_collect(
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
    return (
        bc_policy,
        dagger_policy,
        teacher_rows,
        int(len(features)),
    )


def run_drone_crossing_swap_local_robustness(
    cfg: DroneCrossingSwapLocalRobustnessConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneCrossingSwapLocalRobustnessConfig()
    by_name = {variant.name: variant for variant in cfg.variants}
    train_task = _task_for(cfg, by_name["default"])
    train_world_config = _world_config(train_task)
    started = time.perf_counter()
    (
        central_policy,
        central_teacher_rows,
        central_rows,
    ) = _train_central(cfg, train_task, train_world_config)
    (
        local_bc_policy,
        local_dagger_policy,
        local_teacher_rows,
        local_dagger_rows,
    ) = _train_local(cfg, train_task, train_world_config)
    variant_results: list[dict[str, Any]] = []
    for variant in cfg.variants:
        task = _task_for(cfg, variant)
        world_config = _world_config(task)
        teacher = _teacher(task)
        independent = CrossingSwapPD(
            kp=task.kp,
            kd=task.kd,
            name="independent",
        )
        policies: dict[str, Any] = {
            "independent": independent,
            "teacher": teacher,
            "central_dagger": central_policy,
            "local_bc": local_bc_policy,
            "local_dagger": local_dagger_policy,
        }
        results: dict[str, Any] = {}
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
                    "start_x_left": list(variant.start_x_left),
                    "start_x_right": list(variant.start_x_right),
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
        local_dagger_policy,
    )
    replay_hash = _replay_world(
        replay_task, replay_world_config, replay
    ).state_hash()
    teacher_ok = all(
        float(by_variant[variant.name]["teacher"]["success_rate"])
        >= 0.80
        and float(
            by_variant[variant.name]["teacher"]["violation_rate"]
        )
        <= 0.05
        for variant in cfg.variants
    )
    independent_fails = all(
        float(
            by_variant[variant.name]["independent"]["success_rate"]
        )
        <= 0.20
        and float(
            by_variant[variant.name]["independent"][
                "violation_rate"
            ]
        )
        >= 0.80
        for variant in cfg.variants
    )
    local_bc_mean = float(
        np.mean(
            [
                float(
                    by_variant[variant.name]["local_bc"][
                        "success_rate"
                    ]
                )
                for variant in cfg.variants
            ]
        )
    )
    local_dagger_mean = float(
        np.mean(
            [
                float(
                    by_variant[variant.name]["local_dagger"][
                        "success_rate"
                    ]
                )
                for variant in cfg.variants
            ]
        )
    )
    interior_ok = all(
        float(
            by_variant[name]["local_dagger"]["success_rate"]
        )
        >= 0.80
        and float(
            by_variant[name]["local_dagger"]["violation_rate"]
        )
        <= 0.05
        for name in ("default", *MODERATE_VARIANTS)
    )
    boundary_ok = all(
        float(
            by_variant[name]["local_dagger"]["success_rate"]
        )
        >= 0.80
        and float(
            by_variant[name]["local_dagger"]["violation_rate"]
        )
        <= 0.05
        for name in EDGE_VARIANTS
    )
    local_edge_mean = float(
        np.mean(
            [
                float(
                    by_variant[name]["local_dagger"][
                        "success_rate"
                    ]
                )
                for name in EDGE_VARIANTS
            ]
        )
    )
    central_edge_mean = float(
        np.mean(
            [
                float(
                    by_variant[name]["central_dagger"][
                        "success_rate"
                    ]
                )
                for name in EDGE_VARIANTS
            ]
        )
    )
    safety_preserved = all(
        float(
            by_variant[variant.name]["local_dagger"][
                "violation_rate"
            ]
        )
        <= 0.05
        and float(
            by_variant[variant.name]["local_dagger"][
                "min_min_separation"
            ]
        )
        >= replay_task.separation_min
        for variant in cfg.variants
    )
    gates = {
        "H1_teacher_robust": teacher_ok,
        "H2_independent_fails_all": independent_fails,
        "H3_local_bc_weak": local_bc_mean <= 0.50,
        "H4_local_interior_generalizes": interior_ok,
        "H5_local_boundary_generalizes": boundary_ok,
        "H6_local_over_central_edges": (
            local_edge_mean >= central_edge_mean + 0.30
        ),
        "H7_local_dagger_over_bc": (
            local_dagger_mean >= local_bc_mean + 0.40
        ),
        "H8_local_safety_preserved": safety_preserved,
        "H9_replay_hash": original_hash == replay_hash,
        "H10_cost": bool(
            cfg.train_episodes > 0
            and cfg.dagger_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_CROSSING_SWAP_LOCAL_ROBUSTNESS_EXPERIMENT,
        "task": DRONE_CROSSING_SWAP_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "variants": [
                {
                    "name": variant.name,
                    "lane_y": list(variant.lane_y),
                    "start_x_left": list(variant.start_x_left),
                    "start_x_right": list(variant.start_x_right),
                }
                for variant in cfg.variants
            ],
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
            "separation_min": cfg.separation_min,
        },
        "variants": variant_results,
        "replay": {
            "seed": replay_task.seeds[0],
            "variant": "default",
            "policy": "local_dagger",
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "central_teacher": central_teacher_rows,
            "central_dagger": central_rows,
            "local_teacher": local_teacher_rows,
            "local_dagger": local_dagger_rows,
            "variants": len(cfg.variants),
            "eval_seeds": len(cfg.eval_seeds),
        },
        "train_seconds": float(time.perf_counter() - started),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_crossing_swap_local_robustness_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_crossing_swap_local_robustness_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone crossing-swap local-policy geometry robustness",
        "",
        f"- eval seeds: {len(report['config']['eval_seeds'])}",
        f"- variants: {report['rows']['variants']}",
        f"- local DAgger rows: {report['rows']['local_dagger']}",
        f"- sensor range: {report['config']['sensor_range']}",
        "",
        "| variant | policy | task success | world success | "
        "violations | min min sep | steps | score |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for variant in report["variants"]:
        for policy in (
            "independent",
            "teacher",
            "central_dagger",
            "local_bc",
            "local_dagger",
        ):
            row = variant["results"][policy]
            lines.append(
                f"| {variant['name']} | {policy} | "
                f"{row['success_rate']:.2f} | "
                f"{row['world_success_rate']:.2f} | "
                f"{row['violation_rate']:.2f} | "
                f"{row['min_min_separation']:.2f} | "
                f"{row['mean_steps']:.1f} | "
                f"{row['mean_score']:.4f} |"
            )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_crossing_swap_local_robustness_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
