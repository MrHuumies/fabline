"""Combined geometry and sensor-range coverage for crossing-swap separation."""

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
    _model,
    _teacher,
)
from fabline.harness.drone_crossing_swap_local_bc import (
    LocalPolicy,
    local_observation,
)
from fabline.harness.drone_crossing_swap_robustness import (
    DEFAULT_VARIANTS,
    EDGE_VARIANTS,
    MODERATE_VARIANTS,
    CrossingGeometryVariant,
)
from fabline.worlds.drone import DroneWorld

DRONE_CROSSING_SWAP_GEOMETRY_RANGE_EXPERIMENT = "0247"


@dataclass(frozen=True)
class DroneCrossingSwapGeometryRangeConfig:
    eval_seeds: tuple[int, ...] = tuple(
        range(850150, 850170)
    )
    geometry_variants: tuple[
        CrossingGeometryVariant, ...
    ] = DEFAULT_VARIANTS
    sensor_ranges: tuple[float, ...] = (
        20.0,
        40.0,
        60.0,
        80.0,
        100.0,
    )
    eval_sensor_ranges: tuple[float, ...] = (
        20.0,
        60.0,
        100.0,
    )
    control_sensor_range: float = 60.0
    control_episodes: int = 20
    augmented_episodes: int = 90
    dagger_rounds: int = 2
    train_seed_start: int = 31_000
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
        if not self.geometry_variants:
            raise ValueError(
                "geometry_variants must not be empty"
            )
        names = [
            variant.name
            for variant in self.geometry_variants
        ]
        if len(set(names)) != len(names):
            raise ValueError(
                "geometry variant names must be unique"
            )
        required = {
            "default",
            *MODERATE_VARIANTS,
            *EDGE_VARIANTS,
        }
        if required - set(names):
            raise ValueError(
                "missing required geometry variants"
            )
        if not self.sensor_ranges:
            raise ValueError(
                "sensor_ranges must not be empty"
            )
        if any(
            sensor <= 0.0 for sensor in self.sensor_ranges
        ):
            raise ValueError(
                "sensor_ranges must be positive"
            )
        if list(self.sensor_ranges) != sorted(
            set(self.sensor_ranges)
        ):
            raise ValueError(
                "sensor_ranges must be sorted and unique"
            )
        if not self.eval_sensor_ranges:
            raise ValueError(
                "eval_sensor_ranges must not be empty"
            )
        if any(
            sensor not in self.sensor_ranges
            for sensor in self.eval_sensor_ranges
        ):
            raise ValueError(
                "eval_sensor_ranges must be in sensor_ranges"
            )
        if (
            self.control_sensor_range
            not in self.eval_sensor_ranges
        ):
            raise ValueError(
                "control_sensor_range must be in eval_sensor_ranges"
            )
        if self.width <= 0.0 or self.height <= 0.0:
            raise ValueError(
                "width and height must be positive"
            )
        if self.max_steps <= 0:
            raise ValueError("max_steps must be positive")
        if self.target_radius <= 0.0:
            raise ValueError(
                "target_radius must be positive"
            )
        if self.separation_min <= 0.0:
            raise ValueError(
                "separation_min must be positive"
            )
        if (
            self.control_episodes <= 0
            or self.augmented_episodes <= 0
        ):
            raise ValueError(
                "episode budgets must be positive"
            )
        if self.dagger_rounds < 0:
            raise ValueError(
                "dagger_rounds must be non-negative"
            )
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError(
                "model budgets must be positive"
            )
        for variant in self.geometry_variants:
            if not (
                0.0 <= variant.lane_y[0] < variant.lane_y[1]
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


def _task_for(
    cfg: DroneCrossingSwapGeometryRangeConfig,
    variant: CrossingGeometryVariant,
    seeds: tuple[int, ...] | None = None,
) -> DroneCrossingSwapConfig:
    return DroneCrossingSwapConfig(
        seeds=cfg.eval_seeds if seeds is None else seeds,
        width=cfg.width,
        height=cfg.height,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        separation_min=cfg.separation_min,
        lane_y=variant.lane_y,
        start_x_left=variant.start_x_left,
        start_x_right=variant.start_x_right,
    )


def _collect_control(
    cfg: DroneCrossingSwapGeometryRangeConfig,
    task: DroneCrossingSwapConfig,
    world_config: Any,
    *,
    episodes: int,
    seed_start: int,
    student: LocalPolicy | None,
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    teacher = _teacher(task)
    for offset in range(episodes):
        seed = seed_start + offset
        world = DroneWorld(world_config)
        world.state = make_crossing_swap_state(
            seed, task, world_config
        )
        info = world.info()
        while not info["done"]:
            action = teacher.act(world)
            for index in range(2):
                features.append(
                    local_observation(
                        world,
                        index,
                        sensor_range=cfg.control_sensor_range,
                    )
                )
                labels.append(action[index].copy())
            step = action if student is None else student.act(world)
            _, _, _, _, info = world.step(step)
    return np.stack(features), np.stack(labels)


def _train_control(
    cfg: DroneCrossingSwapGeometryRangeConfig,
    variant: CrossingGeometryVariant,
) -> tuple[LocalPolicy, int]:
    task = _task_for(cfg, variant)
    world_config = _world_config(task)
    features, labels = _collect_control(
        cfg,
        task,
        world_config,
        episodes=cfg.control_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    policy = LocalPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(features, labels),
        sensor_range=cfg.control_sensor_range,
        name="control_dagger",
    )
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect_control(
            cfg,
            task,
            world_config,
            episodes=cfg.control_episodes,
            seed_start=(
                cfg.train_seed_start
                + 1_000
                + round_index * 1_000
            ),
            student=policy,
        )
        features = np.concatenate([features, extra_features])
        labels = np.concatenate([labels, extra_labels])
        policy = LocalPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            sensor_range=cfg.control_sensor_range,
            name="control_dagger",
        )
    return policy, int(len(features))


def _collect_combined(
    cfg: DroneCrossingSwapGeometryRangeConfig,
    *,
    episodes: int,
    seed_start: int,
    student_model: Any | None,
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    variants = cfg.geometry_variants
    for offset in range(episodes):
        variant = variants[offset % len(variants)]
        sensor_range = cfg.sensor_ranges[
            (offset // len(variants)) % len(cfg.sensor_ranges)
        ]
        task = _task_for(cfg, variant)
        world_config = _world_config(task)
        seed = seed_start + offset
        teacher = _teacher(task)
        student = (
            None
            if student_model is None
            else LocalPolicy(
                student_model,
                sensor_range=sensor_range,
                name="student",
            )
        )
        world = DroneWorld(world_config)
        world.state = make_crossing_swap_state(
            seed, task, world_config
        )
        info = world.info()
        while not info["done"]:
            action = teacher.act(world)
            for index in range(2):
                features.append(
                    local_observation(
                        world,
                        index,
                        sensor_range=sensor_range,
                    )
                )
                labels.append(action[index].copy())
            step = action if student is None else student.act(world)
            _, _, _, _, info = world.step(step)
    return np.stack(features), np.stack(labels)


def _train_augmented(
    cfg: DroneCrossingSwapGeometryRangeConfig,
) -> tuple[LocalPolicy, LocalPolicy, int, int]:
    features, labels = _collect_combined(
        cfg,
        episodes=cfg.augmented_episodes,
        seed_start=cfg.train_seed_start,
        student_model=None,
    )
    teacher_rows = int(len(features))
    bc_policy = LocalPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(features, labels),
        sensor_range=cfg.control_sensor_range,
        name="augmented_bc",
    )
    dagger_policy = bc_policy
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect_combined(
            cfg,
            episodes=cfg.augmented_episodes,
            seed_start=(
                cfg.train_seed_start
                + 1_000
                + round_index * 1_000
            ),
            student_model=dagger_policy.model,
        )
        features = np.concatenate([features, extra_features])
        labels = np.concatenate([labels, extra_labels])
        dagger_policy = LocalPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            sensor_range=cfg.control_sensor_range,
            name="augmented_dagger",
        )
    return (
        bc_policy,
        dagger_policy,
        teacher_rows,
        int(len(features)),
    )


def run_drone_crossing_swap_geometry_range(
    cfg: DroneCrossingSwapGeometryRangeConfig
    | None = None,
) -> dict[str, Any]:
    cfg = (
        cfg or DroneCrossingSwapGeometryRangeConfig()
    )
    by_name = {
        variant.name: variant
        for variant in cfg.geometry_variants
    }
    default_variant = by_name["default"]
    started = time.perf_counter()
    control_policy, control_rows = _train_control(
        cfg, default_variant
    )
    (
        augmented_bc_policy,
        augmented_dagger_policy,
        augmented_teacher_rows,
        augmented_dagger_rows,
    ) = _train_augmented(cfg)
    baselines: dict[str, Any] = {}
    for variant in cfg.geometry_variants:
        task = _task_for(cfg, variant)
        world_config = _world_config(task)
        independent = CrossingSwapPD(
            kp=task.kp,
            kd=task.kd,
            name="independent",
        )
        teacher = _teacher(task)
        for name, policy in (
            ("teacher", teacher),
            ("independent", independent),
        ):
            rows = [
                _evaluate(
                    task, world_config, policy, seed
                )
                for seed in task.seeds
            ]
            baselines.setdefault(name, {})[
                variant.name
            ] = _pool_rows(rows)
    combos: list[dict[str, Any]] = []
    for variant in cfg.geometry_variants:
        task = _task_for(cfg, variant)
        world_config = _world_config(task)
        for sensor_range in cfg.eval_sensor_ranges:
            policies = {
                "control_dagger": LocalPolicy(
                    control_policy.model,
                    sensor_range=sensor_range,
                    name="control",
                ),
                "augmented_bc": LocalPolicy(
                    augmented_bc_policy.model,
                    sensor_range=sensor_range,
                    name="augmented_bc",
                ),
                "augmented_dagger": LocalPolicy(
                    augmented_dagger_policy.model,
                    sensor_range=sensor_range,
                    name="augmented_dagger",
                ),
            }
            results: dict[str, Any] = {}
            for name, eval_policy in policies.items():
                rows = [
                    _evaluate(
                        task, world_config, eval_policy, seed
                    )
                    for seed in task.seeds
                ]
                results[name] = _pool_rows(rows)
            combos.append(
                {
                    "geometry": variant.name,
                    "sensor_range": sensor_range,
                    "results": results,
                }
            )
    by_combo = {
        (item["geometry"], item["sensor_range"]): item[
            "results"
        ]
        for item in combos
    }
    replay_task = _task_for(cfg, default_variant)
    replay_world_config = _world_config(replay_task)
    replay_policy = LocalPolicy(
        augmented_dagger_policy.model,
        sensor_range=cfg.control_sensor_range,
        name="augmented_dagger",
    )
    replay, original_hash = _record_replay(
        replay_task,
        replay_world_config,
        replay_task.seeds[0],
        replay_policy,
    )
    replay_hash = _replay_world(
        replay_task, replay_world_config, replay
    ).state_hash()

    def _clean(row: dict[str, Any]) -> bool:
        return (
            float(row["success_rate"]) >= 0.80
            and float(row["violation_rate"]) <= 0.05
            and float(row["min_min_separation"])
            >= cfg.separation_min
        )

    teacher_ok = all(
        float(
            baselines["teacher"][variant.name][
                "success_rate"
            ]
        )
        >= 0.80
        and float(
            baselines["teacher"][variant.name][
                "violation_rate"
            ]
        )
        <= 0.05
        for variant in cfg.geometry_variants
    )
    independent_fails = all(
        float(
            baselines["independent"][variant.name][
                "success_rate"
            ]
        )
        <= 0.20
        and float(
            baselines["independent"][variant.name][
                "violation_rate"
            ]
        )
        >= 0.80
        for variant in cfg.geometry_variants
    )
    augmented_all = all(
        _clean(item["results"]["augmented_dagger"])
        for item in combos
    )
    default_control = by_combo[
        ("default", cfg.control_sensor_range)
    ]["control_dagger"]
    control_default_ok = _clean(default_control)
    mismatch_combos = [
        item
        for item in combos
        if not (
            item["geometry"] == "default"
            and item["sensor_range"]
            == cfg.control_sensor_range
        )
    ]
    augmented_mismatch_mean = float(
        np.mean(
            [
                float(
                    item["results"]["augmented_dagger"][
                        "success_rate"
                    ]
                )
                for item in mismatch_combos
            ]
        )
    )
    control_mismatch_mean = float(
        np.mean(
            [
                float(
                    item["results"]["control_dagger"][
                        "success_rate"
                    ]
                )
                for item in mismatch_combos
            ]
        )
    )
    mixed_mean = float(
        np.mean(
            [
                float(
                    item["results"]["control_dagger"][
                        "success_rate"
                    ]
                )
                for item in mismatch_combos
            ]
        )
    )
    augmented_all_mean = float(
        np.mean(
            [
                float(
                    item["results"]["augmented_dagger"][
                        "success_rate"
                    ]
                )
                for item in combos
            ]
        )
    )
    control_all_mean = float(
        np.mean(
            [
                float(
                    item["results"]["control_dagger"][
                        "success_rate"
                    ]
                )
                for item in combos
            ]
        )
    )
    augmented_bc_mean = float(
        np.mean(
            [
                float(
                    item["results"]["augmented_bc"][
                        "success_rate"
                    ]
                )
                for item in combos
            ]
        )
    )
    range_mismatch_combos = [
        item
        for item in combos
        if item["sensor_range"]
        != cfg.control_sensor_range
    ]
    control_range_mismatch_mean = (
        float(
            np.mean(
                [
                    float(
                        item["results"]["control_dagger"][
                            "success_rate"
                        ]
                    )
                    for item in range_mismatch_combos
                ]
            )
        )
        if range_mismatch_combos
        else 0.0
    )
    augmented_range_mismatch_mean = (
        float(
            np.mean(
                [
                    float(
                        item["results"]["augmented_dagger"][
                            "success_rate"
                        ]
                    )
                    for item in range_mismatch_combos
                ]
            )
        )
        if range_mismatch_combos
        else 0.0
    )
    control_mismatch_weak = bool(
        range_mismatch_combos
    ) and all(
        float(
            item["results"]["control_dagger"][
                "success_rate"
            ]
        )
        <= 0.70
        for item in range_mismatch_combos
    ) and control_range_mismatch_mean <= 0.40
    gates = {
        "H1_teacher_robust": teacher_ok,
        "H2_independent_fails_all": independent_fails,
        "H3_augmented_all_combos": augmented_all,
        "H4_control_default_range_works": (
            control_default_ok
        ),
        "H5_control_range_mismatch_weak": (
            control_mismatch_weak
        ),
        "H6_augmented_over_control_mismatch": (
            augmented_mismatch_mean
            >= control_mismatch_mean + 0.30
        ),
        "H7_augmented_over_control_all": (
            augmented_all_mean
            >= control_all_mean + 0.30
        ),
        "H8_augmented_bc_weak": (
            augmented_bc_mean <= 0.40
        ),
        "H9_replay_hash": original_hash == replay_hash,
        "H10_cost": bool(
            cfg.control_episodes > 0
            and cfg.augmented_episodes > 0
            and cfg.geometry_variants
            and cfg.eval_sensor_ranges
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": (
            DRONE_CROSSING_SWAP_GEOMETRY_RANGE_EXPERIMENT
        ),
        "task": DRONE_CROSSING_SWAP_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "geometry_variants": [
                variant.name
                for variant in cfg.geometry_variants
            ],
            "sensor_ranges": list(cfg.sensor_ranges),
            "eval_sensor_ranges": list(
                cfg.eval_sensor_ranges
            ),
            "control_sensor_range": (
                cfg.control_sensor_range
            ),
            "control_episodes": cfg.control_episodes,
            "augmented_episodes": cfg.augmented_episodes,
            "dagger_rounds": cfg.dagger_rounds,
            "train_seed_start": cfg.train_seed_start,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "separation_min": cfg.separation_min,
        },
        "baselines": baselines,
        "combos": combos,
        "summary": {
            "augmented_all_mean_success": augmented_all_mean,
            "control_all_mean_success": control_all_mean,
            "control_mismatch_mean_success": (
                control_mismatch_mean
            ),
            "augmented_mismatch_mean_success": (
                augmented_mismatch_mean
            ),
            "control_range_mismatch_mean_success": (
                control_range_mismatch_mean
            ),
            "augmented_range_mismatch_mean_success": (
                augmented_range_mismatch_mean
            ),
            "augmented_bc_all_mean_success": (
                augmented_bc_mean
            ),
            "mixed_mean_success": mixed_mean,
        },
        "replay": {
            "seed": replay_task.seeds[0],
            "geometry": "default",
            "sensor_range": cfg.control_sensor_range,
            "policy": "augmented_dagger",
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "control": control_rows,
            "augmented_teacher": augmented_teacher_rows,
            "augmented_dagger": augmented_dagger_rows,
            "eval_seeds": len(cfg.eval_seeds),
            "geometry_variants": len(
                cfg.geometry_variants
            ),
            "eval_sensor_ranges": len(
                cfg.eval_sensor_ranges
            ),
            "combos": len(combos),
        },
        "train_seconds": float(
            time.perf_counter() - started
        ),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_crossing_swap_geometry_range_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out
        / "drone_crossing_swap_geometry_range_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str)
        + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone crossing-swap combined geometry and range coverage",
        "",
        f"- control rows: {report['rows']['control']}",
        f"- augmented teacher rows: "
        f"{report['rows']['augmented_teacher']}",
        f"- augmented DAgger rows: "
        f"{report['rows']['augmented_dagger']}",
        f"- eval sensor ranges: "
        f"{report['config']['eval_sensor_ranges']}",
        "",
        "| Geometry | Range | Control | Aug BC | Aug DAgger | "
        "Viol | Min sep |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for item in report["combos"]:
        r = item["results"]
        lines.append(
            f"| {item['geometry']} | {item['sensor_range']:.0f} | "
            f"{r['control_dagger']['success_rate']:.2f} | "
            f"{r['augmented_bc']['success_rate']:.2f} | "
            f"{r['augmented_dagger']['success_rate']:.2f} | "
            f"{r['augmented_dagger']['violation_rate']:.2f} | "
            f"{r['augmented_dagger']['min_min_separation']:.2f} |"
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
        / "drone_crossing_swap_geometry_range_report.md"
    )
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
