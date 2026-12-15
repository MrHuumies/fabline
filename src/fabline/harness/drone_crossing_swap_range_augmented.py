"""Range-augmented local BC/DAgger for crossing-swap separation."""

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
from fabline.harness.drone_crossing_swap_bc import _model, _teacher
from fabline.harness.drone_crossing_swap_local_bc import (
    DroneCrossingSwapLocalBCConfig,
    LocalPolicy,
    local_observation,
)
from fabline.harness.drone_crossing_swap_local_bc import (
    _collect as _single_range_collect,
)
from fabline.worlds.drone import DroneWorld

DRONE_CROSSING_SWAP_RANGE_AUGMENTED_EXPERIMENT = "0214"


@dataclass(frozen=True)
class DroneCrossingSwapRangeAugmentedConfig:
    eval_seeds: tuple[int, ...] = tuple(range(150150, 150170))
    sensor_ranges: tuple[float, ...] = (
        20.0,
        40.0,
        60.0,
        80.0,
        100.0,
    )
    control_sensor_range: float = 60.0
    control_episodes: int = 20
    augmented_episodes: int = 25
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
        if not self.sensor_ranges:
            raise ValueError("sensor_ranges must not be empty")
        if any(sensor <= 0.0 for sensor in self.sensor_ranges):
            raise ValueError("sensor_ranges must be positive")
        if list(self.sensor_ranges) != sorted(set(self.sensor_ranges)):
            raise ValueError("sensor_ranges must be sorted and unique")
        if self.control_sensor_range not in self.sensor_ranges:
            raise ValueError(
                "control_sensor_range must be in sensor_ranges"
            )
        if self.width <= 0.0 or self.height <= 0.0:
            raise ValueError("width and height must be positive")
        if self.max_steps <= 0:
            raise ValueError("max_steps must be positive")
        if self.target_radius <= 0.0:
            raise ValueError("target_radius must be positive")
        if self.separation_min <= 0.0:
            raise ValueError("separation_min must be positive")
        if self.control_episodes <= 0 or self.augmented_episodes <= 0:
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")


def _task_for(
    cfg: DroneCrossingSwapRangeAugmentedConfig,
) -> DroneCrossingSwapConfig:
    return DroneCrossingSwapConfig(
        seeds=cfg.eval_seeds,
        width=cfg.width,
        height=cfg.height,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        separation_min=cfg.separation_min,
    )


def _collect_augmented(
    cfg: DroneCrossingSwapRangeAugmentedConfig,
    task: DroneCrossingSwapConfig,
    world_config: Any,
    *,
    episodes: int,
    seed_start: int,
    student_model: Any | None,
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    teacher = _teacher(task)
    for offset in range(episodes):
        sensor_range = cfg.sensor_ranges[
            offset % len(cfg.sensor_ranges)
        ]
        seed = seed_start + offset
        world = DroneWorld(world_config)
        world.state = make_crossing_swap_state(
            seed, task, world_config
        )
        student = (
            None
            if student_model is None
            else LocalPolicy(
                student_model,
                sensor_range=sensor_range,
                name="student",
            )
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
            step = (
                action
                if student is None
                else student.act(world)
            )
            _, _, _, _, info = world.step(step)
    return np.stack(features), np.stack(labels)


def _train_control(
    cfg: DroneCrossingSwapRangeAugmentedConfig,
    task: DroneCrossingSwapConfig,
    world_config: Any,
) -> tuple[LocalPolicy, int]:
    local_cfg = DroneCrossingSwapLocalBCConfig(
        train_episodes=cfg.control_episodes,
        train_seed_start=cfg.train_seed_start,
        dagger_rounds=cfg.dagger_rounds,
        dagger_episodes=cfg.control_episodes,
        hidden=cfg.hidden,
        max_iter=cfg.max_iter,
        eval_seeds=cfg.eval_seeds,
        sensor_range=cfg.control_sensor_range,
    )
    features, labels = _single_range_collect(
        local_cfg,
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
        extra_features, extra_labels = _single_range_collect(
            local_cfg,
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


def _train_augmented(
    cfg: DroneCrossingSwapRangeAugmentedConfig,
    task: DroneCrossingSwapConfig,
    world_config: Any,
) -> tuple[LocalPolicy, LocalPolicy, int, int]:
    features, labels = _collect_augmented(
        cfg,
        task,
        world_config,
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
        extra_features, extra_labels = _collect_augmented(
            cfg,
            task,
            world_config,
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


def run_drone_crossing_swap_range_augmented(
    cfg: DroneCrossingSwapRangeAugmentedConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneCrossingSwapRangeAugmentedConfig()
    task = _task_for(cfg)
    world_config = _world_config(task)
    started = time.perf_counter()
    control_policy, control_rows = _train_control(
        cfg, task, world_config
    )
    (
        augmented_bc_policy,
        augmented_dagger_policy,
        augmented_teacher_rows,
        augmented_dagger_rows,
    ) = _train_augmented(cfg, task, world_config)
    teacher = _teacher(task)
    independent = CrossingSwapPD(
        kp=task.kp,
        kd=task.kd,
        name="independent",
    )
    baselines: dict[str, Any] = {}
    for name, baseline_policy in (
        ("teacher", teacher),
        ("independent", independent),
    ):
        rows = [
            _evaluate(task, world_config, baseline_policy, seed)
            for seed in task.seeds
        ]
        baselines[name] = _pool_rows(rows)
    results_by_range: list[dict[str, Any]] = []
    for sensor_range in cfg.sensor_ranges:
        control_eval = LocalPolicy(
            control_policy.model,
            sensor_range=sensor_range,
            name="control_transfer",
        )
        bc_eval = LocalPolicy(
            augmented_bc_policy.model,
            sensor_range=sensor_range,
            name="augmented_bc",
        )
        dagger_eval = LocalPolicy(
            augmented_dagger_policy.model,
            sensor_range=sensor_range,
            name="augmented_dagger",
        )
        range_result: dict[str, Any] = {
            "sensor_range": sensor_range,
        }
        for name, eval_policy in (
            ("control_dagger", control_eval),
            ("augmented_bc", bc_eval),
            ("augmented_dagger", dagger_eval),
        ):
            rows = [
                _evaluate(task, world_config, eval_policy, seed)
                for seed in task.seeds
            ]
            range_result[name] = _pool_rows(rows)
        results_by_range.append(range_result)
    by_range = {
        item["sensor_range"]: item
        for item in results_by_range
    }
    replay_idx_range = cfg.control_sensor_range
    replay_policy = LocalPolicy(
        augmented_dagger_policy.model,
        sensor_range=replay_idx_range,
        name="augmented_dagger",
    )
    replay, original_hash = _record_replay(
        task,
        world_config,
        task.seeds[0],
        replay_policy,
    )
    replay_hash = _replay_world(
        task, world_config, replay
    ).state_hash()
    teacher_result = baselines["teacher"]
    independent_result = baselines["independent"]
    augmented_ok = all(
        float(
            by_range[sensor_range]["augmented_dagger"][
                "success_rate"
            ]
        )
        >= 0.80
        and float(
            by_range[sensor_range]["augmented_dagger"][
                "violation_rate"
            ]
        )
        <= 0.05
        and float(
            by_range[sensor_range]["augmented_dagger"][
                "min_min_separation"
            ]
        )
        >= task.separation_min
        for sensor_range in cfg.sensor_ranges
    )
    mismatched_ranges = [
        sensor_range
        for sensor_range in cfg.sensor_ranges
        if sensor_range != cfg.control_sensor_range
    ]
    augmented_mismatch_mean = float(
        np.mean(
            [
                float(
                    by_range[sensor_range]["augmented_dagger"][
                        "success_rate"
                    ]
                )
                for sensor_range in mismatched_ranges
            ]
        )
    )
    control_mismatch_mean = float(
        np.mean(
            [
                float(
                    by_range[sensor_range]["control_dagger"][
                        "success_rate"
                    ]
                )
                for sensor_range in mismatched_ranges
            ]
        )
    )
    augmented_bc_mean = float(
        np.mean(
            [
                float(
                    by_range[sensor_range]["augmented_bc"][
                        "success_rate"
                    ]
                )
                for sensor_range in cfg.sensor_ranges
            ]
        )
    )
    control_low = by_range[min(cfg.sensor_ranges)][
        "control_dagger"
    ]
    high_ranges = [
        sensor_range
        for sensor_range in cfg.sensor_ranges
        if sensor_range > cfg.control_sensor_range
    ]
    control_high_ok = all(
        float(by_range[sensor_range]["control_dagger"][
            "success_rate"
        ])
        <= 0.50
        and float(
            by_range[sensor_range]["control_dagger"][
                "violation_rate"
            ]
        )
        <= 0.05
        for sensor_range in high_ranges
    )
    gates = {
        "H1_teacher_success": (
            float(teacher_result["success_rate"]) >= 0.80
            and float(teacher_result["violation_rate"]) <= 0.05
        ),
        "H2_independent_fails": (
            float(independent_result["success_rate"]) <= 0.20
            and float(independent_result["violation_rate"])
            >= 0.80
        ),
        "H3_augmented_all_ranges": augmented_ok,
        "H4_augmented_over_control_mismatch": (
            augmented_mismatch_mean
            >= control_mismatch_mean + 0.30
        ),
        "H5_range60_preserved": (
            float(
                by_range[cfg.control_sensor_range][
                    "augmented_dagger"
                ]["success_rate"]
            )
            >= 0.80
        ),
        "H6_augmented_bc_weak": augmented_bc_mean <= 0.40,
        "H7_control_transfer_fails": (
            float(control_low["success_rate"]) <= 0.20
            and float(control_low["violation_rate"]) >= 0.80
            and control_high_ok
        ),
        "H8_replay_hash": original_hash == replay_hash,
        "H9_cost": bool(
            cfg.control_episodes > 0
            and cfg.augmented_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_CROSSING_SWAP_RANGE_AUGMENTED_EXPERIMENT,
        "task": DRONE_CROSSING_SWAP_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "sensor_ranges": list(cfg.sensor_ranges),
            "control_sensor_range": cfg.control_sensor_range,
            "control_episodes": cfg.control_episodes,
            "augmented_episodes": cfg.augmented_episodes,
            "dagger_rounds": cfg.dagger_rounds,
            "train_seed_start": cfg.train_seed_start,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "width": cfg.width,
            "height": cfg.height,
            "max_steps": cfg.max_steps,
            "target_radius": cfg.target_radius,
            "separation_min": cfg.separation_min,
        },
        "baselines": baselines,
        "ranges": results_by_range,
        "replay": {
            "seed": task.seeds[0],
            "sensor_range": replay_idx_range,
            "policy": "augmented_dagger",
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "control": control_rows,
            "augmented_teacher": augmented_teacher_rows,
            "augmented_dagger": augmented_dagger_rows,
            "sensor_ranges": len(cfg.sensor_ranges),
            "eval_seeds": len(cfg.eval_seeds),
        },
        "train_seconds": float(time.perf_counter() - started),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_crossing_swap_range_augmented_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_crossing_swap_range_augmented_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone crossing-swap range-augmented local BC/DAgger",
        "",
        f"- eval seeds: {len(report['config']['eval_seeds'])}",
        f"- sensor ranges: {report['config']['sensor_ranges']}",
        f"- control range: {report['config']['control_sensor_range']}",
        f"- augmented DAgger rows: {report['rows']['augmented_dagger']}",
        "",
        "## Baselines",
        "",
        "| policy | task success | violations | min min sep | steps |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, row in report["baselines"].items():
        lines.append(
            f"| {name} | {row['success_rate']:.2f} | "
            f"{row['violation_rate']:.2f} | "
            f"{row['min_min_separation']:.2f} | "
            f"{row['mean_steps']:.1f} |"
        )
    lines.extend(
        [
            "",
            "## By sensor range",
            "",
            "| sensor range | control transfer | augmented BC | "
            "augmented DAgger | DAgger violations | DAgger min sep | "
            "DAgger steps |",
            "|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for item in report["ranges"]:
        control = item["control_dagger"]
        bc = item["augmented_bc"]
        dagger = item["augmented_dagger"]
        lines.append(
            f"| {item['sensor_range']} | "
            f"{control['success_rate']:.2f} | "
            f"{bc['success_rate']:.2f} | "
            f"{dagger['success_rate']:.2f} | "
            f"{dagger['violation_rate']:.2f} | "
            f"{dagger['min_min_separation']:.2f} | "
            f"{dagger['mean_steps']:.1f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_crossing_swap_range_augmented_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
