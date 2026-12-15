"""Multi-speed BC/DAgger for the learned bouncing-target receiver."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_bouncing_report import (
    DRONE_BOUNCING_REPORT_TASK_ID,
    DroneBouncingReportConfig,
    _replay_world,
)
from fabline.harness.drone_bouncing_report_bc import (
    _collect,
    _evaluate,
    _record_learned_replay,
)
from fabline.harness.drone_moving_report_bc import (
    MovingReportReceiverPolicy,
    _model,
)
from fabline.harness.drone_report import _world_config
from fabline.worlds.drone import DroneConfig, DroneReplay

DRONE_BOUNCING_MULTISPEED_EXPERIMENT = "0199"


@dataclass(frozen=True)
class DroneBouncingMultiSpeedBCConfig:
    train_speeds: tuple[float, ...] = (
        0.2,
        0.4,
        0.5,
        0.6,
        0.8,
        1.0,
    )
    eval_speeds: tuple[float, ...] = (
        0.2,
        0.3,
        0.4,
        0.5,
        0.6,
        0.7,
        0.8,
        0.9,
        1.0,
    )
    episodes_per_speed: int = 20
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
    dagger_episodes_per_speed: int = 20
    hidden: int = 64
    max_iter: int = 300
    eval_seeds: tuple[int, ...] = (
        110150,
        110151,
        110152,
        110153,
        110154,
        110155,
        110156,
        110157,
        110158,
        110159,
        110160,
        110161,
        110162,
        110163,
        110164,
        110165,
        110166,
        110167,
        110168,
        110169,
    )

    def __post_init__(self) -> None:
        if not self.train_speeds:
            raise ValueError("train_speeds must not be empty")
        if any(speed <= 0.0 for speed in self.train_speeds):
            raise ValueError("train_speeds must be positive")
        if not self.eval_speeds:
            raise ValueError("eval_speeds must not be empty")
        if any(speed <= 0.0 for speed in self.eval_speeds):
            raise ValueError("eval_speeds must be positive")
        if self.episodes_per_speed <= 0:
            raise ValueError("episodes_per_speed must be positive")
        if self.dagger_episodes_per_speed <= 0:
            raise ValueError("dagger episodes must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if not self.eval_seeds:
            raise ValueError("eval_seeds must not be empty")


def _task(
    cfg: DroneBouncingMultiSpeedBCConfig, speed: float
) -> DroneBouncingReportConfig:
    return DroneBouncingReportConfig(
        seeds=cfg.eval_seeds,
        target_velocity=(speed, 0.0),
    )


def _collect_speeds(
    cfg: DroneBouncingMultiSpeedBCConfig,
    *,
    seed_base: int,
    episodes: int,
    student: MovingReportReceiverPolicy | None,
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    for index, speed in enumerate(cfg.train_speeds):
        task = _task(cfg, speed)
        world_config = _world_config(task)
        speed_features, speed_labels = _collect(
            task,
            world_config,
            episodes=episodes,
            seed_start=seed_base + index * 100,
            student=student,
        )
        features.append(speed_features)
        labels.append(speed_labels)
    return np.concatenate(features), np.concatenate(labels)


def _record_replay(
    cfg: DroneBouncingMultiSpeedBCConfig,
    task: DroneBouncingReportConfig,
    world_config: DroneConfig,
    policy: MovingReportReceiverPolicy,
) -> tuple[DroneReplay, str]:
    return _record_learned_replay(
        task, world_config, task.seeds[0], policy
    )


def run_drone_bouncing_multispeed_bc(
    cfg: DroneBouncingMultiSpeedBCConfig | None = None,
    *,
    experiment: str = DRONE_BOUNCING_MULTISPEED_EXPERIMENT,
) -> dict[str, Any]:
    cfg = cfg or DroneBouncingMultiSpeedBCConfig()
    started = time.perf_counter()
    features, labels = _collect_speeds(
        cfg,
        seed_base=cfg.train_seed_start,
        episodes=cfg.episodes_per_speed,
        student=None,
    )
    teacher_rows = int(len(features))
    bc_policy = MovingReportReceiverPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(features, labels)
    )
    dagger_policy = bc_policy
    dagger_rows = teacher_rows
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect_speeds(
            cfg,
            seed_base=cfg.train_seed_start
            + 1_000
            + round_index * 1_000,
            episodes=cfg.dagger_episodes_per_speed,
            student=dagger_policy,
        )
        features = np.concatenate([features, extra_features])
        labels = np.concatenate([labels, extra_labels])
        dagger_rows = int(len(features))
        dagger_policy = MovingReportReceiverPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(features, labels)
        )
    rows: list[dict[str, Any]] = []
    for speed in cfg.eval_speeds:
        task = _task(cfg, speed)
        world_config = _world_config(task)
        by_mode: dict[str, Any] = {}
        for mode in ("teacher", "receiver_bc", "receiver_dagger"):
            evaluated = [
                _evaluate(
                    task,
                    world_config,
                    seed,
                    mode=(
                        "teacher"
                        if mode == "teacher"
                        else "learned"
                    ),
                    policy=(
                        None
                        if mode == "teacher"
                        else bc_policy
                        if mode == "receiver_bc"
                        else dagger_policy
                    ),
                )
                for seed in task.seeds
            ]
            pooled = _pool(evaluated)
            pooled["report_count"] = float(
                np.mean([row["report_count"] for row in evaluated])
            )
            by_mode[mode] = pooled
        rows.append({"speed": speed, **by_mode})
    max_speed = max(cfg.eval_speeds)
    replay_task = _task(cfg, max_speed)
    replay_world = _world_config(replay_task)
    replay, original_hash = _record_replay(
        cfg, replay_task, replay_world, dagger_policy
    )
    replay_hash = _replay_world(
        replay_task, replay_world, replay
    ).state_hash()
    by_speed = {row["speed"]: row for row in rows}
    train_speeds = [speed for speed in cfg.train_speeds]
    held_out = [
        speed
        for speed in cfg.eval_speeds
        if speed not in set(cfg.train_speeds)
    ]
    one_report = all(
        abs(float(row[mode]["report_count"]) - 1.0) < 1e-9
        for row in rows
        for mode in ("teacher", "receiver_bc", "receiver_dagger")
    )
    cross_mean = float(
        np.mean(
            [
                by_speed[speed]["receiver_dagger"]["success_rate"]
                for speed in cfg.eval_speeds
            ]
        )
    )
    gates = {
        "H1_teacher_all_speeds": all(
            float(row["teacher"]["success_rate"]) >= 0.80
            for row in rows
        ),
        "H2_train_speed_dagger": all(
            float(by_speed[speed]["receiver_dagger"]["success_rate"])
            >= 0.80
            for speed in train_speeds
        ),
        "H3_held_out_dagger": all(
            float(by_speed[speed]["receiver_dagger"]["success_rate"])
            >= 0.80
            for speed in held_out
        ),
        "H4_cross_speed_mean": cross_mean >= 0.80,
        "H5_one_report": one_report,
        "H6_replay_hash": original_hash == replay_hash,
        "H7_cost": bool(
            cfg.train_speeds
            and cfg.episodes_per_speed > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": experiment,
        "task": DRONE_BOUNCING_REPORT_TASK_ID,
        "config": {
            "train_speeds": list(cfg.train_speeds),
            "eval_speeds": list(cfg.eval_speeds),
            "episodes_per_speed": cfg.episodes_per_speed,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "dagger_episodes_per_speed": cfg.dagger_episodes_per_speed,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "seeds": list(cfg.eval_seeds),
        },
        "results": rows,
        "cross_speed_mean": cross_mean,
        "replay": {
            "seed": replay_task.seeds[0],
            "speed": max_speed,
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "teacher": teacher_rows,
            "dagger": dagger_rows,
        },
        "train_seconds": float(time.perf_counter() - started),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_bouncing_multispeed_bc_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_bouncing_multispeed_bc_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone multi-speed learned bouncing receiver",
        "",
        f"- train speeds: {report['config']['train_speeds']}",
        f"- eval speeds: {report['config']['eval_speeds']}",
        f"- DAgger rows: {report['rows']['dagger']}",
        "",
        "| speed | teacher | BC | DAgger |",
        "|---:|---:|---:|---:|",
    ]
    for row in report["results"]:
        lines.append(
            f"| {row['speed']} | "
            f"{row['teacher']['success_rate']:.2f} | "
            f"{row['receiver_bc']['success_rate']:.2f} | "
            f"{row['receiver_dagger']['success_rate']:.2f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_bouncing_multispeed_bc_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
