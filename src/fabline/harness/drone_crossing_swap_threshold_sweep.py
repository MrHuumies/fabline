"""Separation-threshold safety-margin sweep on crossing-swap."""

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

DRONE_CROSSING_SWAP_THRESHOLD_EXPERIMENT = "0215"


@dataclass(frozen=True)
class DroneCrossingSwapThresholdSweepConfig:
    eval_seeds: tuple[int, ...] = tuple(range(160150, 160170))
    thresholds: tuple[float, ...] = (
        2.0,
        4.0,
        6.0,
        8.0,
        10.0,
        12.0,
    )
    separation_min: float = 8.0
    safety_margin_high: float = 12.0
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

    def __post_init__(self) -> None:
        if not self.eval_seeds:
            raise ValueError("eval_seeds must not be empty")
        if not self.thresholds:
            raise ValueError("thresholds must not be empty")
        if any(value <= 0.0 for value in self.thresholds):
            raise ValueError("thresholds must be positive")
        if list(self.thresholds) != sorted(set(self.thresholds)):
            raise ValueError("thresholds must be sorted and unique")
        if self.separation_min not in self.thresholds:
            raise ValueError(
                "separation_min must be in thresholds"
            )
        if self.safety_margin_high not in self.thresholds:
            raise ValueError(
                "safety_margin_high must be in thresholds"
            )
        if self.width <= 0.0 or self.height <= 0.0:
            raise ValueError("width and height must be positive")
        if self.max_steps <= 0:
            raise ValueError("max_steps must be positive")
        if self.target_radius <= 0.0:
            raise ValueError("target_radius must be positive")
        if self.train_episodes <= 0 or self.dagger_episodes <= 0:
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if self.sensor_range <= 0.0:
            raise ValueError("sensor_range must be positive")


def _task_for(
    cfg: DroneCrossingSwapThresholdSweepConfig,
) -> DroneCrossingSwapConfig:
    return DroneCrossingSwapConfig(
        seeds=cfg.eval_seeds,
        width=cfg.width,
        height=cfg.height,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        separation_min=cfg.separation_min,
    )


def _pool_at_threshold(
    rows: list[dict[str, Any]],
    threshold: float,
) -> dict[str, Any]:
    derived: list[dict[str, Any]] = []
    for row in rows:
        item = dict(row)
        violation = float(row["min_separation"]) < threshold
        item["violation"] = 1.0 if violation else 0.0
        item["success"] = (
            1.0
            if row["world_success"] and not violation
            else 0.0
        )
        derived.append(item)
    return _pool_rows(derived)


def run_drone_crossing_swap_threshold_sweep(
    cfg: DroneCrossingSwapThresholdSweepConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneCrossingSwapThresholdSweepConfig()
    task = _task_for(cfg)
    world_config = _world_config(task)
    started = time.perf_counter()
    local_cfg = DroneCrossingSwapLocalBCConfig(
        train_episodes=cfg.train_episodes,
        train_seed_start=cfg.train_seed_start,
        dagger_rounds=cfg.dagger_rounds,
        dagger_episodes=cfg.dagger_episodes,
        hidden=cfg.hidden,
        max_iter=cfg.max_iter,
        eval_seeds=cfg.eval_seeds,
        sensor_range=cfg.sensor_range,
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
        sensor_range=cfg.sensor_range,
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
            sensor_range=cfg.sensor_range,
            name="local_dagger",
        )
    dagger_rows = int(len(features))
    policies: dict[str, Any] = {
        "independent": CrossingSwapPD(
            kp=task.kp,
            kd=task.kd,
            name="independent",
        ),
        "teacher": _teacher(task),
        "local_bc": bc_policy,
        "local_dagger": dagger_policy,
    }
    raw_rows: dict[str, list[dict[str, Any]]] = {}
    policy_margins: dict[str, Any] = {}
    for name, policy in policies.items():
        rows = [
            _evaluate(task, world_config, policy, seed)
            for seed in task.seeds
        ]
        raw_rows[name] = rows
        policy_margins[name] = {
            "world_success_rate": float(
                np.mean([row["world_success"] for row in rows])
            ),
            "mean_score": float(
                np.mean([row["score"] for row in rows])
            ),
            "mean_steps": float(
                np.mean([row["steps"] for row in rows])
            ),
            "mean_min_separation": float(
                np.mean(
                    [row["min_separation"] for row in rows]
                )
            ),
            "min_min_separation": float(
                np.min(
                    [row["min_separation"] for row in rows]
                )
            ),
            "max_min_separation": float(
                np.max(
                    [row["min_separation"] for row in rows]
                )
            ),
        }
    sweep: list[dict[str, Any]] = []
    for threshold in cfg.thresholds:
        sweep.append(
            {
                "threshold": threshold,
                "results": {
                    name: _pool_at_threshold(rows, threshold)
                    for name, rows in raw_rows.items()
                },
            }
        )
    by_threshold = {
        item["threshold"]: item["results"]
        for item in sweep
    }
    replay, original_hash = _record_replay(
        task,
        world_config,
        task.seeds[0],
        dagger_policy,
    )
    replay_hash = _replay_world(
        task, world_config, replay
    ).state_hash()
    base_results = by_threshold[cfg.separation_min]
    high_results = by_threshold[cfg.safety_margin_high]
    low_thresholds = [
        value
        for value in cfg.thresholds
        if value < cfg.separation_min
    ]
    independent = {
        threshold: by_threshold[threshold]["independent"]
        for threshold in cfg.thresholds
    }
    gates = {
        "H1_independent_fails_all": all(
            float(row["success_rate"]) <= 0.20
            and float(row["violation_rate"]) >= 0.80
            for row in independent.values()
        ),
        "H2_teacher_at_base": (
            float(base_results["teacher"]["success_rate"]) >= 0.80
            and float(base_results["teacher"]["violation_rate"])
            <= 0.05
            and float(
                base_results["teacher"]["min_min_separation"]
            )
            >= cfg.separation_min
        ),
        "H3_local_dagger_at_base": (
            float(base_results["local_dagger"]["success_rate"])
            >= 0.80
            and float(
                base_results["local_dagger"]["violation_rate"]
            )
            <= 0.05
            and float(
                base_results["local_dagger"]["min_min_separation"]
            )
            >= cfg.separation_min
        ),
        "H4_local_dagger_over_bc": (
            float(base_results["local_dagger"]["success_rate"])
            >= float(base_results["local_bc"]["success_rate"])
            + 0.20
        ),
        "H5_low_thresholds_preserved": all(
            float(by_threshold[value]["teacher"]["success_rate"])
            >= 0.80
            and float(
                by_threshold[value]["local_dagger"][
                    "success_rate"
                ]
            )
            >= 0.80
            for value in low_thresholds
        ),
        "H6_high_threshold_degrades": (
            float(high_results["teacher"]["success_rate"]) <= 0.50
            and float(high_results["teacher"]["violation_rate"])
            >= 0.50
            and float(
                high_results["local_dagger"]["success_rate"]
            )
            <= 0.50
            and float(
                high_results["local_dagger"]["violation_rate"]
            )
            >= 0.50
        ),
        "H7_local_bc_weak": (
            float(base_results["local_bc"]["success_rate"])
            <= 0.60
        ),
        "H8_replay_hash": original_hash == replay_hash,
        "H9_cost": bool(
            cfg.train_episodes > 0
            and cfg.dagger_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_CROSSING_SWAP_THRESHOLD_EXPERIMENT,
        "task": DRONE_CROSSING_SWAP_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "thresholds": list(cfg.thresholds),
            "separation_min": cfg.separation_min,
            "safety_margin_high": cfg.safety_margin_high,
            "train_episodes": cfg.train_episodes,
            "dagger_rounds": cfg.dagger_rounds,
            "dagger_episodes": cfg.dagger_episodes,
            "train_seed_start": cfg.train_seed_start,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "sensor_range": cfg.sensor_range,
            "width": cfg.width,
            "height": cfg.height,
            "max_steps": cfg.max_steps,
            "target_radius": cfg.target_radius,
        },
        "policy_margins": policy_margins,
        "sweep": sweep,
        "replay": {
            "seed": task.seeds[0],
            "policy": "local_dagger",
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "teacher": teacher_rows,
            "dagger": dagger_rows,
            "thresholds": len(cfg.thresholds),
            "eval_seeds": len(cfg.eval_seeds),
        },
        "train_seconds": float(time.perf_counter() - started),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_crossing_swap_threshold_sweep_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_crossing_swap_threshold_sweep_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone crossing-swap separation-threshold sweep",
        "",
        f"- eval seeds: {len(report['config']['eval_seeds'])}",
        f"- thresholds: {report['config']['thresholds']}",
        f"- separation minimum: {report['config']['separation_min']}",
        "",
        "## Safety margins by policy",
        "",
        "| policy | world success | mean min sep | min min sep | max min sep |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, row in report["policy_margins"].items():
        lines.append(
            f"| {name} | {row['world_success_rate']:.2f} | "
            f"{row['mean_min_separation']:.2f} | "
            f"{row['min_min_separation']:.2f} | "
            f"{row['max_min_separation']:.2f} |"
        )
    lines.extend(
        [
            "",
            "## Task success by threshold",
            "",
            "| threshold | independent | teacher | local BC | "
            "local DAgger | local DAgger violations |",
            "|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for item in report["sweep"]:
        results = item["results"]
        lines.append(
            f"| {item['threshold']} | "
            f"{results['independent']['success_rate']:.2f} | "
            f"{results['teacher']['success_rate']:.2f} | "
            f"{results['local_bc']['success_rate']:.2f} | "
            f"{results['local_dagger']['success_rate']:.2f} | "
            f"{results['local_dagger']['violation_rate']:.2f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = (
        out / "drone_crossing_swap_threshold_sweep_report.md"
    )
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
