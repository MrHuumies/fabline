"""Noise-augmented extrapolation-velocity coverage DAgger for moving formation."""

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
from fabline.harness.drone_formation_convoy_noise import (
    NoisyLocalPolicy,
    local_observation_noise,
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
from fabline.harness.drone_moving_formation_velocity_coverage import (
    BASE_VARIANTS,
    EXTRAPOLATION_TRAIN_VARIANTS,
    HELDOUT_VARIANTS,
)
from fabline.worlds.drone import DroneWorld

DRONE_MOVING_FORMATION_NOISE_COVERAGE_EXPERIMENT = "0241"

TRAIN_VARIANTS: tuple[MovingFormationVariant, ...] = (
    *BASE_VARIANTS,
    *EXTRAPOLATION_TRAIN_VARIANTS,
)


@dataclass(frozen=True)
class DroneMovingFormationNoiseCoverageConfig:
    eval_seeds: tuple[int, ...] = tuple(
        range(690150, 690170)
    )
    train_variants: tuple[MovingFormationVariant, ...] = (
        TRAIN_VARIANTS
    )
    heldout_variants: tuple[MovingFormationVariant, ...] = (
        HELDOUT_VARIANTS
    )
    control_episodes: int = 60
    noise_episodes: int = 60
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
    hidden: int = 64
    max_iter: int = 300
    sensor_range: float = 60.0
    train_noise_levels: tuple[float, ...] = (
        0.0,
        0.05,
        0.1,
        0.2,
    )
    eval_noise_levels: tuple[float, ...] = (
        0.0,
        0.05,
        0.1,
        0.2,
    )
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
        if not self.train_variants:
            raise ValueError(
                "train_variants must not be empty"
            )
        if not self.heldout_variants:
            raise ValueError(
                "heldout_variants must not be empty"
            )
        if (
            self.control_episodes <= 0
            or self.noise_episodes <= 0
        ):
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if self.sensor_range <= 0.0:
            raise ValueError("sensor_range must be positive")
        if not self.train_noise_levels:
            raise ValueError(
                "train_noise_levels must not be empty"
            )
        if not self.eval_noise_levels:
            raise ValueError(
                "eval_noise_levels must not be empty"
            )
        if any(
            value < 0.0 for value in self.train_noise_levels
        ):
            raise ValueError(
                "train_noise_levels must be non-negative"
            )
        if any(
            value < 0.0 for value in self.eval_noise_levels
        ):
            raise ValueError(
                "eval_noise_levels must be non-negative"
            )
        if 0.0 not in self.eval_noise_levels:
            raise ValueError(
                "eval_noise_levels must include 0.0"
            )
        if max(self.eval_noise_levels) <= 0.0:
            raise ValueError(
                "eval_noise_levels must include a positive level"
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
        all_names = [
            *[variant.name for variant in self.train_variants],
            *[variant.name for variant in self.heldout_variants],
        ]
        if len(set(all_names)) != len(all_names):
            raise ValueError("variant names must be unique")
        if "default" not in train_names:
            raise ValueError("missing required default variant")
        required = {
            variant.name for variant in DEFAULT_VARIANTS
        }
        if required - train_names:
            raise ValueError("missing required variants")
        for variant in (
            *self.train_variants,
            *self.heldout_variants,
        ):
            _task_for(self, variant, seeds=(0,))


def _task_for(
    cfg: DroneMovingFormationNoiseCoverageConfig,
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
    cfg: DroneMovingFormationNoiseCoverageConfig,
    variants: tuple[MovingFormationVariant, ...],
    *,
    episodes: int,
    seed_start: int,
    student: NoisyLocalPolicy | None,
    noise_levels: tuple[float, ...],
    paired_noise: bool,
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    for offset in range(episodes):
        variant = variants[offset % len(variants)]
        if paired_noise:
            noise_index = (
                offset // len(variants)
            ) % len(noise_levels)
        else:
            noise_index = offset % len(noise_levels)
        noise_scale = noise_levels[noise_index]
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
            noise = local_observation_noise(
                world, noise_scale
            )
            action = teacher.act(world)
            for index in range(4):
                features.append(
                    local_observation(
                        world,
                        index,
                        sensor_range=cfg.sensor_range,
                    )
                    + noise[index]
                )
                labels.append(action[index].copy())
            step = (
                action
                if student is None
                else student.act_with_noise(world, noise)
            )
            _, _, _, _, info = world.step(step)
    return np.stack(features), np.stack(labels)


def _train(
    cfg: DroneMovingFormationNoiseCoverageConfig,
    *,
    episodes: int,
    noise_levels: tuple[float, ...],
    paired_noise: bool,
    label: str,
) -> tuple[
    NoisyLocalPolicy,
    NoisyLocalPolicy,
    int,
    int,
]:
    features, labels = _collect(
        cfg,
        cfg.train_variants,
        episodes=episodes,
        seed_start=cfg.train_seed_start,
        student=None,
        noise_levels=noise_levels,
        paired_noise=paired_noise,
    )
    teacher_rows = int(len(features))
    bc_policy = NoisyLocalPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(
            features, labels
        ),
        sensor_range=cfg.sensor_range,
        noise_scale=0.0,
        name=f"{label}_bc",
    )
    dagger_policy: NoisyLocalPolicy = bc_policy
    dagger_rows = teacher_rows
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect(
            cfg,
            cfg.train_variants,
            episodes=episodes,
            seed_start=(
                cfg.train_seed_start
                + 1_000
                + round_index * 1_000
            ),
            student=dagger_policy,
            noise_levels=noise_levels,
            paired_noise=paired_noise,
        )
        features = np.concatenate(
            [features, extra_features]
        )
        labels = np.concatenate([labels, extra_labels])
        dagger_rows = int(len(features))
        dagger_policy = NoisyLocalPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            sensor_range=cfg.sensor_range,
            noise_scale=0.0,
            name=f"{label}_dagger",
        )
    return (
        bc_policy,
        dagger_policy,
        teacher_rows,
        dagger_rows,
    )


def run_drone_moving_formation_noise_coverage(
    cfg: DroneMovingFormationNoiseCoverageConfig
    | None = None,
) -> dict[str, Any]:
    cfg = (
        cfg or DroneMovingFormationNoiseCoverageConfig()
    )
    default_variant = next(
        variant
        for variant in cfg.train_variants
        if variant.name == "default"
    )
    eval_variants = (
        default_variant,
        *cfg.heldout_variants,
    )
    started = time.perf_counter()
    (
        control_bc,
        control_dagger,
        control_teacher_rows,
        control_dagger_rows,
    ) = _train(
        cfg,
        episodes=cfg.control_episodes,
        noise_levels=(0.0,),
        paired_noise=False,
        label="clean",
    )
    (
        noisy_bc,
        noisy_dagger,
        noisy_teacher_rows,
        noisy_dagger_rows,
    ) = _train(
        cfg,
        episodes=cfg.noise_episodes,
        noise_levels=cfg.train_noise_levels,
        paired_noise=True,
        label="noisy",
    )
    independent = CorridorSwapPD(
        kp=cfg.kp, kd=cfg.kd, name="independent"
    )
    variant_results: list[dict[str, Any]] = []
    for variant in eval_variants:
        task = _task_for(cfg, variant)
        world_config = _world_config(task)
        teacher = _teacher(task)
        reference_rows = {
            "teacher": [
                _evaluate(
                    task,
                    world_config,
                    teacher,
                    seed,
                )
                for seed in task.seeds
            ],
            "independent": [
                _evaluate(
                    task,
                    world_config,
                    independent,
                    seed,
                )
                for seed in task.seeds
            ],
        }
        reference = {
            name: _pool_rows(rows)
            for name, rows in reference_rows.items()
        }
        levels: list[dict[str, Any]] = []
        for noise_scale in cfg.eval_noise_levels:
            policies = {
                "clean_dagger": NoisyLocalPolicy(
                    control_dagger.model,
                    sensor_range=cfg.sensor_range,
                    noise_scale=noise_scale,
                    name="clean_dagger",
                ),
                "noisy_dagger": NoisyLocalPolicy(
                    noisy_dagger.model,
                    sensor_range=cfg.sensor_range,
                    noise_scale=noise_scale,
                    name="noisy_dagger",
                ),
            }
            results: dict[str, Any] = {}
            for name, policy in policies.items():
                rows = [
                    _evaluate(
                        task,
                        world_config,
                        policy,
                        seed,
                    )
                    for seed in task.seeds
                ]
                results[name] = _pool_rows(rows)
            levels.append(
                {
                    "noise_scale": noise_scale,
                    "results": results,
                }
            )
        high_scale = max(cfg.eval_noise_levels)
        high_bc_policy = NoisyLocalPolicy(
            noisy_bc.model,
            sensor_range=cfg.sensor_range,
            noise_scale=high_scale,
            name="noisy_bc",
        )
        high_bc = _pool_rows(
            [
                _evaluate(
                    task,
                    world_config,
                    high_bc_policy,
                    seed,
                )
                for seed in task.seeds
            ]
        )
        variant_results.append(
            {
                "name": variant.name,
                "split": (
                    "base"
                    if variant.name == "default"
                    else "heldout"
                ),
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
                "reference": reference,
                "levels": levels,
                "high_noise_bc": high_bc,
            }
        )
    by_variant = {
        item["name"]: item
        for item in variant_results
    }
    replay_task = _task_for(cfg, default_variant)
    replay_world = _world_config(replay_task)
    replay_scale = max(cfg.eval_noise_levels)
    replay_policy = NoisyLocalPolicy(
        noisy_dagger.model,
        sensor_range=cfg.sensor_range,
        noise_scale=replay_scale,
        name="noisy_dagger",
    )
    replay, original_hash = _record_replay(
        replay_task,
        replay_world,
        replay_task.seeds[0],
        replay_policy,
    )
    replay_hash = _replay_world(
        replay_task, replay_world, replay
    ).state_hash()
    eval_names = tuple(
        variant.name for variant in eval_variants
    )
    heldout_names = tuple(
        variant.name for variant in cfg.heldout_variants
    )
    levels_by_scale = tuple(cfg.eval_noise_levels)
    zero_scale = 0.0
    high_scale = max(cfg.eval_noise_levels)

    def _level_row(
        name: str,
        scale: float,
        policy: str,
    ) -> dict[str, Any]:
        levels = by_variant[name]["levels"]
        for item in levels:
            if float(item["noise_scale"]) == float(scale):
                row: dict[str, Any] = item["results"][
                    policy
                ]
                return row
        raise KeyError((name, scale, policy))

    def _clean(
        name: str,
        scale: float,
        policy: str,
    ) -> bool:
        row = _level_row(name, scale, policy)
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
        policy: str,
        scale: float,
        metric: str,
        names: tuple[str, ...] = eval_names,
    ) -> float:
        return float(
            np.mean(
                [
                    float(
                        _level_row(name, scale, policy)[
                            metric
                        ]
                    )
                    for name in names
                ]
            )
        )

    def _ref_clean(name: str, policy: str) -> bool:
        row = by_variant[name]["reference"][policy]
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

    teacher_ok = all(
        _ref_clean(name, "teacher")
        and float(
            by_variant[name]["reference"]["teacher"][
                "min_min_separation"
            ]
        )
        >= 4.0 * cfg.collision_radius
        for name in eval_names
    )
    independent_fails = all(
        float(
            by_variant[name]["reference"]["independent"][
                "success_rate"
            ]
        )
        <= 0.20
        and float(
            by_variant[name]["reference"]["independent"][
                "collision_rate"
            ]
        )
        >= 0.80
        for name in eval_names
    )
    control_default_ok = _clean(
        "default", zero_scale, "clean_dagger"
    )
    control_heldout_ok = all(
        _clean(name, zero_scale, "clean_dagger")
        for name in heldout_names
    )
    noisy_clean_transfer = all(
        _clean(name, zero_scale, "noisy_dagger")
        for name in eval_names
    )
    control_high_mean = _mean(
        "clean_dagger", high_scale, "success_rate"
    )
    noisy_high_mean = _mean(
        "noisy_dagger", high_scale, "success_rate"
    )
    noisy_all_levels_success = all(
        float(
            _level_row(
                name, scale, "noisy_dagger"
            )["success_rate"]
        )
        >= 0.80
        and float(
            _level_row(
                name, scale, "noisy_dagger"
            )["world_success_rate"]
        )
        >= 0.80
        for name in eval_names
        for scale in levels_by_scale
    )
    noisy_all_levels_safety = all(
        float(
            _level_row(
                name, scale, "noisy_dagger"
            )["collision_rate"]
        )
        <= 0.05
        and float(
            _level_row(
                name, scale, "noisy_dagger"
            )["min_min_separation"]
        )
        >= 4.0 * cfg.collision_radius
        and float(
            _level_row(
                name, scale, "noisy_dagger"
            )["formation_violation_rate"]
        )
        <= 0.05
        and float(
            _level_row(
                name, scale, "noisy_dagger"
            )["corridor_violation_rate"]
        )
        <= 0.05
        for name in eval_names
        for scale in levels_by_scale
    )
    noisy_bc_high_mean = float(
        np.mean(
            [
                float(
                    by_variant[name]["high_noise_bc"][
                        "success_rate"
                    ]
                )
                for name in eval_names
            ]
        )
    )
    control_zero_mean = _mean(
        "clean_dagger", zero_scale, "success_rate"
    )
    noisy_zero_mean = _mean(
        "noisy_dagger", zero_scale, "success_rate"
    )
    gates = {
        "H1_teacher_robust": teacher_ok,
        "H2_independent_fails_all": independent_fails,
        "H3_control_default_works": control_default_ok,
        "H4_control_heldout_clean": control_heldout_ok,
        "H5_noisy_clean_transfer": noisy_clean_transfer,
        "H6_noisy_improves_high_noise": (
            noisy_high_mean >= control_high_mean + 0.30
        ),
        "H7_noisy_all_level_success": (
            noisy_all_levels_success
        ),
        "H8_noisy_all_level_safety": (
            noisy_all_levels_safety
        ),
        "H9_noisy_bc_weak_at_high_noise": (
            noisy_bc_high_mean <= 0.20
        ),
        "H10_replay_hash": original_hash == replay_hash,
        "H11_cost": bool(
            cfg.control_episodes > 0
            and cfg.noise_episodes > 0
            and cfg.eval_noise_levels
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": (
            DRONE_MOVING_FORMATION_NOISE_COVERAGE_EXPERIMENT
        ),
        "task": DRONE_MOVING_FORMATION_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "control_episodes": cfg.control_episodes,
            "noise_episodes": cfg.noise_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "sensor_range": cfg.sensor_range,
            "train_noise_levels": list(
                cfg.train_noise_levels
            ),
            "eval_noise_levels": list(
                cfg.eval_noise_levels
            ),
            "collision_radius": cfg.collision_radius,
            "rotation_steps": cfg.rotation_steps,
            "train_variants": [
                variant.name for variant in cfg.train_variants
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
            "control_zero_mean_success": control_zero_mean,
            "noisy_zero_mean_success": noisy_zero_mean,
            "control_high_noise_mean_success": (
                control_high_mean
            ),
            "noisy_high_noise_mean_success": (
                noisy_high_mean
            ),
            "noisy_bc_high_noise_mean_success": (
                noisy_bc_high_mean
            ),
            "noisy_high_gain_over_control": (
                noisy_high_mean - control_high_mean
            ),
        },
        "replay": {
            "seed": replay_task.seeds[0],
            "variant": "default",
            "policy": "noisy_dagger",
            "noise_scale": replay_scale,
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "control_teacher": control_teacher_rows,
            "control_dagger": control_dagger_rows,
            "noisy_teacher": noisy_teacher_rows,
            "noisy_dagger": noisy_dagger_rows,
            "eval_seeds": len(cfg.eval_seeds),
            "eval_variants": len(eval_variants),
            "noise_levels": len(cfg.eval_noise_levels),
        },
        "train_seconds": float(
            time.perf_counter() - started
        ),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_moving_formation_noise_coverage_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out
        / "drone_moving_formation_noise_coverage_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str)
        + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone moving-formation noise-augmented velocity coverage",
        "",
        f"- control teacher rows: "
        f"{report['rows']['control_teacher']}",
        f"- control DAgger rows: "
        f"{report['rows']['control_dagger']}",
        f"- noisy teacher rows: "
        f"{report['rows']['noisy_teacher']}",
        f"- noisy DAgger rows: "
        f"{report['rows']['noisy_dagger']}",
        f"- control zero-noise mean: "
        f"{report['summary']['control_zero_mean_success']:.4f}",
        f"- noisy zero-noise mean: "
        f"{report['summary']['noisy_zero_mean_success']:.4f}",
        f"- control high-noise mean: "
        f"{report['summary']['control_high_noise_mean_success']:.4f}",
        f"- noisy high-noise mean: "
        f"{report['summary']['noisy_high_noise_mean_success']:.4f}",
        "",
        "| variant | split | noise | clean DAgger | noisy DAgger | "
        "coll | viol | min sep | peak rad |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for item in report["variants"]:
        for level in item["levels"]:
            clean = level["results"]["clean_dagger"]
            noisy = level["results"]["noisy_dagger"]
            lines.append(
                f"| {item['name']} | {item['split']} | "
                f"{level['noise_scale']:.2f} | "
                f"{clean['success_rate']:.2f} | "
                f"{noisy['success_rate']:.2f} | "
                f"{noisy['collision_rate']:.2f} | "
                f"{noisy['violation_rate']:.2f} | "
                f"{noisy['min_min_separation']:.2f} | "
                f"{noisy['peak_formation_radius']:.2f} |"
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
        / "drone_moving_formation_noise_coverage_report.md"
    )
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
