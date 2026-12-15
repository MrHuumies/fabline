"""Dense-speed training preset for the learned bouncing-target receiver."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from fabline.harness.drone_bouncing_multispeed_bc import (
    DroneBouncingMultiSpeedBCConfig,
    run_drone_bouncing_multispeed_bc,
)

DRONE_BOUNCING_DENSE_EXPERIMENT = "0200"


@dataclass(frozen=True)
class DroneBouncingDenseBCConfig(DroneBouncingMultiSpeedBCConfig):
    train_speeds: tuple[float, ...] = (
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
    eval_speeds: tuple[float, ...] = (
        0.2,
        0.25,
        0.3,
        0.35,
        0.4,
        0.45,
        0.5,
        0.55,
        0.6,
        0.65,
        0.7,
        0.75,
        0.8,
        0.85,
        0.9,
        0.95,
        1.0,
    )
    episodes_per_speed: int = 10
    dagger_episodes_per_speed: int = 10
    eval_seeds: tuple[int, ...] = (
        140150,
        140151,
        140152,
        140153,
        140154,
        140155,
        140156,
        140157,
        140158,
        140159,
        140160,
        140161,
        140162,
        140163,
        140164,
        140165,
        140166,
        140167,
        140168,
        140169,
    )


def run_drone_bouncing_dense_bc(
    cfg: DroneBouncingDenseBCConfig | None = None,
) -> dict[str, Any]:
    return run_drone_bouncing_multispeed_bc(
        cfg or DroneBouncingDenseBCConfig(),
        experiment=DRONE_BOUNCING_DENSE_EXPERIMENT,
    )


def write_drone_bouncing_dense_bc_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_bouncing_dense_bc_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone dense-speed learned bouncing receiver",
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
    path = out / "drone_bouncing_dense_bc_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
