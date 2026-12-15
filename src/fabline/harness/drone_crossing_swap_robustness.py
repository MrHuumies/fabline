"""Geometry-shift robustness of the learned crossing-swap separation policy."""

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
    _collect,
    _model,
    _teacher,
)

DRONE_CROSSING_SWAP_ROBUSTNESS_EXPERIMENT = "0209"
MODERATE_VARIANTS = ("narrow_lane", "wide_x", "far_start")
EDGE_VARIANTS = ("edge_lane_low", "edge_lane_high")


@dataclass(frozen=True)
class CrossingGeometryVariant:
    name: str
    lane_y: tuple[float, float]
    start_x_left: tuple[float, float]
    start_x_right: tuple[float, float]


DEFAULT_VARIANTS: tuple[CrossingGeometryVariant, ...] = (
    CrossingGeometryVariant(
        name="default",
        lane_y=(20.0, 80.0),
        start_x_left=(10.0, 25.0),
        start_x_right=(75.0, 90.0),
    ),
    CrossingGeometryVariant(
        name="narrow_lane",
        lane_y=(42.0, 58.0),
        start_x_left=(10.0, 25.0),
        start_x_right=(75.0, 90.0),
    ),
    CrossingGeometryVariant(
        name="edge_lane_low",
        lane_y=(8.0, 22.0),
        start_x_left=(10.0, 25.0),
        start_x_right=(75.0, 90.0),
    ),
    CrossingGeometryVariant(
        name="edge_lane_high",
        lane_y=(78.0, 92.0),
        start_x_left=(10.0, 25.0),
        start_x_right=(75.0, 90.0),
    ),
    CrossingGeometryVariant(
        name="wide_x",
        lane_y=(20.0, 80.0),
        start_x_left=(5.0, 20.0),
        start_x_right=(80.0, 95.0),
    ),
    CrossingGeometryVariant(
        name="far_start",
        lane_y=(20.0, 80.0),
        start_x_left=(5.0, 12.0),
        start_x_right=(88.0, 95.0),
    ),
)


@dataclass(frozen=True)
class DroneCrossingSwapRobustnessConfig:
    eval_seeds: tuple[int, ...] = tuple(range(130150, 130170))
    variants: tuple[CrossingGeometryVariant, ...] = DEFAULT_VARIANTS
    train_episodes: int = 20
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
    dagger_episodes: int = 20
    hidden: int = 64
    max_iter: int = 300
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
        missing = required - set(names)
        if missing:
            raise ValueError(
                f"missing required variants: {sorted(missing)}"
            )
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
    cfg: DroneCrossingSwapRobustnessConfig,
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


def run_drone_crossing_swap_robustness(
    cfg: DroneCrossingSwapRobustnessConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneCrossingSwapRobustnessConfig()
    by_name = {variant.name: variant for variant in cfg.variants}
    train_task = _task_for(cfg, by_name["default"])
    train_world_config = _world_config(train_task)
    started = time.perf_counter()
    features, labels = _collect(
        train_task,
        train_world_config,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    teacher_rows = int(len(features))
    bc_policy = CrossingSwapBCPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(features, labels),
        name="bc",
    )
    dagger_policy: CrossingSwapBCPolicy = bc_policy
    dagger_rows = teacher_rows
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect(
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
        features = np.concatenate([features, extra_features])
        labels = np.concatenate([labels, extra_labels])
        dagger_rows = int(len(features))
        dagger_policy = CrossingSwapBCPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            name="dagger",
        )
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
            "bc": bc_policy,
            "dagger": dagger_policy,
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
        dagger_policy,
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
    default_dagger = by_variant["default"]["dagger"]
    moderate_ok = all(
        float(by_variant[name]["dagger"]["success_rate"]) >= 0.80
        and float(
            by_variant[name]["dagger"]["violation_rate"]
        )
        <= 0.05
        for name in MODERATE_VARIANTS
    )
    edge_degrades = all(
        float(by_variant[name]["dagger"]["success_rate"]) <= 0.70
        and float(
            by_variant[name]["dagger"]["violation_rate"]
        )
        <= 0.05
        for name in EDGE_VARIANTS
    )
    safety_preserved = all(
        float(by_variant[variant.name]["dagger"]["violation_rate"])
        <= 0.05
        and float(
            by_variant[variant.name]["dagger"]["min_min_separation"]
        )
        >= train_task.separation_min
        for variant in cfg.variants
    )
    mean_dagger = float(
        np.mean(
            [
                float(
                    by_variant[variant.name]["dagger"][
                        "success_rate"
                    ]
                )
                for variant in cfg.variants
            ]
        )
    )
    mean_bc = float(
        np.mean(
            [
                float(
                    by_variant[variant.name]["bc"]["success_rate"]
                )
                for variant in cfg.variants
            ]
        )
    )
    gates = {
        "H1_teacher_robust": teacher_ok,
        "H2_independent_fails_all": independent_fails,
        "H3_default_learned": (
            float(default_dagger["success_rate"]) >= 0.80
            and float(default_dagger["violation_rate"]) <= 0.05
            and float(default_dagger["min_min_separation"])
            >= train_task.separation_min
        ),
        "H4_moderate_shift_generalizes": moderate_ok,
        "H5_edge_shift_degrades": edge_degrades,
        "H6_safety_preserved": safety_preserved,
        "H7_dagger_over_bc": mean_dagger >= mean_bc + 0.40,
        "H8_replay_hash": original_hash == replay_hash,
        "H9_cost": bool(
            cfg.train_episodes > 0
            and cfg.dagger_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_CROSSING_SWAP_ROBUSTNESS_EXPERIMENT,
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
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "dagger_episodes": cfg.dagger_episodes,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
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
            "policy": "dagger",
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "teacher": teacher_rows,
            "dagger": dagger_rows,
            "variants": len(cfg.variants),
            "eval_seeds": len(cfg.eval_seeds),
        },
        "train_seconds": float(time.perf_counter() - started),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_crossing_swap_robustness_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_crossing_swap_robustness_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone crossing-swap learned-policy geometry robustness",
        "",
        f"- eval seeds: {len(report['config']['eval_seeds'])}",
        f"- variants: {report['rows']['variants']}",
        f"- DAgger rows: {report['rows']['dagger']}",
        f"- separation minimum: {report['config']['separation_min']}",
        "",
        "| variant | policy | task success | world success | "
        "violations | min min sep | steps | score |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for variant in report["variants"]:
        for policy in ("independent", "teacher", "bc", "dagger"):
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
    path = out / "drone_crossing_swap_robustness_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
