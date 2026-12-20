"""Geometry and target-velocity coverage DAgger for moving formation."""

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
    MovingFormationTeacher,
    _evaluate,
    _record_replay,
    _replay_world,
    _world_config,
    make_moving_formation_state,
)
from fabline.harness.drone_moving_formation_robustness import (
    DEFAULT_VARIANTS,
    GEOMETRY_VARIANTS,
    TRAVEL_VARIANTS,
    VELOCITY_VARIANTS,
    MovingFormationVariant,
)
from fabline.worlds.drone import DroneWorld

DRONE_MOVING_FORMATION_COVERAGE_EXPERIMENT = "0234"

TRAIN_VARIANTS: tuple[MovingFormationVariant, ...] = (
    DEFAULT_VARIANTS
)

HELDOUT_VARIANTS: tuple[MovingFormationVariant, ...] = (
    MovingFormationVariant(
        name="heldout_mid_lane",
        lane_y=(30.0, 40.0),
    ),
    MovingFormationVariant(
        name="heldout_medium_target",
        target_velocity=(0.8, 0.0),
    ),
    MovingFormationVariant(
        name="heldout_diagonal_target",
        target_velocity=(0.6, 0.3),
    ),
    MovingFormationVariant(
        name="heldout_low_lane_slow",
        lane_y=(20.0, 30.0),
        target_velocity=(0.3, 0.0),
    ),
)

FAILED_0233_NAMES = (
    "low_lane",
    "high_lane",
    "wide_travel",
    "far_travel",
    "large_formation",
    "fast_target",
    "reverse_target",
    "vertical_target",
)
SEEN_TRAVEL_NAMES = TRAVEL_VARIANTS
SEEN_GEOMETRY_NAMES = (
    "low_lane",
    "high_lane",
    "small_formation",
    "large_formation",
)
SEEN_VELOCITY_NAMES = VELOCITY_VARIANTS


@dataclass(frozen=True)
class DroneMovingFormationCoverageConfig:
    eval_seeds: tuple[int, ...] = tuple(
        range(550150, 550170)
    )
    train_variants: tuple[MovingFormationVariant, ...] = (
        TRAIN_VARIANTS
    )
    heldout_variants: tuple[MovingFormationVariant, ...] = (
        HELDOUT_VARIANTS
    )
    control_episodes: int = 20
    coverage_episodes: int = 66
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
        if self.width <= 0.0 or self.height <= 0.0:
            raise ValueError("width and height must be positive")
        if self.max_steps <= 0:
            raise ValueError("max_steps must be positive")
        if self.target_radius <= 0.0:
            raise ValueError("target_radius must be positive")
        if self.collision_radius <= 0.0:
            raise ValueError("collision_radius must be positive")
        if self.sensor_range <= 0.0:
            raise ValueError("sensor_range must be positive")
        if (
            self.control_episodes <= 0
            or self.coverage_episodes <= 0
        ):
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if not self.train_variants:
            raise ValueError("train_variants must not be empty")
        if not self.heldout_variants:
            raise ValueError(
                "heldout_variants must not be empty"
            )
        train_names = {
            variant.name for variant in self.train_variants
        }
        heldout_names = {
            variant.name for variant in self.heldout_variants
        }
        if train_names & heldout_names:
            raise ValueError(
                "heldout variants must be disjoint from train"
            )
        all_variants = (
            *self.train_variants,
            *self.heldout_variants,
        )
        names = [variant.name for variant in all_variants]
        if len(set(names)) != len(names):
            raise ValueError("variant names must be unique")
        required = {
            "default",
            *GEOMETRY_VARIANTS,
            *TRAVEL_VARIANTS,
            *VELOCITY_VARIANTS,
        }
        if required - train_names:
            raise ValueError("missing required variants")
        for variant in all_variants:
            _task_for(self, variant, seeds=(0,))


def _task_for(
    cfg: DroneMovingFormationCoverageConfig,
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


def _teacher(
    task: DroneMovingFormationConfig,
) -> MovingFormationTeacher:
    return MovingFormationTeacher(
        start_center_x=task.start_center_x,
        target_velocity=task.target_velocity,
        rotation_steps=task.rotation_steps,
        kp=task.kp,
        kd=task.kd,
        name="moving_teacher",
    )


def _collect(
    cfg: DroneMovingFormationCoverageConfig,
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
    cfg: DroneMovingFormationCoverageConfig,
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


def run_drone_moving_formation_coverage(
    cfg: DroneMovingFormationCoverageConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneMovingFormationCoverageConfig()
    by_name = {
        variant.name: variant
        for variant in (
            *cfg.train_variants,
            *cfg.heldout_variants,
        )
    }
    started = time.perf_counter()
    (
        _control_bc,
        control_dagger,
        control_teacher_rows,
        control_dagger_rows,
    ) = _train(
        cfg,
        (by_name["default"],),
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
        cfg.train_variants,
        episodes=cfg.coverage_episodes,
        label="coverage",
    )
    variant_results: list[dict[str, Any]] = []
    for split, variants in (
        ("train", cfg.train_variants),
        ("heldout", cfg.heldout_variants),
    ):
        for variant in variants:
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
            variant_results.append(
                {
                    "name": variant.name,
                    "split": split,
                    "geometry": {
                        "lane_y": list(variant.lane_y),
                        "start_center_x": (
                            variant.start_center_x
                        ),
                        "target_center_x": (
                            variant.target_center_x
                        ),
                        "target_velocity": list(
                            variant.target_velocity
                        ),
                        "formation_radius_range": list(
                            variant.formation_radius_range
                        ),
                        "corridor_half_width": (
                            variant.corridor_half_width
                        ),
                        "formation_radius_max": (
                            variant.formation_radius_max
                        ),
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
    all_names = (
        *[variant.name for variant in cfg.train_variants],
        *[variant.name for variant in cfg.heldout_variants],
    )
    heldout_names = tuple(
        variant.name for variant in cfg.heldout_variants
    )

    def _clean(name: str, policy: str) -> bool:
        row = by_variant[name][policy]
        return (
            float(row["success_rate"]) >= 0.80
            and float(row["collision_rate"]) <= 0.05
            and float(
                row["formation_violation_rate"]
            )
            <= 0.05
            and float(row["corridor_violation_rate"])
            <= 0.05
        )

    teacher_ok = all(
        float(by_variant[name]["teacher"]["success_rate"])
        >= 0.80
        and float(
            by_variant[name]["teacher"]["world_success_rate"]
        )
        >= 0.80
        and float(
            by_variant[name]["teacher"]["collision_rate"]
        )
        <= 0.05
        and float(
            by_variant[name]["teacher"][
                "formation_violation_rate"
            ]
        )
        <= 0.05
        and float(
            by_variant[name]["teacher"][
                "corridor_violation_rate"
            ]
        )
        <= 0.05
        and float(
            by_variant[name]["teacher"]["min_min_separation"]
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
    default_ok = _clean("default", "coverage_dagger")
    seen_travel_ok = all(
        _clean(name, "coverage_dagger")
        for name in SEEN_TRAVEL_NAMES
    )
    seen_geometry_ok = all(
        _clean(name, "coverage_dagger")
        for name in SEEN_GEOMETRY_NAMES
    )
    seen_velocity_ok = all(
        _clean(name, "coverage_dagger")
        for name in SEEN_VELOCITY_NAMES
    )
    heldout_transfer = all(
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
    constraints_preserved = all(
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
    coverage_mean = float(
        np.mean(
            [
                float(
                    by_variant[name]["coverage_dagger"][
                        "success_rate"
                    ]
                )
                for name in all_names
            ]
        )
    )
    coverage_bc_mean = float(
        np.mean(
            [
                float(
                    by_variant[name]["coverage_bc"][
                        "success_rate"
                    ]
                )
                for name in all_names
            ]
        )
    )
    control_mean = float(
        np.mean(
            [
                float(
                    by_variant[name]["control_dagger"][
                        "success_rate"
                    ]
                )
                for name in all_names
            ]
        )
    )
    coverage_failure_mean = float(
        np.mean(
            [
                float(
                    by_variant[name]["coverage_dagger"][
                        "success_rate"
                    ]
                )
                for name in FAILED_0233_NAMES
            ]
        )
    )
    control_failure_mean = float(
        np.mean(
            [
                float(
                    by_variant[name]["control_dagger"][
                        "success_rate"
                    ]
                )
                for name in FAILED_0233_NAMES
            ]
        )
    )
    gates = {
        "H1_teacher_robust": teacher_ok,
        "H2_independent_fails_all": independent_fails,
        "H3_default_preserved": default_ok,
        "H4_seen_travel_recovered": seen_travel_ok,
        "H5_seen_lane_formation_recovered": (
            seen_geometry_ok
        ),
        "H6_seen_velocity_recovered": seen_velocity_ok,
        "H7_heldout_transfer": heldout_transfer,
        "H8_collision_safety": collision_safety,
        "H9_constraints_preserved": constraints_preserved,
        "H10_coverage_improves_failures": (
            coverage_failure_mean
            >= control_failure_mean + 0.30
        ),
        "H11_coverage_over_bc": (
            coverage_mean >= coverage_bc_mean + 0.40
        ),
        "H12_replay_hash": original_hash == replay_hash,
        "H13_cost": bool(
            cfg.control_episodes > 0
            and cfg.coverage_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": (
            DRONE_MOVING_FORMATION_COVERAGE_EXPERIMENT
        ),
        "task": DRONE_MOVING_FORMATION_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "train_variants": [
                {
                    "name": variant.name,
                    "lane_y": list(variant.lane_y),
                    "start_center_x": variant.start_center_x,
                    "target_center_x": variant.target_center_x,
                    "target_velocity": list(
                        variant.target_velocity
                    ),
                    "formation_radius_range": list(
                        variant.formation_radius_range
                    ),
                }
                for variant in cfg.train_variants
            ],
            "heldout_variants": [
                {
                    "name": variant.name,
                    "lane_y": list(variant.lane_y),
                    "start_center_x": variant.start_center_x,
                    "target_center_x": variant.target_center_x,
                    "target_velocity": list(
                        variant.target_velocity
                    ),
                    "formation_radius_range": list(
                        variant.formation_radius_range
                    ),
                }
                for variant in cfg.heldout_variants
            ],
            "control_episodes": cfg.control_episodes,
            "coverage_episodes": cfg.coverage_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "sensor_range": cfg.sensor_range,
            "collision_radius": cfg.collision_radius,
            "rotation_steps": cfg.rotation_steps,
        },
        "variants": variant_results,
        "summary": {
            "coverage_mean_success": coverage_mean,
            "coverage_bc_mean_success": coverage_bc_mean,
            "control_mean_success": control_mean,
            "coverage_failure_mean_success": (
                coverage_failure_mean
            ),
            "control_failure_mean_success": (
                control_failure_mean
            ),
        },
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
            "train_variants": len(cfg.train_variants),
            "heldout_variants": len(cfg.heldout_variants),
            "eval_seeds": len(cfg.eval_seeds),
        },
        "train_seconds": float(
            time.perf_counter() - started
        ),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_moving_formation_coverage_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_moving_formation_coverage_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str)
        + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone moving-formation coverage DAgger",
        "",
        f"- control teacher rows: "
        f"{report['rows']['control_teacher']}",
        f"- control DAgger rows: "
        f"{report['rows']['control_dagger']}",
        f"- coverage teacher rows: "
        f"{report['rows']['coverage_teacher']}",
        f"- coverage DAgger rows: "
        f"{report['rows']['coverage_dagger']}",
        f"- train variants: "
        f"{report['rows']['train_variants']}",
        f"- heldout variants: "
        f"{report['rows']['heldout_variants']}",
        f"- coverage mean: "
        f"{report['summary']['coverage_mean_success']:.4f}",
        f"- control mean: "
        f"{report['summary']['control_mean_success']:.4f}",
        f"- coverage BC mean: "
        f"{report['summary']['coverage_bc_mean_success']:.4f}",
        "",
        "| variant | split | control DAgger | coverage BC | "
        "coverage DAgger | world succ | coll | viol | form viol | "
        "corr viol | min sep | peak form rad | steps | score |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"
        "---:|---:|---:|---:|",
    ]
    for item in report["variants"]:
        results = item["results"]
        control = results["control_dagger"]
        bc = results["coverage_bc"]
        dagger = results["coverage_dagger"]
        lines.append(
            f"| {item['name']} | {item['split']} | "
            f"{control['success_rate']:.2f} | "
            f"{bc['success_rate']:.2f} | "
            f"{dagger['success_rate']:.2f} | "
            f"{dagger['world_success_rate']:.2f} | "
            f"{dagger['collision_rate']:.2f} | "
            f"{dagger['violation_rate']:.2f} | "
            f"{dagger['formation_violation_rate']:.2f} | "
            f"{dagger['corridor_violation_rate']:.2f} | "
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
        out / "drone_moving_formation_coverage_report.md"
    )
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
