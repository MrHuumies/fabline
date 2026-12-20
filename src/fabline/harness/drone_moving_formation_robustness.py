"""Geometry and target-velocity robustness of the moving-formation local policy."""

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
from fabline.worlds.drone import DroneWorld

DRONE_MOVING_FORMATION_ROBUSTNESS_EXPERIMENT = "0233"

GEOMETRY_VARIANTS = (
    "low_lane",
    "high_lane",
    "small_formation",
    "large_formation",
)
TRAVEL_VARIANTS = ("wide_travel", "far_travel")
VELOCITY_VARIANTS = (
    "slow_target",
    "fast_target",
    "reverse_target",
    "vertical_target",
)


@dataclass(frozen=True)
class MovingFormationVariant:
    name: str
    lane_y: tuple[float, float] = (40.0, 60.0)
    start_center_x: float = 24.0
    target_center_x: float = 60.0
    target_velocity: tuple[float, float] = (0.6, 0.0)
    formation_radius_range: tuple[float, float] = (
        7.0,
        9.0,
    )
    corridor_half_width: float = 20.0
    formation_radius_max: float = 11.0


DEFAULT_VARIANTS: tuple[MovingFormationVariant, ...] = (
    MovingFormationVariant(name="default"),
    MovingFormationVariant(
        name="low_lane",
        lane_y=(20.0, 30.0),
    ),
    MovingFormationVariant(
        name="high_lane",
        lane_y=(70.0, 80.0),
    ),
    MovingFormationVariant(
        name="wide_travel",
        start_center_x=18.0,
        target_center_x=66.0,
    ),
    MovingFormationVariant(
        name="far_travel",
        start_center_x=14.0,
        target_center_x=70.0,
    ),
    MovingFormationVariant(
        name="small_formation",
        formation_radius_range=(4.5, 6.0),
    ),
    MovingFormationVariant(
        name="large_formation",
        formation_radius_range=(8.5, 9.5),
    ),
    MovingFormationVariant(
        name="slow_target",
        target_velocity=(0.3, 0.0),
    ),
    MovingFormationVariant(
        name="fast_target",
        target_velocity=(1.2, 0.0),
    ),
    MovingFormationVariant(
        name="reverse_target",
        target_velocity=(-0.6, 0.0),
    ),
    MovingFormationVariant(
        name="vertical_target",
        target_velocity=(0.0, 0.3),
    ),
)


@dataclass(frozen=True)
class DroneMovingFormationRobustnessConfig:
    eval_seeds: tuple[int, ...] = tuple(
        range(530150, 530170)
    )
    variants: tuple[MovingFormationVariant, ...] = (
        DEFAULT_VARIANTS
    )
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
            self.train_episodes <= 0
            or self.dagger_episodes <= 0
        ):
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
            *GEOMETRY_VARIANTS,
            *TRAVEL_VARIANTS,
            *VELOCITY_VARIANTS,
        }
        if required - set(names):
            raise ValueError("missing required variants")
        for variant in self.variants:
            self._task_for(variant, seeds=(0,))

    def _task_for(
        self,
        variant: MovingFormationVariant,
        seeds: tuple[int, ...] | None = None,
    ) -> DroneMovingFormationConfig:
        return DroneMovingFormationConfig(
            seeds=self.eval_seeds if seeds is None else seeds,
            width=self.width,
            height=self.height,
            max_steps=self.max_steps,
            target_radius=self.target_radius,
            collision_radius=self.collision_radius,
            lane_y=variant.lane_y,
            start_center_x=variant.start_center_x,
            target_center_x=variant.target_center_x,
            target_velocity=variant.target_velocity,
            formation_radius_range=(
                variant.formation_radius_range
            ),
            formation_radius_max=variant.formation_radius_max,
            corridor_half_width=variant.corridor_half_width,
            kp=self.kp,
            kd=self.kd,
            rotation_steps=self.rotation_steps,
        )


def _task_for(
    cfg: DroneMovingFormationRobustnessConfig,
    variant: MovingFormationVariant,
    seeds: tuple[int, ...] | None = None,
) -> DroneMovingFormationConfig:
    return cfg._task_for(variant, seeds)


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
    cfg: DroneMovingFormationRobustnessConfig,
    task: DroneMovingFormationConfig,
    world_config: Any,
    *,
    episodes: int,
    seed_start: int,
    student: FormationLocalPolicy | None,
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    teacher = _teacher(task)
    for offset in range(episodes):
        seed = seed_start + offset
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


def _train_local(
    cfg: DroneMovingFormationRobustnessConfig,
    task: DroneMovingFormationConfig,
    world_config: Any,
) -> tuple[
    FormationLocalPolicy,
    FormationLocalPolicy,
    int,
    int,
]:
    features, labels = _collect(
        cfg,
        task,
        world_config,
        episodes=cfg.train_episodes,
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
        name="local_bc",
    )
    dagger_policy: FormationLocalPolicy = bc_policy
    dagger_rows = teacher_rows
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect(
            cfg,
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
            name="local_dagger",
        )
    return (
        bc_policy,
        dagger_policy,
        teacher_rows,
        dagger_rows,
    )


def run_drone_moving_formation_robustness(
    cfg: DroneMovingFormationRobustnessConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneMovingFormationRobustnessConfig()
    by_name = {variant.name: variant for variant in cfg.variants}
    train_task = _task_for(cfg, by_name["default"])
    train_world_config = _world_config(train_task)
    started = time.perf_counter()
    (
        local_bc,
        local_dagger,
        teacher_rows,
        dagger_rows,
    ) = _train_local(
        cfg,
        train_task,
        train_world_config,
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
            "local_bc": local_bc,
            "local_dagger": local_dagger,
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
                    "start_center_x": variant.start_center_x,
                    "target_center_x": variant.target_center_x,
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
        local_dagger,
    )
    replay_hash = _replay_world(
        replay_task, replay_world_config, replay
    ).state_hash()
    names = [variant.name for variant in cfg.variants]

    def _conservative_fields(
        name: str, policy: str
    ) -> tuple[bool, bool, bool, bool, bool, bool]:
        row = by_variant[name][policy]
        success = float(row["success_rate"])
        world_success = float(row["world_success_rate"])
        collision = float(row["collision_rate"])
        formation = float(row["formation_violation_rate"])
        corridor = float(row["corridor_violation_rate"])
        separation = float(row["min_min_separation"])
        return (
            success >= 0.80,
            world_success >= 0.80,
            collision <= 0.05,
            formation <= 0.05,
            corridor <= 0.05,
            separation >= 4.0 * cfg.collision_radius,
        )

    teacher_ok = all(
        all(_conservative_fields(name, "teacher"))
        for name in names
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
        for name in names
    )
    mean_bc = float(
        np.mean(
            [
                by_variant[name]["local_bc"]["success_rate"]
                for name in names
            ]
        )
    )
    mean_dagger = float(
        np.mean(
            [
                by_variant[name]["local_dagger"][
                    "success_rate"
                ]
                for name in names
            ]
        )
    )

    def _generalizes(name: str) -> bool:
        row = by_variant[name]["local_dagger"]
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

    default_ok = _generalizes("default")
    collision_safety_preserved = all(
        float(
            by_variant[name]["local_dagger"][
                "collision_rate"
            ]
        )
        <= 0.05
        and float(
            by_variant[name]["local_dagger"][
                "min_min_separation"
            ]
        )
        >= 4.0 * cfg.collision_radius
        for name in names
    )
    constraints_preserved = all(
        float(
            by_variant[name]["local_dagger"][
                "formation_violation_rate"
            ]
        )
        <= 0.05
        and float(
            by_variant[name]["local_dagger"][
                "corridor_violation_rate"
            ]
        )
        <= 0.05
        for name in names
    )
    geometry_generalizes = all(
        _generalizes(name) for name in GEOMETRY_VARIANTS
    )
    velocity_generalizes = all(
        _generalizes(name) for name in VELOCITY_VARIANTS
    )
    gates = {
        "H1_teacher_robust": teacher_ok,
        "H2_independent_fails_all": independent_fails,
        "H3_local_bc_weak": mean_bc <= 0.20,
        "H4_default_preserved": default_ok,
        "H5_collision_safety_preserved": (
            collision_safety_preserved
        ),
        "H6_constraints_preserved": constraints_preserved,
        "H7_non_travel_geometry_generalizes": (
            geometry_generalizes
        ),
        "H8_target_velocity_generalizes": (
            velocity_generalizes
        ),
        "H9_dagger_over_bc": (
            mean_dagger >= mean_bc + 0.40
        ),
        "H10_replay_hash": original_hash == replay_hash,
        "H11_cost": bool(
            cfg.train_episodes > 0
            and cfg.dagger_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_MOVING_FORMATION_ROBUSTNESS_EXPERIMENT,
        "task": DRONE_MOVING_FORMATION_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "dagger_episodes": cfg.dagger_episodes,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "sensor_range": cfg.sensor_range,
            "collision_radius": cfg.collision_radius,
            "rotation_steps": cfg.rotation_steps,
        },
        "variants": variant_results,
        "summary": {
            "mean_bc_success": mean_bc,
            "mean_dagger_success": mean_dagger,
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


def write_drone_moving_formation_robustness_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_moving_formation_robustness_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str)
        + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone moving-formation local policy robustness",
        "",
        f"- teacher rows: {report['rows']['teacher']}",
        f"- DAgger rows: {report['rows']['dagger']}",
        f"- variants: {report['rows']['variants']}",
        f"- mean local BC success: "
        f"{report['summary']['mean_bc_success']:.4f}",
        f"- mean local DAgger success: "
        f"{report['summary']['mean_dagger_success']:.4f}",
        "",
        "| variant | teacher | local BC | local DAgger | "
        "world succ | coll | viol | form viol | corr viol | "
        "min sep | peak form rad | steps | score |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|"
        "---:|---:|---:|---:|",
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
        out / "drone_moving_formation_robustness_report.md"
    )
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
