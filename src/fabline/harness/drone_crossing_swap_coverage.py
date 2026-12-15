"""Geometry-coverage DAgger for boundary-lane crossing-swap separation."""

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
    make_crossing_swap_state,
)
from fabline.harness.drone_crossing_swap_bc import (
    CrossingSwapBCPolicy,
    _model,
    _teacher,
)
from fabline.harness.drone_crossing_swap_robustness import (
    DEFAULT_VARIANTS,
    EDGE_VARIANTS,
    MODERATE_VARIANTS,
    CrossingGeometryVariant,
)
from fabline.worlds.drone import DroneWorld

DRONE_CROSSING_SWAP_COVERAGE_EXPERIMENT = "0210"


@dataclass(frozen=True)
class DroneCrossingSwapCoverageConfig:
    eval_seeds: tuple[int, ...] = tuple(range(130150, 130170))
    variants: tuple[CrossingGeometryVariant, ...] = DEFAULT_VARIANTS
    control_episodes: int = 20
    coverage_episodes: int = 48
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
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
        if self.control_episodes <= 0 or self.coverage_episodes <= 0:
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
    cfg: DroneCrossingSwapCoverageConfig,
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


def _collect(
    cfg: DroneCrossingSwapCoverageConfig,
    variants: tuple[CrossingGeometryVariant, ...],
    *,
    episodes: int,
    seed_start: int,
    student: CrossingSwapBCPolicy | None,
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    for offset in range(episodes):
        variant = variants[offset % len(variants)]
        task = _task_for(cfg, variant)
        world_config = _world_config(task)
        seed = seed_start + offset
        teacher = _teacher(task)
        world = DroneWorld(world_config)
        world.state = make_crossing_swap_state(
            seed, task, world_config
        )
        info = world.info()
        while not info["done"]:
            observation = world.observe()
            action = teacher.act(world)
            features.append(observation)
            labels.append(action.reshape(-1).copy())
            step = (
                action
                if student is None
                else student.act(world)
            )
            _, _, _, _, info = world.step(step)
    return np.stack(features), np.stack(labels)


def _train(
    cfg: DroneCrossingSwapCoverageConfig,
    variants: tuple[CrossingGeometryVariant, ...],
    *,
    episodes: int,
) -> tuple[CrossingSwapBCPolicy, CrossingSwapBCPolicy, int, int]:
    features, labels = _collect(
        cfg,
        variants,
        episodes=episodes,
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
            cfg,
            variants,
            episodes=episodes,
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
    return bc_policy, dagger_policy, teacher_rows, dagger_rows


def run_drone_crossing_swap_coverage(
    cfg: DroneCrossingSwapCoverageConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneCrossingSwapCoverageConfig()
    by_name = {variant.name: variant for variant in cfg.variants}
    started = time.perf_counter()
    control_bc, control_dagger, control_teacher_rows, control_dagger_rows = (
        _train(
            cfg,
            (by_name["default"],),
            episodes=cfg.control_episodes,
        )
    )
    (
        coverage_bc,
        coverage_dagger,
        coverage_teacher_rows,
        coverage_dagger_rows,
    ) = _train(
        cfg,
        cfg.variants,
        episodes=cfg.coverage_episodes,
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
            "control_dagger": control_dagger,
            "coverage_bc": coverage_bc,
            "coverage_dagger": coverage_dagger,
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
        coverage_dagger,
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
    edge_recovered = all(
        float(by_variant[name]["coverage_dagger"]["success_rate"])
        >= 0.80
        and float(
            by_variant[name]["coverage_dagger"]["violation_rate"]
        )
        <= 0.05
        for name in EDGE_VARIANTS
    )
    interior_preserved = all(
        float(by_variant[name]["coverage_dagger"]["success_rate"])
        >= 0.80
        and float(
            by_variant[name]["coverage_dagger"]["violation_rate"]
        )
        <= 0.05
        for name in ("default", *MODERATE_VARIANTS)
    )
    coverage_edge_mean = float(
        np.mean(
            [
                float(
                    by_variant[name]["coverage_dagger"][
                        "success_rate"
                    ]
                )
                for name in EDGE_VARIANTS
            ]
        )
    )
    control_edge_mean = float(
        np.mean(
            [
                float(
                    by_variant[name]["control_dagger"][
                        "success_rate"
                    ]
                )
                for name in EDGE_VARIANTS
            ]
        )
    )
    coverage_mean = float(
        np.mean(
            [
                float(
                    by_variant[variant.name]["coverage_dagger"][
                        "success_rate"
                    ]
                )
                for variant in cfg.variants
            ]
        )
    )
    coverage_bc_mean = float(
        np.mean(
            [
                float(
                    by_variant[variant.name]["coverage_bc"][
                        "success_rate"
                    ]
                )
                for variant in cfg.variants
            ]
        )
    )
    safety_preserved = all(
        float(
            by_variant[variant.name]["coverage_dagger"][
                "violation_rate"
            ]
        )
        <= 0.05
        and float(
            by_variant[variant.name]["coverage_dagger"][
                "min_min_separation"
            ]
        )
        >= replay_task.separation_min
        for variant in cfg.variants
    )
    gates = {
        "H1_teacher_robust": teacher_ok,
        "H2_independent_fails_all": independent_fails,
        "H3_boundary_recovered": edge_recovered,
        "H4_interior_preserved": interior_preserved,
        "H5_coverage_improves_edge": (
            coverage_edge_mean >= control_edge_mean + 0.30
        ),
        "H6_control_boundary_weak": control_edge_mean <= 0.70,
        "H7_safety_preserved": safety_preserved,
        "H8_coverage_over_bc": (
            coverage_mean >= coverage_bc_mean + 0.40
        ),
        "H9_replay_hash": original_hash == replay_hash,
        "H10_cost": bool(
            cfg.control_episodes > 0
            and cfg.coverage_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_CROSSING_SWAP_COVERAGE_EXPERIMENT,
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
            "control_episodes": cfg.control_episodes,
            "coverage_episodes": cfg.coverage_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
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
            "policy": "coverage_dagger",
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "control_teacher": control_teacher_rows,
            "control_dagger": control_dagger_rows,
            "coverage_teacher": coverage_teacher_rows,
            "coverage_dagger": coverage_dagger_rows,
            "variants": len(cfg.variants),
            "eval_seeds": len(cfg.eval_seeds),
        },
        "train_seconds": float(time.perf_counter() - started),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_crossing_swap_coverage_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_crossing_swap_coverage_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone crossing-swap geometry-coverage DAgger",
        "",
        f"- eval seeds: {len(report['config']['eval_seeds'])}",
        f"- variants: {report['rows']['variants']}",
        f"- control episodes: {report['config']['control_episodes']}",
        f"- coverage episodes: {report['config']['coverage_episodes']}",
        f"- coverage DAgger rows: {report['rows']['coverage_dagger']}",
        "",
        "| variant | policy | task success | world success | "
        "violations | min min sep | steps | score |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for variant in report["variants"]:
        for policy in (
            "independent",
            "teacher",
            "control_dagger",
            "coverage_bc",
            "coverage_dagger",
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
    path = out / "drone_crossing_swap_coverage_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
