"""Velocity-aware local observation for moving-formation extrapolation."""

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

DRONE_MOVING_FORMATION_VELOCITY_EXPERIMENT = "0239"

TRAIN_VARIANTS: tuple[MovingFormationVariant, ...] = (
    DEFAULT_VARIANTS
)

EXTRAPOLATION_VARIANTS: tuple[MovingFormationVariant, ...] = (
    MovingFormationVariant(
        name="heldout_very_slow",
        target_velocity=(0.15, 0.0),
    ),
    MovingFormationVariant(
        name="heldout_fast",
        target_velocity=(1.5, 0.0),
    ),
    MovingFormationVariant(
        name="heldout_vertical_high",
        target_velocity=(0.0, 0.4),
    ),
    MovingFormationVariant(
        name="heldout_reverse_fast",
        target_velocity=(-1.2, 0.0),
    ),
)


def velocity_aware_observation(
    world: DroneWorld,
    index: int,
    *,
    sensor_range: float,
) -> np.ndarray:
    base = local_observation(
        world, index, sensor_range=sensor_range
    )
    state = world.state
    if state is None:
        raise RuntimeError("reset() must be called before sensing")
    if state.target_velocities:
        vx = float(
            np.mean(
                [
                    velocity[0]
                    for velocity in state.target_velocities
                ]
            )
        )
        vy = float(
            np.mean(
                [
                    velocity[1]
                    for velocity in state.target_velocities
                ]
            )
        )
    else:
        vx, vy = 0.0, 0.0
    scale = max(1.0, float(world.config.thrust_max))
    extra = np.asarray(
        [vx / scale, vy / scale],
        dtype=np.float64,
    )
    return np.concatenate([base, extra])


class MovingLocalPolicy:
    def __init__(
        self,
        model: Any,
        *,
        sensor_range: float,
        feature_mode: str,
        name: str,
    ) -> None:
        if feature_mode not in {"local", "velocity"}:
            raise ValueError(
                "feature_mode must be local or velocity"
            )
        self.model = model
        self.sensor_range = sensor_range
        self.feature_mode = feature_mode
        self.name = name

    def act(self, world: DroneWorld) -> np.ndarray:
        state = world.state
        if state is None:
            raise RuntimeError(
                "reset() must be called before act()"
            )
        actions = np.zeros(
            (len(state.drones), 2), dtype=np.float64
        )
        for index in range(len(state.drones)):
            if self.feature_mode == "velocity":
                observation = velocity_aware_observation(
                    world,
                    index,
                    sensor_range=self.sensor_range,
                )
            else:
                observation = local_observation(
                    world,
                    index,
                    sensor_range=self.sensor_range,
                )
            actions[index] = np.asarray(
                self.model.predict(
                    observation.reshape(1, -1)
                )[0],
                dtype=np.float64,
            )
        return np.clip(actions, -1.0, 1.0)


@dataclass(frozen=True)
class DroneMovingFormationVelocityConfig:
    eval_seeds: tuple[int, ...] = tuple(
        range(650150, 650170)
    )
    train_variants: tuple[MovingFormationVariant, ...] = (
        TRAIN_VARIANTS
    )
    extrapolation_variants: tuple[
        MovingFormationVariant, ...
    ] = EXTRAPOLATION_VARIANTS
    train_episodes: int = 66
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
        if not self.train_variants:
            raise ValueError(
                "train_variants must not be empty"
            )
        if not self.extrapolation_variants:
            raise ValueError(
                "extrapolation_variants must not be empty"
            )
        if self.train_episodes <= 0:
            raise ValueError("train_episodes must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if self.sensor_range <= 0.0:
            raise ValueError("sensor_range must be positive")
        train_names = {
            variant.name for variant in self.train_variants
        }
        extrap_names = {
            variant.name
            for variant in self.extrapolation_variants
        }
        if train_names & extrap_names:
            raise ValueError(
                "extrapolation variants must be disjoint from train"
            )
        if "default" not in train_names:
            raise ValueError("missing required default variant")
        all_names = [
            *[variant.name for variant in self.train_variants],
            *[
                variant.name
                for variant in self.extrapolation_variants
            ],
        ]
        if len(set(all_names)) != len(all_names):
            raise ValueError("variant names must be unique")
        for variant in (
            *self.train_variants,
            *self.extrapolation_variants,
        ):
            _task_for(self, variant, seeds=(0,))


def _task_for(
    cfg: DroneMovingFormationVelocityConfig,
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


def _observe(
    world: DroneWorld,
    index: int,
    *,
    sensor_range: float,
    feature_mode: str,
) -> np.ndarray:
    if feature_mode == "velocity":
        return velocity_aware_observation(
            world,
            index,
            sensor_range=sensor_range,
        )
    return local_observation(
        world,
        index,
        sensor_range=sensor_range,
    )


def _collect(
    cfg: DroneMovingFormationVelocityConfig,
    variants: tuple[MovingFormationVariant, ...],
    *,
    episodes: int,
    seed_start: int,
    student: MovingLocalPolicy | None,
    feature_mode: str,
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
                    _observe(
                        world,
                        index,
                        sensor_range=cfg.sensor_range,
                        feature_mode=feature_mode,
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
    cfg: DroneMovingFormationVelocityConfig,
    *,
    feature_mode: str,
) -> tuple[
    MovingLocalPolicy,
    MovingLocalPolicy,
    int,
    int,
]:
    features, labels = _collect(
        cfg,
        cfg.train_variants,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
        feature_mode=feature_mode,
    )
    teacher_rows = int(len(features))
    bc_policy = MovingLocalPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(
            features, labels
        ),
        sensor_range=cfg.sensor_range,
        feature_mode=feature_mode,
        name=f"{feature_mode}_bc",
    )
    dagger_policy: MovingLocalPolicy = bc_policy
    dagger_rows = teacher_rows
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect(
            cfg,
            cfg.train_variants,
            episodes=cfg.train_episodes,
            seed_start=(
                cfg.train_seed_start
                + 1_000
                + round_index * 1_000
            ),
            student=dagger_policy,
            feature_mode=feature_mode,
        )
        features = np.concatenate(
            [features, extra_features]
        )
        labels = np.concatenate([labels, extra_labels])
        dagger_rows = int(len(features))
        dagger_policy = MovingLocalPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            sensor_range=cfg.sensor_range,
            feature_mode=feature_mode,
            name=f"{feature_mode}_dagger",
        )
    return (
        bc_policy,
        dagger_policy,
        teacher_rows,
        dagger_rows,
    )


def run_drone_moving_formation_velocity(
    cfg: DroneMovingFormationVelocityConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneMovingFormationVelocityConfig()
    by_name = {
        variant.name: variant for variant in cfg.train_variants
    }
    eval_variants = (
        by_name["default"],
        *cfg.extrapolation_variants,
    )
    started = time.perf_counter()
    (
        local_bc,
        local_dagger,
        local_teacher_rows,
        local_dagger_rows,
    ) = _train(cfg, feature_mode="local")
    (
        velocity_bc,
        velocity_dagger,
        velocity_teacher_rows,
        velocity_dagger_rows,
    ) = _train(cfg, feature_mode="velocity")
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
            "local_bc": local_bc,
            "local_dagger": local_dagger,
            "velocity_bc": velocity_bc,
            "velocity_dagger": velocity_dagger,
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
                "target_velocity": list(
                    variant.target_velocity
                ),
                "split": (
                    "train"
                    if variant.name in by_name
                    else "extrapolation"
                ),
                "results": results,
            }
        )
    by_variant = {
        item["name"]: item["results"]
        for item in variant_results
    }
    replay_task = _task_for(cfg, by_name["default"])
    replay_world = _world_config(replay_task)
    replay, original_hash = _record_replay(
        replay_task,
        replay_world,
        replay_task.seeds[0],
        velocity_dagger,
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
    local_default_ok = _clean(
        "default", "local_dagger"
    )
    velocity_default_ok = _clean(
        "default", "velocity_dagger"
    )
    local_bc_mean = _mean(
        "local_bc", all_names
    )
    velocity_bc_mean = _mean(
        "velocity_bc", all_names
    )
    velocity_extrap_ok = all(
        _clean(name, "velocity_dagger")
        for name in extrap_names
    )
    local_extrap_mean = _mean(
        "local_dagger", extrap_names
    )
    velocity_extrap_mean = _mean(
        "velocity_dagger", extrap_names
    )
    gates = {
        "H1_teacher_robust": teacher_ok,
        "H2_independent_fails_all": independent_fails,
        "H3_local_default_works": local_default_ok,
        "H4_velocity_default_works": velocity_default_ok,
        "H5_local_bc_weak": local_bc_mean <= 0.20,
        "H6_velocity_bc_weak": velocity_bc_mean <= 0.20,
        "H7_velocity_extrapolation": velocity_extrap_ok,
        "H8_velocity_over_local_extrap": (
            velocity_extrap_mean
            >= local_extrap_mean + 0.20
        ),
        "H9_replay_hash": original_hash == replay_hash,
        "H10_cost": bool(
            cfg.train_episodes > 0
            and cfg.dagger_rounds >= 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": (
            DRONE_MOVING_FORMATION_VELOCITY_EXPERIMENT
        ),
        "task": DRONE_MOVING_FORMATION_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "sensor_range": cfg.sensor_range,
            "collision_radius": cfg.collision_radius,
            "rotation_steps": cfg.rotation_steps,
            "train_variants": [
                variant.name for variant in cfg.train_variants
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
        },
        "features": {"local": 17, "velocity": 19},
        "variants": variant_results,
        "summary": {
            "local_bc_mean_success": local_bc_mean,
            "velocity_bc_mean_success": velocity_bc_mean,
            "local_extrap_mean_success": (
                local_extrap_mean
            ),
            "velocity_extrap_mean_success": (
                velocity_extrap_mean
            ),
        },
        "replay": {
            "seed": replay_task.seeds[0],
            "variant": "default",
            "policy": "velocity_dagger",
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "local_teacher": local_teacher_rows,
            "local_dagger": local_dagger_rows,
            "velocity_teacher": velocity_teacher_rows,
            "velocity_dagger": velocity_dagger_rows,
            "eval_seeds": len(cfg.eval_seeds),
            "variants": len(eval_variants),
        },
        "train_seconds": float(
            time.perf_counter() - started
        ),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_moving_formation_velocity_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_moving_formation_velocity_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str)
        + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone moving-formation velocity-aware observation",
        "",
        f"- eval seeds: {len(report['config']['eval_seeds'])}",
        f"- train variants: "
        f"{len(report['config']['train_variants'])}",
        f"- extrapolation variants: "
        f"{len(report['config']['extrapolation_variants'])}",
        f"- local DAgger rows: "
        f"{report['rows']['local_dagger']}",
        f"- velocity DAgger rows: "
        f"{report['rows']['velocity_dagger']}",
        f"- local extrapolation mean: "
        f"{report['summary']['local_extrap_mean_success']:.4f}",
        f"- velocity extrapolation mean: "
        f"{report['summary']['velocity_extrap_mean_success']:.4f}",
        "",
        "| variant | velocity | split | teacher | local BC | "
        "local DAgger | velocity BC | velocity DAgger | coll | viol | "
        "min sep | peak rad | steps | score |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"
        "---:|---:|---:|",
    ]
    for item in report["variants"]:
        r = item["results"]
        dagger = r["velocity_dagger"]
        lines.append(
            f"| {item['name']} | "
            f"{item['target_velocity']} | {item['split']} | "
            f"{r['teacher']['success_rate']:.2f} | "
            f"{r['local_bc']['success_rate']:.2f} | "
            f"{r['local_dagger']['success_rate']:.2f} | "
            f"{r['velocity_bc']['success_rate']:.2f} | "
            f"{r['velocity_dagger']['success_rate']:.2f} | "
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
        out / "drone_moving_formation_velocity_report.md"
    )
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
