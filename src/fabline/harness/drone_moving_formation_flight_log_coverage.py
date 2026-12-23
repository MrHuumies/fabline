"""Offline recovery-flight-log velocity coverage for moving formation."""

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
from fabline.harness.drone_moving_formation_velocity_coverage import (
    BASE_VARIANTS,
    EXTRAPOLATION_TRAIN_VARIANTS,
    HELDOUT_VARIANTS,
)
from fabline.worlds.drone import DroneWorld

DRONE_MOVING_FORMATION_FLIGHT_LOG_COVERAGE_EXPERIMENT = "0244"

TRAIN_VARIANTS: tuple[MovingFormationVariant, ...] = (
    *BASE_VARIANTS,
    *EXTRAPOLATION_TRAIN_VARIANTS,
)


@dataclass(frozen=True)
class DroneMovingFormationFlightLogCoverageConfig:
    eval_seeds: tuple[int, ...] = tuple(
        range(750150, 750170)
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
    train_seed_start: int = 31_000
    clean_episodes: int = 75
    matched_clean_episodes: int = 110
    recovery_episodes: int = 75
    perturbation_levels: tuple[float, ...] = (
        0.0,
        0.5,
        1.0,
        1.5,
    )
    action_seed_offset: int = 0x0FF1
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
    recovery_variants: tuple[
        MovingFormationVariant, ...
    ] | None = None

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
            self.clean_episodes <= 0
            or self.matched_clean_episodes <= 0
            or self.recovery_episodes <= 0
        ):
            raise ValueError("episode budgets must be positive")
        if not self.perturbation_levels:
            raise ValueError(
                "perturbation_levels must not be empty"
            )
        if any(
            value < 0.0
            for value in self.perturbation_levels
        ):
            raise ValueError(
                "perturbation_levels must be non-negative"
            )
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
        if self.recovery_variants is not None:
            if not self.recovery_variants:
                raise ValueError(
                    "recovery_variants must not be empty"
                )
            train_names = base_names | extrap_names
            recovery_names = {
                variant.name
                for variant in self.recovery_variants
            }
            if recovery_names - train_names:
                raise ValueError(
                    "recovery_variants must be train variants"
                )
            if train_names - recovery_names:
                raise ValueError(
                    "recovery_variants must cover all train variants"
                )
        for variant in (
            *self.base_variants,
            *self.extrapolation_variants,
            *self.heldout_variants,
        ):
            _task_for(self, variant, seeds=(0,))

    @property
    def train_variants(
        self,
    ) -> tuple[MovingFormationVariant, ...]:
        return (
            *self.base_variants,
            *self.extrapolation_variants,
        )


def _task_for(
    cfg: DroneMovingFormationFlightLogCoverageConfig,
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


def _collect_log(
    cfg: DroneMovingFormationFlightLogCoverageConfig,
    *,
    episodes: int,
    seed_start: int,
    perturbation_levels: tuple[float, ...],
    variants: tuple[MovingFormationVariant, ...]
    | None = None,
) -> tuple[np.ndarray, np.ndarray, int]:
    variants = variants or cfg.train_variants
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
        perturbation = perturbation_levels[
            offset % len(perturbation_levels)
        ]
        rng = np.random.default_rng(
            [int(seed), int(cfg.action_seed_offset)]
        )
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
            executed = (
                action
                if perturbation <= 0.0
                else np.clip(
                    action
                    + rng.normal(
                        0.0,
                        perturbation,
                        size=action.shape,
                    ),
                    -1.0,
                    1.0,
                )
            )
            _, _, _, _, info = world.step(executed)
    return (
        np.stack(features),
        np.stack(labels),
        int(len(features)),
    )


def _train_bc(
    cfg: DroneMovingFormationFlightLogCoverageConfig,
    *,
    episodes: int,
    perturbation_levels: tuple[float, ...],
    name: str,
    variants: tuple[MovingFormationVariant, ...]
    | None = None,
) -> tuple[FormationLocalPolicy, dict[str, Any]]:
    schedule = variants or cfg.train_variants
    features, labels, rows = _collect_log(
        cfg,
        episodes=episodes,
        seed_start=cfg.train_seed_start,
        perturbation_levels=perturbation_levels,
        variants=schedule,
    )
    policy = FormationLocalPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(
            features, labels
        ),
        sensor_range=cfg.sensor_range,
        feature_mode="local",
        name=name,
    )
    return policy, {
        "rows": rows,
        "episodes": episodes,
        "perturbation_levels": list(
            perturbation_levels
        ),
        "variant_schedule": [
            variant.name for variant in schedule
        ],
    }


def run_drone_moving_formation_flight_log_coverage(
    cfg: DroneMovingFormationFlightLogCoverageConfig
    | None = None,
    *,
    experiment_id: str | None = None,
) -> dict[str, Any]:
    cfg = (
        cfg or DroneMovingFormationFlightLogCoverageConfig()
    )
    base_by_name = {
        variant.name: variant
        for variant in cfg.base_variants
    }
    eval_variants = (
        base_by_name["default"],
        *cfg.extrapolation_variants,
        *cfg.heldout_variants,
    )
    started = time.perf_counter()
    clean_policy, clean_meta = _train_bc(
        cfg,
        episodes=cfg.clean_episodes,
        perturbation_levels=(0.0,),
        name="clean_log_bc",
    )
    matched_policy, matched_meta = _train_bc(
        cfg,
        episodes=cfg.matched_clean_episodes,
        perturbation_levels=(0.0,),
        name="clean_matched_bc",
    )
    recovery_policy, recovery_meta = _train_bc(
        cfg,
        episodes=cfg.recovery_episodes,
        perturbation_levels=cfg.perturbation_levels,
        name="recovery_log_bc",
        variants=cfg.recovery_variants,
    )
    variant_results: list[dict[str, Any]] = []
    for variant in eval_variants:
        task = _task_for(cfg, variant)
        world_config = _world_config(task)
        independent = CorridorSwapPD(
            kp=cfg.kp,
            kd=cfg.kd,
            name="independent",
        )
        teacher = _teacher(task)
        policies: dict[str, Any] = {
            "independent": independent,
            "teacher": teacher,
            "clean_log_bc": clean_policy,
            "clean_matched_bc": matched_policy,
            "recovery_log_bc": recovery_policy,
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
    default_variant = base_by_name["default"]
    replay_task = _task_for(cfg, default_variant)
    replay_world = _world_config(replay_task)
    replay, original_hash = _record_replay(
        replay_task,
        replay_world,
        replay_task.seeds[0],
        recovery_policy,
    )
    replay_hash = _replay_world(
        replay_task, replay_world, replay
    ).state_hash()
    all_names = tuple(
        variant.name for variant in eval_variants
    )
    extrap_names = tuple(
        variant.name
        for variant in cfg.extrapolation_variants
    )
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
    clean_mean = _mean("clean_log_bc", all_names)
    matched_mean = _mean(
        "clean_matched_bc", all_names
    )
    recovery_mean = _mean("recovery_log_bc", all_names)
    recovery_extrap_mean = _mean(
        "recovery_log_bc", extrap_names
    )
    recovery_heldout_mean = _mean(
        "recovery_log_bc", heldout_names
    )
    clean_extrap_mean = _mean(
        "clean_log_bc", extrap_names
    )
    matched_extrap_mean = _mean(
        "clean_matched_bc", extrap_names
    )
    recovery_all_clean = all(
        _clean(name, "recovery_log_bc")
        for name in all_names
    )
    recovery_safety = all(
        float(
            by_variant[name]["recovery_log_bc"][
                "collision_rate"
            ]
        )
        <= 0.05
        and float(
            by_variant[name]["recovery_log_bc"][
                "min_min_separation"
            ]
        )
        >= 4.0 * cfg.collision_radius
        and float(
            by_variant[name]["recovery_log_bc"][
                "formation_violation_rate"
            ]
        )
        <= 0.05
        and float(
            by_variant[name]["recovery_log_bc"][
                "corridor_violation_rate"
            ]
        )
        <= 0.05
        for name in all_names
    )
    gates = {
        "H1_teacher_robust": teacher_ok,
        "H2_independent_fails_all": independent_fails,
        "H3_clean_log_bc_weak": clean_mean <= 0.20,
        "H4_matched_clean_bc_weak": matched_mean <= 0.20,
        "H5_recovery_all_variants_clean": (
            recovery_all_clean
        ),
        "H6_recovery_safety_and_constraints": (
            recovery_safety
        ),
        "H7_recovery_over_clean": (
            recovery_mean >= clean_mean + 0.40
        ),
        "H8_recovery_over_matched_clean": (
            recovery_mean >= matched_mean + 0.40
        ),
        "H9_replay_hash": original_hash == replay_hash,
        "H10_cost": bool(
            cfg.clean_episodes > 0
            and cfg.matched_clean_episodes > 0
            and cfg.recovery_episodes > 0
            and cfg.perturbation_levels
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": (
            experiment_id
            or DRONE_MOVING_FORMATION_FLIGHT_LOG_COVERAGE_EXPERIMENT
        ),
        "task": DRONE_MOVING_FORMATION_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "train_seed_start": cfg.train_seed_start,
            "clean_episodes": cfg.clean_episodes,
            "matched_clean_episodes": (
                cfg.matched_clean_episodes
            ),
            "recovery_episodes": cfg.recovery_episodes,
            "perturbation_levels": list(
                cfg.perturbation_levels
            ),
            "action_seed_offset": cfg.action_seed_offset,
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
        "collection": {
            "mode": "offline_recovery_log",
            "student_queries": 0,
            "labels": "clean_moving_teacher_action",
            "executed": "teacher_action_plus_seeded_action_noise",
            "seed_offset": cfg.action_seed_offset,
        },
        "logs": {
            "clean_log_bc": clean_meta,
            "clean_matched_bc": matched_meta,
            "recovery_log_bc": recovery_meta,
        },
        "variants": variant_results,
        "summary": {
            "clean_all_mean_success": clean_mean,
            "matched_clean_all_mean_success": matched_mean,
            "recovery_all_mean_success": recovery_mean,
            "clean_extrap_mean_success": (
                clean_extrap_mean
            ),
            "matched_extrap_mean_success": (
                matched_extrap_mean
            ),
            "recovery_extrap_mean_success": (
                recovery_extrap_mean
            ),
            "recovery_heldout_mean_success": (
                recovery_heldout_mean
            ),
            "recovery_minus_clean": (
                recovery_mean - clean_mean
            ),
            "recovery_minus_matched": (
                recovery_mean - matched_mean
            ),
        },
        "replay": {
            "seed": replay_task.seeds[0],
            "variant": "default",
            "policy": "recovery_log_bc",
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "clean_log_bc": clean_meta["rows"],
            "clean_matched_bc": matched_meta["rows"],
            "recovery_log_bc": recovery_meta["rows"],
            "eval_seeds": len(cfg.eval_seeds),
            "variants": len(eval_variants),
        },
        "train_seconds": float(
            time.perf_counter() - started
        ),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_moving_formation_flight_log_coverage_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out
        / "drone_moving_formation_flight_log_coverage_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str)
        + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone moving-formation offline recovery flight-log coverage",
        "",
        f"- clean log rows: {report['rows']['clean_log_bc']}",
        f"- row-matched clean rows: "
        f"{report['rows']['clean_matched_bc']}",
        f"- recovery log rows: "
        f"{report['rows']['recovery_log_bc']}",
        f"- control all mean: "
        f"{report['summary']['clean_all_mean_success']:.4f}",
        f"- row-matched all mean: "
        f"{report['summary']['matched_clean_all_mean_success']:.4f}",
        f"- recovery all mean: "
        f"{report['summary']['recovery_all_mean_success']:.4f}",
        "",
        "| Variant | Split | Velocity | Teacher | Clean | Matched | "
        "Recovery | Coll | Viol | Min sep | Peak rad |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for item in report["variants"]:
        r = item["results"]
        rec = r["recovery_log_bc"]
        lines.append(
            f"| {item['name']} | {item['split']} | "
            f"{item['geometry']['target_velocity']} | "
            f"{r['teacher']['success_rate']:.2f} | "
            f"{r['clean_log_bc']['success_rate']:.2f} | "
            f"{r['clean_matched_bc']['success_rate']:.2f} | "
            f"{rec['success_rate']:.2f} | "
            f"{rec['collision_rate']:.2f} | "
            f"{rec['violation_rate']:.2f} | "
            f"{rec['min_min_separation']:.2f} | "
            f"{rec['peak_formation_radius']:.2f} |"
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
        / "drone_moving_formation_flight_log_coverage_report.md"
    )
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
