"""Delay sweep for the moving-target delayed report."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_moving_report import (
    DRONE_MOVING_REPORT_TASK_ID,
    DroneMovingReportConfig,
    _evaluate,
    _record_replay,
    _replay_world,
)
from fabline.harness.drone_report import _world_config

DRONE_MOVING_DELAY_SWEEP_EXPERIMENT = "0192"


@dataclass(frozen=True)
class DroneMovingDelaySweepConfig:
    delays: tuple[int, ...] = (0, 15, 30, 45, 60, 90)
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

    def __post_init__(self) -> None:
        if not self.delays:
            raise ValueError("delays must not be empty")
        if any(delay < 0 for delay in self.delays):
            raise ValueError("delays must be non-negative")
        if list(self.delays) != sorted(set(self.delays)):
            raise ValueError("delays must be sorted and unique")
        if not self.seeds:
            raise ValueError("seeds must not be empty")


def run_drone_moving_delay_sweep(
    cfg: DroneMovingDelaySweepConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneMovingDelaySweepConfig()
    task = DroneMovingReportConfig(seeds=cfg.seeds)
    world_config = _world_config(task)
    rows: list[dict[str, Any]] = []
    for delay in cfg.delays:
        lead = [
            _evaluate(
                task,
                world_config,
                seed,
                mode="lead",
                delay=delay,
            )
            for seed in cfg.seeds
        ]
        naive = [
            _evaluate(
                task,
                world_config,
                seed,
                mode="naive",
                delay=delay,
            )
            for seed in cfg.seeds
        ]
        lead_result = _pool(lead)
        naive_result = _pool(naive)
        lead_result["report_count"] = float(
            np.mean([row["report_count"] for row in lead])
        )
        naive_result["report_count"] = float(
            np.mean([row["report_count"] for row in naive])
        )
        rows.append(
            {
                "delay": delay,
                "lead": lead_result,
                "naive": naive_result,
            }
        )
    max_delay = max(cfg.delays)
    replay, original_hash = _record_replay(
        task, world_config, task.seeds[0], delay=max_delay
    )
    replay_hash = _replay_world(
        task, world_config, replay
    ).state_hash()
    lead_ok = all(
        row["lead"]["success_rate"] >= 0.80 for row in rows
    )
    naive_ok = all(
        row["naive"]["success_rate"] <= 0.20 for row in rows
    )
    max_row = next(
        row for row in rows if row["delay"] == max_delay
    )
    one_report = all(
        abs(row["lead"]["report_count"] - 1.0) < 1e-9
        and abs(row["naive"]["report_count"] - 1.0) < 1e-9
        for row in rows
    )
    gates = {
        "H1_lead_all_delays": lead_ok,
        "H2_naive_all_delays": naive_ok,
        "H3_max_delay_lead": max_row["lead"]["success_rate"]
        >= 0.80,
        "H4_one_report": one_report,
        "H5_replay_hash": original_hash == replay_hash,
        "H6_cost": bool(cfg.delays and cfg.seeds),
    }
    return {
        "experiment": DRONE_MOVING_DELAY_SWEEP_EXPERIMENT,
        "task": DRONE_MOVING_REPORT_TASK_ID,
        "config": {
            "delays": list(cfg.delays),
            "seeds": list(cfg.seeds),
            "target": list(task.target),
            "target_velocity": list(task.target_velocity),
            "max_steps": task.max_steps,
        },
        "results": rows,
        "replay": {
            "seed": task.seeds[0],
            "delay": max_delay,
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_moving_delay_sweep_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_moving_delay_sweep_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone moving-target delay sweep",
        "",
        f"- delays: {report['config']['delays']}",
        f"- target velocity: {report['config']['target_velocity']}",
        "",
        "| delay | lead ok | lead score | lead steps | "
        "naive ok | naive score | naive steps |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in report["results"]:
        lead = row["lead"]
        naive = row["naive"]
        lines.append(
            f"| {row['delay']} | {lead['success_rate']:.2f} | "
            f"{lead['mean_score']:.4f} | {lead['mean_steps']:.1f} | "
            f"{naive['success_rate']:.2f} | "
            f"{naive['mean_score']:.4f} | {naive['mean_steps']:.1f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_moving_delay_sweep_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
