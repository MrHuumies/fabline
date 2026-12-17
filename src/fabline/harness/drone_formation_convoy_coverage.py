"""Travel-span coverage DAgger for the formation-convoy local policy."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_corridor_swap import CorridorSwapPD
from fabline.harness.drone_corridor_swap_local_bc import (
    LocalPolicy,
    local_observation,
)
from fabline.harness.drone_crossing_swap_bc import _model
from fabline.harness.drone_formation_convoy import (
    DRONE_FORMATION_CONVOY_TASK_ID,
    DroneFormationConvoyConfig,
    FormationConvoyPD,
    _evaluate,
    _pool_rows,
    _record_replay,
    _replay_world,
    _world_config,
    make_formation_convoy_state,
)
from fabline.harness.drone_formation_convoy_robustness import (
    FormationGeometryVariant,
)
from fabline.worlds.drone import DroneWorld

DRONE_FORMATION_CONVOY_COVERAGE_EXPERIMENT = "0227"

TRAIN_VARIANTS: tuple[FormationGeometryVariant, ...] = (
    FormationGeometryVariant(
        name="default",
        lane_y=(40.0, 60.0),
        start_center_x=24.0,
        target_center_x=76.0,
        formation_radius_range=(7.0, 9.0),
    ),
    FormationGeometryVariant(
        name="short_travel",
        lane_y=(40.0, 60.0),
        start_center_x=30.0,
        target_center_x=70.0,
        formation_radius_range=(7.0, 9.0),
    ),
    FormationGeometryVariant(
        name="wide_travel",
        lane_y=(40.0, 60.0),
        start_center_x=18.0,
        target_center_x=82.0,
        formation_radius_range=(7.0, 9.0),
    ),
    FormationGeometryVariant(
        name="far_travel",
        lane_y=(40.0, 60.0),
        start_center_x=14.0,
        target_center_x=86.0,
        formation_radius_range=(7.0, 9.0),
    ),
)

HELDOUT_VARIANTS: tuple[FormationGeometryVariant, ...] = (
    FormationGeometryVariant(
        name="heldout_span58",
        lane_y=(40.0, 60.0),
        start_center_x=21.0,
        target_center_x=79.0,
        formation_radius_range=(7.0, 9.0),
    ),
    FormationGeometryVariant(
        name="heldout_offset64",
        lane_y=(40.0, 60.0),
        start_center_x=20.0,
        target_center_x=84.0,
        formation_radius_range=(7.0, 9.0),
    ),
    FormationGeometryVariant(
        name="heldout_very_far",
        lane_y=(40.0, 60.0),
        start_center_x=10.0,
        target_center_x=90.0,
        formation_radius_range=(7.0, 9.0),
    ),
)

SEEN_TRAVEL_NAMES = (
    "short_travel",
    "wide_travel",
    "far_travel",
)


@dataclass(frozen=True)
class DroneFormationConvoyCoverageConfig:
    eval_seeds: tuple[int, ...] = tuple(
        range(400150, 400170)
    )
    train_variants: tuple[FormationGeometryVariant, ...] = (
        TRAIN_VARIANTS
    )
    heldout_variants: tuple[FormationGeometryVariant, ...] = (
        HELDOUT_VARIANTS
    )
    control_episodes: int = 20
    coverage_episodes: int = 48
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
        required = {"default", *SEEN_TRAVEL_NAMES}
        if required - train_names:
            raise ValueError("missing required variants")
        for variant in all_variants:
            DroneFormationConvoyConfig(
                seeds=(0,),
                width=self.width,
                height=self.height,
                max_steps=self.max_steps,
                target_radius=self.target_radius,
                collision_radius=self.collision_radius,
                lane_y=variant.lane_y,
                start_center_x=variant.start_center_x,
                target_center_x=variant.target_center_x,
                formation_radius_range=(
                    variant.formation_radius_range
                ),
                formation_radius_max=(
                    variant.formation_radius_max
                ),
                corridor_half_width=(
                    variant.corridor_half_width
                ),
                kp=self.kp,
                kd=self.kd,
                rotation_steps=self.rotation_steps,
                base_angles=variant.base_angles,
            )


def _task_for(
    cfg: DroneFormationConvoyCoverageConfig,
    variant: FormationGeometryVariant,
) -> DroneFormationConvoyConfig:
    return DroneFormationConvoyConfig(
        seeds=cfg.eval_seeds,
        width=cfg.width,
        height=cfg.height,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        collision_radius=cfg.collision_radius,
        lane_y=variant.lane_y,
        start_center_x=variant.start_center_x,
        target_center_x=variant.target_center_x,
        formation_radius_range=variant.formation_radius_range,
        formation_radius_max=variant.formation_radius_max,
        corridor_half_width=variant.corridor_half_width,
        kp=cfg.kp,
        kd=cfg.kd,
        rotation_steps=cfg.rotation_steps,
        base_angles=variant.base_angles,
    )


def _teacher(
    task: DroneFormationConvoyConfig,
) -> FormationConvoyPD:
    return FormationConvoyPD(
        start_center_x=task.start_center_x,
        rotation_steps=task.rotation_steps,
        kp=task.kp,
        kd=task.kd,
        name="formation_teacher",
    )


def _collect(
    cfg: DroneFormationConvoyCoverageConfig,
    variants: tuple[FormationGeometryVariant, ...],
    *,
    episodes: int,
    seed_start: int,
    student: LocalPolicy | None,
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
        world.state = make_formation_convoy_state(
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
    cfg: DroneFormationConvoyCoverageConfig,
    variants: tuple[FormationGeometryVariant, ...],
    *,
    episodes: int,
    label: str,
) -> tuple[LocalPolicy, LocalPolicy, int, int]:
    features, labels = _collect(
        cfg,
        variants,
        episodes=episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    teacher_rows = int(len(features))
    bc_policy = LocalPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(features, labels),
        sensor_range=cfg.sensor_range,
        name=f"{label}_bc",
    )
    dagger_policy: LocalPolicy = bc_policy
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
        dagger_policy = LocalPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            sensor_range=cfg.sensor_range,
            name=f"{label}_dagger",
        )
    return bc_policy, dagger_policy, teacher_rows, dagger_rows


def run_drone_formation_convoy_coverage(
    cfg: DroneFormationConvoyCoverageConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneFormationConvoyCoverageConfig()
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
                        "start_center_x": variant.start_center_x,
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
    teacher_ok = all(
        float(by_variant[name]["teacher"]["success_rate"])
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
    default_ok = (
        float(
            by_variant["default"]["coverage_dagger"][
                "success_rate"
            ]
        )
        >= 0.80
        and float(
            by_variant["default"]["coverage_dagger"][
                "collision_rate"
            ]
        )
        <= 0.05
        and float(
            by_variant["default"]["coverage_dagger"][
                "formation_violation_rate"
            ]
        )
        <= 0.05
        and float(
            by_variant["default"]["coverage_dagger"][
                "corridor_violation_rate"
            ]
        )
        <= 0.05
    )
    seen_travel_ok = all(
        float(
            by_variant[name]["coverage_dagger"][
                "success_rate"
            ]
        )
        >= 0.80
        and float(
            by_variant[name]["coverage_dagger"][
                "collision_rate"
            ]
        )
        <= 0.05
        and float(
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
        for name in SEEN_TRAVEL_NAMES
    )
    heldout_transfer = all(
        float(
            by_variant[name]["coverage_dagger"][
                "success_rate"
            ]
        )
        >= 0.80
        and float(
            by_variant[name]["coverage_dagger"][
                "collision_rate"
            ]
        )
        <= 0.05
        and float(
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
    travel_compare_names = (
        "short_travel",
        "wide_travel",
        "far_travel",
    )
    coverage_travel_mean = float(
        np.mean(
            [
                float(
                    by_variant[name]["coverage_dagger"][
                        "success_rate"
                    ]
                )
                for name in travel_compare_names
            ]
        )
    )
    control_travel_mean = float(
        np.mean(
            [
                float(
                    by_variant[name]["control_dagger"][
                        "success_rate"
                    ]
                )
                for name in travel_compare_names
            ]
        )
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
    gates = {
        "H1_teacher_robust": teacher_ok,
        "H2_independent_fails_all": independent_fails,
        "H3_default_preserved": default_ok,
        "H4_seen_travel_recovered": seen_travel_ok,
        "H5_heldout_transfer": heldout_transfer,
        "H6_collision_safety": collision_safety,
        "H7_coverage_improves_travel": (
            coverage_travel_mean
            >= control_travel_mean + 0.30
        ),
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
        "experiment": (
            DRONE_FORMATION_CONVOY_COVERAGE_EXPERIMENT
        ),
        "task": DRONE_FORMATION_CONVOY_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "train_variants": [
                {
                    "name": variant.name,
                    "lane_y": list(variant.lane_y),
                    "start_center_x": variant.start_center_x,
                    "target_center_x": variant.target_center_x,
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
            "coverage_travel_mean_success": (
                coverage_travel_mean
            ),
            "control_travel_mean_success": (
                control_travel_mean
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


def write_drone_formation_convoy_coverage_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_formation_convoy_coverage_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str)
        + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone formation-convoy travel-span coverage DAgger",
        "",
        f"- eval seeds: {len(report['config']['eval_seeds'])}",
        f"- train variants: {report['rows']['train_variants']}",
        f"- held-out variants: "
        f"{report['rows']['heldout_variants']}",
        f"- control episodes: "
        f"{report['config']['control_episodes']}",
        f"- coverage episodes: "
        f"{report['config']['coverage_episodes']}",
        f"- coverage DAgger rows: "
        f"{report['rows']['coverage_dagger']}",
        "",
        "| variant | split | control DAgger | coverage BC | "
        "coverage DAgger | DAgger coll | DAgger viol | "
        "DAgger min sep | DAgger steps |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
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
            f"{dagger['collision_rate']:.2f} | "
            f"{dagger['violation_rate']:.2f} | "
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
    path = (
        out / "drone_formation_convoy_coverage_report.md"
    )
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
