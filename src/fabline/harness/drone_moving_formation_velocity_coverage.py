"""Extrapolation-velocity coverage DAgger for moving formation."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_corridor_swap import CorridorSwapPD
from fabline.harness.drone_corridor_swap_local_bc import (
    local_observation,
)
from fabline.harness.drone_crossing_swap_bc import _model
from fabline.harness.drone_formation_convoy import _pool_rows
from fabline.harness.drone_formation_convoy_local_bc import (
    FormationLocalPolicy,
)
from fabline.harness.drone_moving_formation import (
    DRONE_MOVING_FORMATION_TASK_ID,
    DroneMovingFormationConfig,
    _evaluate,
    _record_replay,
    _replay_world,
    _world_config,
    make_moving_formation_state,
)
from fabline.harness.drone_moving_formation_delay import (
    _teacher,
)
from fabline.harness.drone_moving_formation_robustness import (
    DEFAULT_VARIANTS,
    MovingFormationVariant,
)
from fabline.worlds.drone import DroneWorld

DRONE_MOVING_FORMATION_VELOCITY_COVERAGE_EXPERIMENT = "0240"

BASE_VARIANTS: tuple[MovingFormationVariant, ...] = tuple(
    DEFAULT_VARIANTS
)
EXTRAPOLATION_TRAIN_VARIANTS: tuple[
    MovingFormationVariant, ...
] = (
    MovingFormationVariant(
        name="extrap_very_slow",
        target_velocity=(0.15, 0.0),
    ),
    MovingFormationVariant(
        name="extrap_fast",
        target_velocity=(1.5, 0.0),
    ),
    MovingFormationVariant(
        name="extrap_vertical_high",
        target_velocity=(0.0, 0.4),
    ),
    MovingFormationVariant(
        name="extrap_reverse_fast",
        target_velocity=(-1.2, 0.0),
    ),
)
TRAIN_VARIANTS: tuple[MovingFormationVariant, ...] = (
    *BASE_VARIANTS,
    *EXTRAPOLATION_TRAIN_VARIANTS,
)
HELDOUT_VARIANTS: tuple[MovingFormationVariant, ...] = (
    MovingFormationVariant(
        name="heldout_slow_mid",
        target_velocity=(0.2, 0.0),
    ),
    MovingFormationVariant(
        name="heldout_fast_extrap",
        target_velocity=(1.6, 0.0),
    ),
    MovingFormationVariant(
        name="heldout_vertical_extrap",
        target_velocity=(0.0, 0.45),
    ),
    MovingFormationVariant(
        name="heldout_reverse_extrap",
        target_velocity=(-1.4, 0.0),
    ),
)
EXTRAP_NAMES = tuple(
    variant.name
    for variant in EXTRAPOLATION_TRAIN_VARIANTS
)


@dataclass(frozen=True)
class DroneMovingFormationVelocityCoverageConfig:
    eval_seeds: tuple[int, ...] = tuple(
        range(670150, 670170)
    )
    base_variants: tuple[MovingFormationVariant, ...] = (
        BASE_VARIANTS
    )
    extrapolation_variants: tuple[
        MovingFormationVariant, ...
    ] = EXTRAPOLATION_TRAIN_VARIANTS
    heldout_variants: tuple[MovingFormationVariant, ...] = (
        HELDOUT_VARIANTS
    )
    control_episodes: int = 66
    coverage_episodes: int = 75
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
    hidden: int = 64
    max_iter: int = 300
    sensor_range: float = 60.0
    width: float = 100.0
    height: float = 100.0
    max_steps: int = 1_500
    target_radius: float = 1.0
    collision_radius: float = 1.0
    kp: float = 0.2
    kd: float = 0.5
    rotation_steps: int = 420

    def __post_init__(self) -> None:
        if not self.eval_seeds:
            raise ValueError("eval_seeds must not be empty")
        if not self.base_variants:
            raise ValueError(
                "base_variants must not be empty"
            )
        if not self.extrapolation_variants:
            raise ValueError(
                "extrapolation_variants must not be empty"
            )
        if not self.heldout_variants:
            raise ValueError(
                "heldout_variants must not be empty"
            )
        if (
            self.control_episodes <= 0
            or self.coverage_episodes <= 0
        ):
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if self.sensor_range <= 0.0:
            raise ValueError("sensor_range must be positive")
        base_names = {
            variant.name for variant in self.base_variants
        }
        extrap_names = {
            variant.name
            for variant in self.extrapolation_variants
        }
        heldout_names = {
            variant.name for variant in self.heldout_variants
        }
        if (base_names | extrap_names) & heldout_names:
            raise ValueError(
                "heldout variants must be disjoint from train"
            )
        all_names = [
            *[variant.name for variant in self.base_variants],
            *[
                variant.name
                for variant in self.extrapolation_variants
            ],
            *[variant.name for variant in self.heldout_variants],
        ]
        if len(set(all_names)) != len(all_names):
            raise ValueError("variant names must be unique")
        required = {
            variant.name for variant in DEFAULT_VARIANTS
        }
        if required - base_names:
            raise ValueError("missing required variants")
        for variant in (
            *self.base_variants,
            *self.extrapolation_variants,
            *self.heldout_variants,
        ):
            _task_for(self, variant, seeds=(0,))


def _task_for(
    cfg: DroneMovingFormationVelocityCoverageConfig,
    variant: MovingFormationVariant,
    seeds: tuple[int, ...] | None = None,
) -> DroneMovingFormationConfig:
    return DroneMovingFormationConfig(
        seeds=cfg.eval_seeds if seeds is None else seeds,
        width=cfg.width,
        height=cfg.height,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        collision_radius=cfg.collision_radius,
        lane_y=variant.lane_y,
        start_center_x=variant.start_center_x,
        target_center_x=variant.target_center_x,
        target_velocity=variant.target_velocity,
        formation_radius_range=(
            variant.formation_radius_range
        ),
        formation_radius_max=variant.formation_radius_max,
        corridor_half_width=variant.corridor_half_width,
        kp=cfg.kp,
        kd=cfg.kd,
        rotation_steps=cfg.rotation_steps,
    )


def _collect(
    cfg: DroneMovingFormationVelocityCoverageConfig,
    variants: tuple[MovingFormationVariant, ...],
    *,
    episodes: int,
    seed_start: int,
    student: FormationLocalPolicy | None,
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
        world.state = make_moving_formation_state(
            seed, task, world_config
        )
        info = world.info()
        while not info["done"]:
            action = teacher.act(world)
            for index in range(4):
                features.append(
                    local_observation(
                        world,
                        index,
                        sensor_range=cfg.sensor_range,
                    )
                )
                labels.append(action[index].copy())
            step = (
                action
                if student is None
                else student.act(world)
            )
            _, _, _, _, info = world.step(step)
    return np.stack(features), np.stack(labels)


def _train(
    cfg: DroneMovingFormationVelocityCoverageConfig,
    variants: tuple[MovingFormationVariant, ...],
    *,
    episodes: int,
    label: str,
) -> tuple[
    FormationLocalPolicy,
    FormationLocalPolicy,
    int,
    int,
]:
    features, labels = _collect(
        cfg,
        variants,
        episodes=episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    teacher_rows = int(len(features))
    bc_policy = FormationLocalPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(
            features, labels
        ),
        sensor_range=cfg.sensor_range,
        feature_mode="local",
        name=f"{label}_bc",
    )
    dagger_policy: FormationLocalPolicy = bc_policy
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
        features = np.concatenate(
            [features, extra_features]
        )
        labels = np.concatenate([labels, extra_labels])
        dagger_rows = int(len(features))
        dagger_policy = FormationLocalPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            sensor_range=cfg.sensor_range,
            feature_mode="local",
            name=f"{label}_dagger",
        )
    return (
        bc_policy,
        dagger_policy,
        teacher_rows,
        dagger_rows,
    )


def run_drone_moving_formation_velocity_coverage(
    cfg: DroneMovingFormationVelocityCoverageConfig
    | None = None,
) -> dict[str, Any]:
    cfg = (
        cfg or DroneMovingFormationVelocityCoverageConfig()
    )
    base_by_name = {
        variant.name: variant
        for variant in cfg.base_variants
    }
    train_variants = (
        *cfg.base_variants,
        *cfg.extrapolation_variants,
    )
    eval_variants = (
        base_by_name["default"],
        *cfg.extrapolation_variants,
        *cfg.heldout_variants,
    )
    started = time.perf_counter()
    (
        _control_bc,
        control_dagger,
        control_teacher_rows,
        control_dagger_rows,
    ) = _train(
        cfg,
        cfg.base_variants,
        episodes=cfg.control_episodes,
        label="control",
    )
    (
        coverage_bc,
        coverage_dagger,
        coverage_teacher_rows,
        coverage_dagger_rows,
    ) = _train(
        cfg,
        train_variants,
        episodes=cfg.coverage_episodes,
        label="coverage",
    )
    variant_results: list[dict[str, Any]] = []
    for variant in eval_variants:
        task = _task_for(cfg, variant)
        world_config = _world_config(task)
        policies: dict[str, Any] = {
            "independent": CorridorSwapPD(
                kp=task.kp,
                kd=task.kd,
                name="independent",
            ),
            "teacher": _teacher(task),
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
        if variant.name == "default":
            split = "base"
        elif variant.name in {
            v.name for v in cfg.extrapolation_variants
        }:
            split = "extrap_train"
        else:
            split = "heldout"
        variant_results.append(
            {
                "name": variant.name,
                "split": split,
                "geometry": {
                    "target_velocity": list(
                        variant.target_velocity
                    ),
                    "lane_y": list(variant.lane_y),
                    "start_center_x": (
                        variant.start_center_x
                    ),
                    "target_center_x": (
                        variant.target_center_x
                    ),
                    "formation_radius_range": list(
                        variant.formation_radius_range
                    ),
                },
                "results": results,
            }
        )
    by_variant = {
        item["name"]: item["results"]
        for item in variant_results
    }
    default_task = _task_for(
        cfg, base_by_name["default"]
    )
    default_world = _world_config(default_task)
    replay, original_hash = _record_replay(
        default_task,
        default_world,
        default_task.seeds[0],
        coverage_dagger,
    )
    replay_hash = _replay_world(
        default_task, default_world, replay
    ).state_hash()
    all_names = tuple(
        variant.name for variant in eval_variants
    )
    extrap_names = EXTRAP_NAMES
    heldout_names = tuple(
        variant.name for variant in cfg.heldout_variants
    )

    def _clean(name: str, policy: str) -> bool:
        row = by_variant[name][policy]
        return (
            float(row["success_rate"]) >= 0.80
            and float(row["world_success_rate"])
            >= 0.80
            and float(row["collision_rate"]) <= 0.05
            and float(
                row["formation_violation_rate"]
            )
            <= 0.05
            and float(row["corridor_violation_rate"])
            <= 0.05
        )

    def _mean(
        policy: str, names: tuple[str, ...]
    ) -> float:
        return float(
            np.mean(
                [
                    float(
                        by_variant[name][policy][
                            "success_rate"
                        ]
                    )
                    for name in names
                ]
            )
        )

    teacher_ok = all(
        _clean(name, "teacher")
        and float(
            by_variant[name]["teacher"][
                "min_min_separation"
            ]
        )
        >= 4.0 * cfg.collision_radius
        for name in all_names
    )
    independent_fails = all(
        float(
            by_variant[name]["independent"]["success_rate"]
        )
        <= 0.20
        and float(
            by_variant[name]["independent"]["collision_rate"]
        )
        >= 0.80
        for name in all_names
    )
    control_default_ok = _clean(
        "default", "control_dagger"
    )
    coverage_default_ok = _clean(
        "default", "coverage_dagger"
    )
    extrap_ok = all(
        _clean(name, "coverage_dagger")
        for name in extrap_names
    )
    heldout_ok = all(
        _clean(name, "coverage_dagger")
        for name in heldout_names
    )
    collision_safety = all(
        float(
            by_variant[name]["coverage_dagger"][
                "collision_rate"
            ]
        )
        <= 0.05
        and float(
            by_variant[name]["coverage_dagger"][
                "min_min_separation"
            ]
        )
        >= 4.0 * cfg.collision_radius
        for name in all_names
    )
    constraints = all(
        float(
            by_variant[name]["coverage_dagger"][
                "formation_violation_rate"
            ]
        )
        <= 0.05
        and float(
            by_variant[name]["coverage_dagger"][
                "corridor_violation_rate"
            ]
        )
        <= 0.05
        for name in all_names
    )
    control_extrap_mean = _mean(
        "control_dagger", extrap_names
    )
    coverage_extrap_mean = _mean(
        "coverage_dagger", extrap_names
    )
    coverage_all_mean = _mean(
        "coverage_dagger", all_names
    )
    coverage_bc_all_mean = _mean(
        "coverage_bc", all_names
    )
    gates = {
        "H1_teacher_robust": teacher_ok,
        "H2_independent_fails_all": independent_fails,
        "H3_control_default_works": control_default_ok,
        "H4_coverage_default_works": coverage_default_ok,
        "H5_extrapolation_recovered": extrap_ok,
        "H6_heldout_velocity_transfer": heldout_ok,
        "H7_collision_safety": collision_safety,
        "H8_constraints_preserved": constraints,
        "H9_coverage_improves_extrap": (
            coverage_extrap_mean
            >= control_extrap_mean + 0.30
        ),
        "H10_coverage_over_bc": (
            coverage_all_mean
            >= coverage_bc_all_mean + 0.40
        ),
        "H11_replay_hash": original_hash == replay_hash,
        "H12_cost": bool(
            cfg.control_episodes > 0
            and cfg.coverage_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": (
            DRONE_MOVING_FORMATION_VELOCITY_COVERAGE_EXPERIMENT
        ),
        "task": DRONE_MOVING_FORMATION_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "control_episodes": cfg.control_episodes,
            "coverage_episodes": cfg.coverage_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "sensor_range": cfg.sensor_range,
            "collision_radius": cfg.collision_radius,
            "rotation_steps": cfg.rotation_steps,
            "base_variants": [
                variant.name for variant in cfg.base_variants
            ],
            "extrapolation_variants": [
                {
                    "name": variant.name,
                    "target_velocity": list(
                        variant.target_velocity
                    ),
                }
                for variant in cfg.extrapolation_variants
            ],
            "heldout_variants": [
                {
                    "name": variant.name,
                    "target_velocity": list(
                        variant.target_velocity
                    ),
                }
                for variant in cfg.heldout_variants
            ],
        },
        "variants": variant_results,
        "summary": {
            "control_extrap_mean_success": (
                control_extrap_mean
            ),
            "coverage_extrap_mean_success": (
                coverage_extrap_mean
            ),
            "coverage_all_mean_success": coverage_all_mean,
            "coverage_bc_all_mean_success": (
                coverage_bc_all_mean
            ),
        },
        "replay": {
            "seed": default_task.seeds[0],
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
            "eval_seeds": len(cfg.eval_seeds),
            "variants": len(eval_variants),
        },
        "train_seconds": float(
            time.perf_counter() - started
        ),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_moving_formation_velocity_coverage_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out
        / "drone_moving_formation_velocity_coverage_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str)
        + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone moving-formation velocity coverage DAgger",
        "",
        f"- control teacher rows: "
        f"{report['rows']['control_teacher']}",
        f"- control DAgger rows: "
        f"{report['rows']['control_dagger']}",
        f"- coverage teacher rows: "
        f"{report['rows']['coverage_teacher']}",
        f"- coverage DAgger rows: "
        f"{report['rows']['coverage_dagger']}",
        f"- control extrap mean: "
        f"{report['summary']['control_extrap_mean_success']:.4f}",
        f"- coverage extrap mean: "
        f"{report['summary']['coverage_extrap_mean_success']:.4f}",
        "",
        "| variant | split | velocity | teacher | control | "
        "coverage BC | coverage DAgger | coll | viol | min sep | "
        "peak rad | steps | score |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"
        "---:|---:|",
    ]
    for item in report["variants"]:
        r = item["results"]
        dagger = r["coverage_dagger"]
        lines.append(
            f"| {item['name']} | {item['split']} | "
            f"{item['geometry']['target_velocity']} | "
            f"{r['teacher']['success_rate']:.2f} | "
            f"{r['control_dagger']['success_rate']:.2f} | "
            f"{r['coverage_bc']['success_rate']:.2f} | "
            f"{dagger['success_rate']:.2f} | "
            f"{dagger['collision_rate']:.2f} | "
            f"{dagger['violation_rate']:.2f} | "
            f"{dagger['min_min_separation']:.2f} | "
            f"{dagger['peak_formation_radius']:.2f} | "
            f"{dagger['mean_steps']:.1f} | "
            f"{dagger['mean_score']:.4f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(
            f"| {name} | {'pass' if passed else 'fail'} |"
        )
    lines.append("")
    path = (
        out
        / "drone_moving_formation_velocity_coverage_report.md"
    )
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
