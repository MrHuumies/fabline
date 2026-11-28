"""The `factory-v0.8` fault-tier benchmark orchestrator.

`factory-v0.8` has two independent tasks:

- stochastic fault detection (standard);
- POMDP preventive maintenance (challenge on the 0101 formal block).

The spatial grammar tier is separate and is not part of this benchmark.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from fabline.harness.pomdp_maintenance import (
    POMDPMaintenanceSuiteConfig,
    run_pomdp_maintenance,
)
from fabline.harness.pomdp_maintenance import (
    build_task_summary as build_pomdp_task_summary,
)
from fabline.harness.stochastic_fault import (
    StochasticFaultConfig,
    run_stochastic_fault,
)

BENCHMARK_ID = "factory-v0.8"
BENCHMARK_VERSION = "0.8.0"
BENCHMARK_DATE = "2026-11-28"

EXPECTED_TOLERANCE = {"rtol": 0.03, "atol": 0.02}


@dataclass(frozen=True)
class FactoryV08Config:
    detection: StochasticFaultConfig = field(
        default_factory=StochasticFaultConfig
    )
    pomdp: POMDPMaintenanceSuiteConfig = field(
        default_factory=POMDPMaintenanceSuiteConfig
    )


def _detection_summary(report: dict[str, Any]) -> dict[str, Any]:
    classification = report["classification"]
    calibration = report["calibration"]
    models: dict[str, Any] = {}
    for name in ("gbdt", "mlp"):
        if name not in classification:
            continue
        models[name] = {
            "test": {
                key: classification[name]["test"][key]
                for key in ("accuracy", "balanced_accuracy", "macro_f1")
            },
            "calibration": {
                key: calibration[name]["test"][key]
                for key in ("brier", "nll", "ece")
            },
        }
    return {
        "task": report["task"],
        "config": report["config"],
        "samples": report["samples"],
        "positive_rate": report["positive_rate"],
        "unique_faults": report["unique_faults"],
        "models": models,
        "gates": report["gates"],
        "challenge": False,
    }


def run_factory_v08(
    out_dir: str | Path,
    config: FactoryV08Config | None = None,
) -> dict[str, Any]:
    config = config or FactoryV08Config()
    detection = run_stochastic_fault(config.detection)
    pomdp = run_pomdp_maintenance(config.pomdp)
    detection_summary = _detection_summary(detection)
    pomdp_summary = build_pomdp_task_summary(pomdp)
    challenge_tasks = []
    if detection_summary["challenge"]:
        challenge_tasks.append("stochastic-fault-detection")
    if pomdp_summary["challenge"]:
        challenge_tasks.append("pomdp-maintenance")
    result = {
        "benchmark": BENCHMARK_ID,
        "version": BENCHMARK_VERSION,
        "date": BENCHMARK_DATE,
        "status": "frozen",
        "tier": "fault",
        "plan": "fault-tier-v0.8",
        "tolerance": EXPECTED_TOLERANCE,
        "challenge_tasks": challenge_tasks,
        "tasks": {
            "stochastic-fault-detection": detection_summary,
            "pomdp-maintenance": pomdp_summary,
        },
    }
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "factory_v08_results.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (out / "detection.json").write_text(
        json.dumps(detection, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    (out / "pomdp.json").write_text(
        json.dumps(pomdp, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    _write_report(out, result)
    return result


def _write_report(out: Path, result: dict[str, Any]) -> Path:
    detection = result["tasks"]["stochastic-fault-detection"]
    pomdp = result["tasks"]["pomdp-maintenance"]
    lines = [
        "# factory-v0.8 fault tier",
        "",
        f"- status: {result['status']}",
        f"- challenge tasks: {', '.join(result['challenge_tasks']) or 'none'}",
        "",
        "## Stochastic fault detection",
        "",
        f"- samples: {detection['samples']}",
        f"- positive rate: {detection['positive_rate']:.3f}",
        f"- unique fault ticks: {detection['unique_faults']}",
        "",
        "| model | balanced accuracy | ECE |",
        "|---|---:|---:|",
    ]
    for name, row in detection["models"].items():
        lines.append(
            f"| {name} | {row['test']['balanced_accuracy']:.3f} | "
            f"{row['calibration']['ece']:.3f} |"
        )
    lines.extend(
        [
            "",
            "## POMDP maintenance",
            "",
            f"- best threshold: {pomdp['comparison']['best_threshold']} "
            f"({pomdp['comparison']['best_threshold_net']:.1f})",
            f"- best candidate: {pomdp['comparison']['best_candidate']} "
            f"({pomdp['comparison']['best_candidate_net']:.1f})",
            f"- control gain: {pomdp['comparison']['control_gain']:.1f}",
            f"- best candidate success: "
            f"{pomdp['comparison']['best_candidate_success']:.2f}",
            f"- oracle gap: {pomdp['comparison']['oracle_gap']:.1f}",
            "",
            "| policy | net | success | faults | repairs |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for name, row in pomdp["results"].items():
        lines.append(
            f"| {name} | {row['mean_net']:.1f} | "
            f"{row['success_rate']:.2f} | {row['mean_faults']:.2f} | "
            f"{row['mean_repairs']:.1f} |"
        )
    lines.extend(
        [
            "",
            "## Gates",
            "",
            "| Task | Gate | Result |",
            "|---|---|---|",
        ]
    )
    for task_name, task in result["tasks"].items():
        for gate, passed in task["gates"].items():
            if isinstance(passed, bool):
                lines.append(
                    f"| {task_name} | {gate} | "
                    f"{'pass' if passed else 'fail'} |"
                )
    lines.append("")
    path = out / "factory_v08_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def build_expected_summary(result: dict[str, Any]) -> dict[str, Any]:
    """Compact, timing-free summary for the freeze check."""

    detection = result["tasks"]["stochastic-fault-detection"]
    pomdp = result["tasks"]["pomdp-maintenance"]
    pomdp_results = {
        name: {
            key: row[key]
            for key in (
                "mean_net",
                "net_ci",
                "mean_raw",
                "success_rate",
                "mean_faults",
                "mean_repairs",
                "mean_inspections",
            )
        }
        for name, row in pomdp["results"].items()
    }
    return {
        "benchmark": result["benchmark"],
        "version": result["version"],
        "status": result["status"],
        "tier": result["tier"],
        "plan": result["plan"],
        "date": result["date"],
        "tolerance": result["tolerance"],
        "challenge_tasks": result["challenge_tasks"],
        "tasks": {
            "stochastic-fault-detection": {
                "task": detection["task"],
                "config": detection["config"],
                "samples": detection["samples"],
                "positive_rate": detection["positive_rate"],
                "unique_faults": detection["unique_faults"],
                "models": detection["models"],
                "gates": detection["gates"],
                "challenge": detection["challenge"],
            },
            "pomdp-maintenance": {
                "task": pomdp["task"],
                "version": pomdp["version"],
                "config": pomdp["config"],
                "selection": pomdp["selection"],
                "calibration": pomdp["calibration"],
                "comparison": pomdp["comparison"],
                "gates": pomdp["gates"],
                "challenge": pomdp["challenge"],
                "results": pomdp_results,
            },
        },
    }
