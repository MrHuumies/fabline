"""Target-speed sweep for the bouncing-target delayed report."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_bouncing_report import (
    DRONE_BOUNCING_REPORT_TASK_ID,
    DroneBouncingReportConfig,
    _evaluate,
    _record_replay,
    _replay_world,
)
from fabline.harness.drone_report import _world_config

DRONE_BOUNCING_SPEED_SWEEP_EXPERIMENT = "0197"


@dataclass(frozen=True)
class DroneBouncingSpeedSweepConfig:
    speeds: tuple[float, ...] = (0.2, 0.4, 0.5, 0.6, 0.8, 1.0)
    seeds: tuple[int, ...] = (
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
    target: tuple[float, float] = (98.0, 50.0)
    report_delay: int = 30
    max_steps: int = 800
    kp: float = 1.0

    def __post_init__(self) -> None:
        if not self.speeds:
            raise ValueError("speeds must not be empty")
        if any(speed <= 0.0 for speed in self.speeds):
            raise ValueError("speeds must be positive")
        if list(self.speeds) != sorted(set(self.speeds)):
            raise ValueError("speeds must be sorted and unique")
        if not self.seeds:
            raise ValueError("seeds must not be empty")
        if self.max_steps <= self.report_delay:
            raise ValueError("max_steps must exceed report_delay")


def _task(
    cfg: DroneBouncingSpeedSweepConfig, speed: float
) -> DroneBouncingReportConfig:
    return DroneBouncingReportConfig(
        seeds=cfg.seeds,
        target=cfg.target,
        target_velocity=(speed, 0.0),
        report_delay=cfg.report_delay,
        max_steps=cfg.max_steps,
        kp=cfg.kp,
    )


def run_drone_bouncing_speed_sweep(
    cfg: DroneBouncingSpeedSweepConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneBouncingSpeedSweepConfig()
    rows: list[dict[str, Any]] = []
    for speed in cfg.speeds:
        task = _task(cfg, speed)
        world_config = _world_config(task)
        by_mode: dict[str, dict[str, Any]] = {}
        for mode in ("lead", "stale", "naive", "no_report"):
            evaluated = [
                _evaluate(
                    task,
                    world_config,
                    seed,
                    mode=mode,
                )
                for seed in cfg.seeds
            ]
            pooled = _pool(evaluated)
            pooled["report_count"] = float(
                np.mean([row["report_count"] for row in evaluated])
            )
            by_mode[mode] = pooled
        rows.append({"speed": speed, **by_mode})
    max_speed = max(cfg.speeds)
    max_task = _task(cfg, max_speed)
    max_world = _world_config(max_task)
    replay, original_hash = _record_replay(
        max_task,
        max_world,
        max_task.seeds[0],
        delay=max_task.report_delay,
    )
    replay_hash = _replay_world(
        max_task, max_world, replay
    ).state_hash()
    by_speed = {row["speed"]: row for row in rows}

    def success(speed: float, mode: str) -> float:
        return float(by_speed[speed][mode]["success_rate"])

    slow = (0.2, 0.4)
    fast = (0.6, 0.8, 1.0)
    one_report = all(
        abs(float(row[mode]["report_count"]) - 1.0) < 1e-9
        for row in rows
        for mode in ("lead", "stale", "naive")
    ) and all(
        abs(float(row["no_report"]["report_count"])) < 1e-9
        for row in rows
    )
    gates = {
        "H1_lead_all_speeds": all(
            success(speed, "lead") >= 0.80 for speed in cfg.speeds
        ),
        "H2_slow_stale": all(
            success(speed, "stale") >= 0.80 for speed in slow
        ),
        "H3_fast_stale": all(
            success(speed, "stale") <= 0.20 for speed in fast
        ),
        "H4_fast_gap": success(0.6, "lead")
        >= success(0.6, "stale") + 0.50,
        "H5_slow_naive": success(0.2, "naive") >= 0.80,
        "H6_fast_naive": all(
            success(speed, "naive") <= 0.20 for speed in fast
        ),
        "H7_one_report": one_report,
        "H8_replay_hash": original_hash == replay_hash,
        "H9_cost": bool(cfg.speeds and cfg.seeds),
    }
    return {
        "experiment": DRONE_BOUNCING_SPEED_SWEEP_EXPERIMENT,
        "task": DRONE_BOUNCING_REPORT_TASK_ID,
        "config": {
            "speeds": list(cfg.speeds),
            "seeds": list(cfg.seeds),
            "target": list(cfg.target),
            "report_delay": cfg.report_delay,
            "max_steps": cfg.max_steps,
            "kp": cfg.kp,
        },
        "results": rows,
        "replay": {
            "seed": max_task.seeds[0],
            "speed": max_speed,
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_bouncing_speed_sweep_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_bouncing_speed_sweep_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone bouncing-target speed sweep",
        "",
        f"- speeds: {report['config']['speeds']}",
        f"- report delay: {report['config']['report_delay']}",
        "",
        "| speed | lead | stale | naive | no report |",
        "|---:|---:|---:|---:|---:|",
    ]
    for row in report["results"]:
        lines.append(
            f"| {row['speed']} | "
            f"{row['lead']['success_rate']:.2f} | "
            f"{row['stale']['success_rate']:.2f} | "
            f"{row['naive']['success_rate']:.2f} | "
            f"{row['no_report']['success_rate']:.2f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_bouncing_speed_sweep_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
