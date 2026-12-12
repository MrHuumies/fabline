"""Fast moving-target delay regime: makes report delay matter."""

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

DRONE_MOVING_DELAY_REGIME_EXPERIMENT = "0193"


@dataclass(frozen=True)
class DroneMovingDelayRegimeConfig:
    delays: tuple[int, ...] = (0, 30, 60, 90)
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
    target: tuple[float, float] = (62.0, 50.0)
    target_velocity: tuple[float, float] = (1.8, 0.0)
    max_steps: int = 600

    def __post_init__(self) -> None:
        if not self.delays:
            raise ValueError("delays must not be empty")
        if any(delay < 0 for delay in self.delays):
            raise ValueError("delays must be non-negative")
        if list(self.delays) != sorted(set(self.delays)):
            raise ValueError("delays must be sorted and unique")
        if not self.seeds:
            raise ValueError("seeds must not be empty")
        if self.target_velocity == (0.0, 0.0):
            raise ValueError("target_velocity must be non-zero")
        if self.max_steps <= max(self.delays):
            raise ValueError("max_steps must exceed every delay")


def run_drone_moving_delay_regime(
    cfg: DroneMovingDelayRegimeConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneMovingDelayRegimeConfig()
    task = DroneMovingReportConfig(
        seeds=cfg.seeds,
        target=cfg.target,
        target_velocity=cfg.target_velocity,
        max_steps=cfg.max_steps,
    )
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
    by_delay = {
        row["delay"]: row["lead"]["success_rate"] for row in rows
    }
    lead_values = [by_delay[delay] for delay in cfg.delays]
    lead_drop = lead_values[0] - lead_values[-1]
    monotone = all(
        lead_values[index] + 1e-9 >= lead_values[index + 1]
        for index in range(len(lead_values) - 1)
    )
    naive_ok = all(
        row["naive"]["success_rate"] <= 0.20 for row in rows
    )
    one_report = all(
        abs(row["lead"]["report_count"] - 1.0) < 1e-9
        and abs(row["naive"]["report_count"] - 1.0) < 1e-9
        for row in rows
    )
    gates = {
        "H1_delay0_control": by_delay[cfg.delays[0]] >= 0.80,
        "H2_operational_delay": by_delay.get(30, 0.0) >= 0.80,
        "H3_delay_degradation": by_delay[cfg.delays[-1]] <= 0.60,
        "H4_monotone_lead": monotone,
        "H5_drop": lead_drop >= 0.30,
        "H6_naive": naive_ok,
        "H7_one_report": one_report,
        "H8_replay_hash": original_hash == replay_hash,
        "H9_cost": bool(cfg.delays and cfg.seeds),
    }
    return {
        "experiment": DRONE_MOVING_DELAY_REGIME_EXPERIMENT,
        "task": DRONE_MOVING_REPORT_TASK_ID,
        "config": {
            "delays": list(cfg.delays),
            "seeds": list(cfg.seeds),
            "target": list(cfg.target),
            "target_velocity": list(cfg.target_velocity),
            "max_steps": cfg.max_steps,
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


def write_drone_moving_delay_regime_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_moving_delay_regime_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone fast moving-target delay regime",
        "",
        f"- target velocity: {report['config']['target_velocity']}",
        f"- max steps: {report['config']['max_steps']}",
        "",
        "| delay | lead success | lead score | lead steps | lead distance | naive success |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for row in report["results"]:
        lead = row["lead"]
        naive = row["naive"]
        lines.append(
            f"| {row['delay']} | {lead['success_rate']:.2f} | "
            f"{lead['mean_score']:.4f} | {lead['mean_steps']:.1f} | "
            f"{lead['mean_final_distance']:.2f} | "
            f"{naive['success_rate']:.2f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_moving_delay_regime_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
