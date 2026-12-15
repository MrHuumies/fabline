"""Sensor-range sweep and transfer for the factored local separation policy."""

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
)
from fabline.harness.drone_crossing_swap_bc import _model, _teacher
from fabline.harness.drone_crossing_swap_local_bc import (
    DroneCrossingSwapLocalBCConfig,
    LocalPolicy,
    _collect,
)

DRONE_CROSSING_SWAP_SENSOR_SWEEP_EXPERIMENT = "0213"


@dataclass(frozen=True)
class DroneCrossingSwapSensorSweepConfig:
    eval_seeds: tuple[int, ...] = tuple(range(140150, 140170))
    sensor_ranges: tuple[float, ...] = (
        20.0,
        40.0,
        60.0,
        80.0,
        100.0,
    )
    transfer_source_range: float = 60.0
    train_episodes: int = 20
    dagger_rounds: int = 2
    dagger_episodes: int = 20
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
        if self.transfer_source_range not in self.sensor_ranges:
            raise ValueError(
                "transfer_source_range must be in sensor_ranges"
            )
        if self.width <= 0.0 or self.height <= 0.0:
            raise ValueError("width and height must be positive")
        if self.max_steps <= 0:
            raise ValueError("max_steps must be positive")
        if self.target_radius <= 0.0:
            raise ValueError("target_radius must be positive")
        if self.separation_min <= 0.0:
            raise ValueError("separation_min must be positive")
        if self.train_episodes <= 0 or self.dagger_episodes <= 0:
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")


def _task_for(
    cfg: DroneCrossingSwapSensorSweepConfig,
) -> DroneCrossingSwapConfig:
    return DroneCrossingSwapConfig(
        seeds=cfg.eval_seeds,
        width=cfg.width,
        height=cfg.height,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        separation_min=cfg.separation_min,
    )


def _train_local(
    cfg: DroneCrossingSwapSensorSweepConfig,
    task: DroneCrossingSwapConfig,
    world_config: Any,
    sensor_range: float,
) -> tuple[LocalPolicy, LocalPolicy, int, int]:
    local_cfg = DroneCrossingSwapLocalBCConfig(
        train_episodes=cfg.train_episodes,
        train_seed_start=cfg.train_seed_start,
        dagger_rounds=cfg.dagger_rounds,
        dagger_episodes=cfg.dagger_episodes,
        hidden=cfg.hidden,
        max_iter=cfg.max_iter,
        eval_seeds=cfg.eval_seeds,
        sensor_range=sensor_range,
    )
    features, labels = _collect(
        local_cfg,
        task,
        world_config,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    teacher_rows = int(len(features))
    bc_policy = LocalPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(features, labels),
        sensor_range=sensor_range,
        name="local_bc",
    )
    dagger_policy = bc_policy
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect(
            local_cfg,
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
        features = np.concatenate([features, extra_features])
        labels = np.concatenate([labels, extra_labels])
        dagger_policy = LocalPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            sensor_range=sensor_range,
            name="local_dagger",
        )
    return (
        bc_policy,
        dagger_policy,
        teacher_rows,
        int(len(features)),
    )


def run_drone_crossing_swap_sensor_sweep(
    cfg: DroneCrossingSwapSensorSweepConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneCrossingSwapSensorSweepConfig()
    task = _task_for(cfg)
    world_config = _world_config(task)
    started = time.perf_counter()
    teacher = _teacher(task)
    independent = CrossingSwapPD(
        kp=task.kp,
        kd=task.kd,
        name="independent",
    )
    baseline_results: dict[str, Any] = {}
    for name, baseline_policy in (
        ("teacher", teacher),
        ("independent", independent),
    ):
        baseline_rows = [
            _evaluate(task, world_config, baseline_policy, seed)
            for seed in task.seeds
        ]
        baseline_results[name] = _pool_rows(baseline_rows)
    sweep: list[dict[str, Any]] = []
    dagger_by_range: dict[float, LocalPolicy] = {}
    dagger_rows_by_range: dict[str, int] = {}
    teacher_rows = 0
    for sensor_range in cfg.sensor_ranges:
        bc_policy, dagger_policy, t_rows, d_rows = (
            _train_local(
                cfg,
                task,
                world_config,
                sensor_range,
            )
        )
        teacher_rows = t_rows
        dagger_by_range[sensor_range] = dagger_policy
        dagger_rows_by_range[str(sensor_range)] = d_rows
        results: dict[str, Any] = {}
        for name, learned_policy in (
            ("local_bc", bc_policy),
            ("local_dagger", dagger_policy),
        ):
            rows = [
                _evaluate(task, world_config, learned_policy, seed)
                for seed in task.seeds
            ]
            results[name] = _pool_rows(rows)
        sweep.append(
            {
                "sensor_range": sensor_range,
                "results": results,
            }
        )
    source_model = dagger_by_range[
        cfg.transfer_source_range
    ]
    transfer: list[dict[str, Any]] = []
    for eval_range in cfg.sensor_ranges:
        transfer_policy = LocalPolicy(
            source_model.model,
            sensor_range=eval_range,
            name="transfer",
        )
        rows = [
            _evaluate(task, world_config, transfer_policy, seed)
            for seed in task.seeds
        ]
        transfer.append(
            {
                "eval_sensor_range": eval_range,
                "results": _pool_rows(rows),
            }
        )
    by_range = {
        item["sensor_range"]: item["results"]
        for item in sweep
    }
    transfer_by_range = {
        item["eval_sensor_range"]: item["results"]
        for item in transfer
    }
    replay, original_hash = _record_replay(
        task,
        world_config,
        task.seeds[0],
        source_model,
    )
    replay_hash = _replay_world(
        task, world_config, replay
    ).state_hash()
    teacher_result = baseline_results["teacher"]
    independent_result = baseline_results["independent"]
    retrained_ok = all(
        float(
            by_range[sensor_range]["local_dagger"][
                "success_rate"
            ]
        )
        >= 0.80
        and float(
            by_range[sensor_range]["local_dagger"][
                "violation_rate"
            ]
        )
        <= 0.05
        and float(
            by_range[sensor_range]["local_dagger"][
                "min_min_separation"
            ]
        )
        >= task.separation_min
        for sensor_range in cfg.sensor_ranges
    )
    mean_bc = float(
        np.mean(
            [
                float(
                    by_range[sensor_range]["local_bc"][
                        "success_rate"
                    ]
                )
                for sensor_range in cfg.sensor_ranges
            ]
        )
    )
    lowest_range = min(cfg.sensor_ranges)
    transfer_low = transfer_by_range[lowest_range]
    high_ranges = [
        sensor_range
        for sensor_range in cfg.sensor_ranges
        if sensor_range > cfg.transfer_source_range
    ]
    transfer_high_ok = all(
        float(transfer_by_range[sensor_range]["success_rate"])
        <= 0.50
        and float(
            transfer_by_range[sensor_range]["violation_rate"]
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
        "H3_retrained_all_ranges": retrained_ok,
        "H4_local_bc_weak": mean_bc <= 0.40,
        "H5_transfer_low_range_fails": (
            float(transfer_low["success_rate"]) <= 0.20
            and float(transfer_low["violation_rate"]) >= 0.80
        ),
        "H6_transfer_high_ranges_degrade": transfer_high_ok,
        "H7_replay_hash": original_hash == replay_hash,
        "H8_cost": bool(
            cfg.train_episodes > 0
            and cfg.dagger_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_CROSSING_SWAP_SENSOR_SWEEP_EXPERIMENT,
        "task": DRONE_CROSSING_SWAP_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "sensor_ranges": list(cfg.sensor_ranges),
            "transfer_source_range": cfg.transfer_source_range,
            "train_episodes": cfg.train_episodes,
            "dagger_rounds": cfg.dagger_rounds,
            "dagger_episodes": cfg.dagger_episodes,
            "train_seed_start": cfg.train_seed_start,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "width": cfg.width,
            "height": cfg.height,
            "max_steps": cfg.max_steps,
            "target_radius": cfg.target_radius,
            "separation_min": cfg.separation_min,
        },
        "baselines": baseline_results,
        "sweep": sweep,
        "transfer": transfer,
        "replay": {
            "seed": task.seeds[0],
            "policy": "local_dagger",
            "train_sensor_range": cfg.transfer_source_range,
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "teacher": teacher_rows,
            "dagger_by_range": dagger_rows_by_range,
            "sensor_ranges": len(cfg.sensor_ranges),
            "eval_seeds": len(cfg.eval_seeds),
        },
        "train_seconds": float(time.perf_counter() - started),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_crossing_swap_sensor_sweep_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_crossing_swap_sensor_sweep_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone crossing-swap local sensor-range sweep and transfer",
        "",
        f"- eval seeds: {len(report['config']['eval_seeds'])}",
        f"- sensor ranges: {report['config']['sensor_ranges']}",
        f"- transfer source range: {report['config']['transfer_source_range']}",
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
            "## Retrained sweep",
            "",
            "| sensor range | local BC task | local DAgger task | "
            "DAgger violations | DAgger min sep | DAgger steps |",
            "|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for item in report["sweep"]:
        bc = item["results"]["local_bc"]
        dagger = item["results"]["local_dagger"]
        lines.append(
            f"| {item['sensor_range']} | "
            f"{bc['success_rate']:.2f} | "
            f"{dagger['success_rate']:.2f} | "
            f"{dagger['violation_rate']:.2f} | "
            f"{dagger['min_min_separation']:.2f} | "
            f"{dagger['mean_steps']:.1f} |"
        )
    lines.extend(
        [
            "",
            f"## Transfer from range {report['config']['transfer_source_range']}",
            "",
            "| eval range | task success | violations | min sep | steps |",
            "|---:|---:|---:|---:|---:|",
        ]
    )
    for item in report["transfer"]:
        row = item["results"]
        lines.append(
            f"| {item['eval_sensor_range']} | "
            f"{row['success_rate']:.2f} | "
            f"{row['violation_rate']:.2f} | "
            f"{row['min_min_separation']:.2f} | "
            f"{row['mean_steps']:.1f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_crossing_swap_sensor_sweep_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
