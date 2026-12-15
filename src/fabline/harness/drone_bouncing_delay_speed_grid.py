"""Delay x speed grid for the bouncing-target delayed report."""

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

DRONE_BOUNCING_DELAY_SPEED_EXPERIMENT = "0201"


@dataclass(frozen=True)
class DroneBouncingDelaySpeedGridConfig:
    speeds: tuple[float, ...] = (0.2, 0.4, 0.6, 0.8, 1.0)
    delays: tuple[int, ...] = (0, 15, 30, 45, 60)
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
    max_steps: int = 800
    kp: float = 1.0

    def __post_init__(self) -> None:
        if not self.speeds:
            raise ValueError("speeds must not be empty")
        if any(speed <= 0.0 for speed in self.speeds):
            raise ValueError("speeds must be positive")
        if list(self.speeds) != sorted(set(self.speeds)):
            raise ValueError("speeds must be sorted and unique")
        if not self.delays:
            raise ValueError("delays must not be empty")
        if any(delay < 0 for delay in self.delays):
            raise ValueError("delays must be non-negative")
        if list(self.delays) != sorted(set(self.delays)):
            raise ValueError("delays must be sorted and unique")
        if max(self.delays) >= self.max_steps:
            raise ValueError("max_steps must exceed every delay")
        if not self.seeds:
            raise ValueError("seeds must not be empty")


def _task(
    cfg: DroneBouncingDelaySpeedGridConfig, speed: float
) -> DroneBouncingReportConfig:
    return DroneBouncingReportConfig(
        seeds=cfg.seeds,
        target=cfg.target,
        target_velocity=(speed, 0.0),
        max_steps=cfg.max_steps,
        kp=cfg.kp,
    )


def run_drone_bouncing_delay_speed_grid(
    cfg: DroneBouncingDelaySpeedGridConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneBouncingDelaySpeedGridConfig()
    cells: list[dict[str, Any]] = []
    for speed in cfg.speeds:
        task = _task(cfg, speed)
        world_config = _world_config(task)
        for delay in cfg.delays:
            cell: dict[str, Any] = {"speed": speed, "delay": delay}
            for mode in ("lead", "stale", "naive"):
                evaluated = [
                    _evaluate(
                        task,
                        world_config,
                        seed,
                        mode=mode,
                        delay=delay,
                    )
                    for seed in task.seeds
                ]
                pooled = _pool(evaluated)
                pooled["report_count"] = float(
                    np.mean(
                        [row["report_count"] for row in evaluated]
                    )
                )
                cell[mode] = pooled
            cells.append(cell)
    by_cell = {
        (cell["speed"], cell["delay"]): cell for cell in cells
    }
    max_speed = max(cfg.speeds)
    max_delay = max(cfg.delays)
    replay_task = _task(cfg, max_speed)
    replay_world = _world_config(replay_task)
    replay, original_hash = _record_replay(
        replay_task,
        replay_world,
        replay_task.seeds[0],
        delay=max_delay,
    )
    replay_hash = _replay_world(
        replay_task, replay_world, replay
    ).state_hash()

    def success(speed: float, delay: int, mode: str) -> float:
        return float(by_cell[(speed, delay)][mode]["success_rate"])

    slow_speeds = (0.2, 0.4)
    fast_speeds = (0.6, 0.8, 1.0)
    one_report = all(
        abs(float(cell[mode]["report_count"]) - 1.0) < 1e-9
        for cell in cells
        for mode in ("lead", "stale", "naive")
    )
    gates = {
        "H1_lead_all_cells": all(
            success(speed, delay, "lead") >= 0.80
            for speed in cfg.speeds
            for delay in cfg.delays
        ),
        "H2_slow_stale": all(
            success(speed, delay, "stale") >= 0.80
            for speed in slow_speeds
            for delay in cfg.delays
        ),
        "H3_fast_stale": all(
            success(speed, delay, "stale") <= 0.20
            for speed in fast_speeds
            for delay in cfg.delays
        ),
        "H4_slow_naive_delay0": success(0.2, 0, "naive")
        >= 0.999,
        "H5_fast_naive": all(
            success(speed, delay, "naive") <= 0.20
            for speed in fast_speeds
            for delay in cfg.delays
        ),
        "H6_boundary_cell": success(1.0, 60, "lead") >= 0.80,
        "H7_one_report": one_report,
        "H8_replay_hash": original_hash == replay_hash,
        "H9_cost": bool(cfg.speeds and cfg.delays and cfg.seeds),
    }
    return {
        "experiment": DRONE_BOUNCING_DELAY_SPEED_EXPERIMENT,
        "task": DRONE_BOUNCING_REPORT_TASK_ID,
        "config": {
            "speeds": list(cfg.speeds),
            "delays": list(cfg.delays),
            "seeds": list(cfg.seeds),
            "target": list(cfg.target),
            "max_steps": cfg.max_steps,
            "kp": cfg.kp,
        },
        "results": cells,
        "replay": {
            "seed": replay_task.seeds[0],
            "speed": max_speed,
            "delay": max_delay,
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_bouncing_delay_speed_grid_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_bouncing_delay_speed_grid_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone bouncing-target delay x speed grid",
        "",
        f"- speeds: {report['config']['speeds']}",
        f"- delays: {report['config']['delays']}",
        "",
        "| speed | delay | lead | stale | naive |",
        "|---:|---:|---:|---:|---:|",
    ]
    for cell in report["results"]:
        lines.append(
            f"| {cell['speed']} | {cell['delay']} | "
            f"{cell['lead']['success_rate']:.2f} | "
            f"{cell['stale']['success_rate']:.2f} | "
            f"{cell['naive']['success_rate']:.2f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_bouncing_delay_speed_grid_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
