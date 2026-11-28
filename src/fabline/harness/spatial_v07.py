"""The `factory-v0.7` spatial grammar benchmark.

Two independent tasks share the straight-line base layouts:

- ``path-shift`` (standard): train on straight lines, test on unseen bent and
  wall-gap layouts. The CNN should degrade; the entity MPNN should retain.
- ``merge-topology`` (challenge): train on straight lines, test on unseen
  shared-furnace and shared-assembler merges. Learned models miss the new
  bottleneck; a queueing reference shows the headroom.

The default world and frozen benchmarks are unchanged.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.layout_shift import (
    LayoutShiftConfig,
    run_layout_shift,
)
from fabline.harness.metrics import regression_metrics
from fabline.worlds.factory.generator import SCENARIOS
from fabline.worlds.factory.labels import future_score
from fabline.worlds.factory.state import EntityType, entity_counts
from fabline.worlds.factory.world import FactoryWorld

BENCHMARK_ID = "factory-v0.7"
BENCHMARK_VERSION = "0.7.0"
BENCHMARK_DATE = "2026-11-29"
EXPECTED_TOLERANCE = {"rtol": 0.03, "atol": 0.02}


@dataclass(frozen=True)
class SpatialV07Config:
    path: LayoutShiftConfig = field(
        default_factory=LayoutShiftConfig.spatial_v2_path_formal
    )
    merge: LayoutShiftConfig = field(
        default_factory=LayoutShiftConfig.spatial_v2_merge_formal
    )


def queueing_prediction(
    state: Any,
    config: Any,
    horizon: int,
    normalizer: int,
) -> float:
    """Steady-state throughput reference from entity counts.

    This is a scripted queueing reference, not a learned model. It ignores
    transient buffers and is used only to show that the merge topology is
    solvable.
    """

    counts = entity_counts(state)
    miners = counts[EntityType.MINER]
    furnaces = counts[EntityType.FURNACE]
    assemblers = counts[EntityType.ASSEMBLER]
    if miners == 0 or furnaces == 0:
        return 0.0
    miner_rate = miners / config.miner_ticks_per_ore
    furnace_rate = furnaces / config.furnace_ticks
    if assemblers > 0:
        assembler_rate = assemblers / config.assembler_ticks
        gear_rate = min(
            assembler_rate,
            furnace_rate / config.assembler_ingot_cost,
            miner_rate / config.assembler_ingot_cost,
        )
        score = gear_rate * horizon * config.depot_gear_score
    else:
        ingot_rate = min(miner_rate, furnace_rate)
        score = ingot_rate * horizon * config.depot_ingot_score
    return float(score / max(1, normalizer))


def _collect_queue(
    spec: Any,
    seeds: tuple[int, ...],
    config: LayoutShiftConfig,
) -> tuple[np.ndarray, np.ndarray]:
    factory_config = spec.factory_config()
    labels: list[float] = []
    predictions: list[float] = []
    normalizer = spec.normalizer_value()
    for seed in seeds:
        world = FactoryWorld(factory_config)
        world.reset(seed, SCENARIOS[spec.scenario])
        world.run_ticks(config.task_config.warmup_ticks)
        while (
            world.state.tick + config.task_config.horizon
            <= config.task_config.episode_ticks
        ):
            labels.append(
                future_score(world, config.task_config.horizon)
                / normalizer
            )
            predictions.append(
                queueing_prediction(
                    world.state,
                    factory_config,
                    config.task_config.horizon,
                    normalizer,
                )
            )
            if (
                world.state.tick
                + config.task_config.sample_interval
                + config.task_config.horizon
                > config.task_config.episode_ticks
            ):
                break
            world.run_ticks(config.task_config.sample_interval)
    return (
        np.asarray(labels, dtype=np.float32),
        np.asarray(predictions, dtype=np.float32),
    )


def queue_reference(config: LayoutShiftConfig) -> dict[str, Any]:
    base_labels: list[np.ndarray] = []
    base_predictions: list[np.ndarray] = []
    for spec in config.base_specs:
        labels, predictions = _collect_queue(
            spec, config.test_seeds, config
        )
        base_labels.append(labels)
        base_predictions.append(predictions)
    base_y = np.concatenate(base_labels)
    base_p = np.concatenate(base_predictions)
    shifts: dict[str, Any] = {}
    for shift in config.shifts:
        seeds = tuple(
            range(shift.seed_start, shift.seed_start + shift.count)
        )
        labels, predictions = _collect_queue(
            shift.layout, seeds, config
        )
        metrics = regression_metrics(labels, predictions)
        mean_label = float(np.mean(np.abs(labels)))
        shifts[shift.layout.name] = {
            "metrics": metrics,
            "mean_label": mean_label,
            "relative_mae": float(metrics["mae"]) / max(1e-9, mean_label),
        }
    return {
        "base": {
            "metrics": regression_metrics(base_y, base_p),
        },
        "shifts": shifts,
    }


def _mean_shift_r2(
    report: dict[str, Any],
    model: str,
    shift_names: tuple[str, ...],
) -> float:
    values = [
        float(report["metrics"]["shift"][name][model]["shift"]["r2"])
        for name in shift_names
    ]
    return float(np.mean(values))


def _compact_profile(report: dict[str, Any], model: str) -> dict[str, Any]:
    base = report["metrics"]["base"][model]["test"]
    shifts = {
        name: report["metrics"]["shift"][name][model]["shift"]
        for name in report["metrics"]["shift"]
    }
    return {
        "base": base,
        "shifts": shifts,
        "gates": report["gates"],
        "dataset": report["dataset"],
    }


def run_spatial_v07(
    out_dir: str | Path,
    config: SpatialV07Config | None = None,
) -> dict[str, Any]:
    config = config or SpatialV07Config()
    path_cnn = run_layout_shift(
        replace(
            config.path,
            observation="padded-grid",
            gate_model="cnn",
        )
    )
    path_mpnn = run_layout_shift(
        replace(config.path, observation="entities", gate_model="mpnn")
    )
    path_tab = run_layout_shift(
        replace(config.path, observation="layout-summary", gate_model="")
    )
    merge_cnn = run_layout_shift(
        replace(
            config.merge,
            observation="padded-grid",
            gate_model="cnn",
        )
    )
    merge_mpnn = run_layout_shift(
        replace(config.merge, observation="entities", gate_model="mpnn")
    )
    merge_tab = run_layout_shift(
        replace(config.merge, observation="layout-summary", gate_model="")
    )
    queue = queue_reference(config.merge)

    path_names = tuple(shift.layout.name for shift in config.path.shifts)
    merge_names = tuple(shift.layout.name for shift in config.merge.shifts)
    path_cnn_r2 = _mean_shift_r2(path_cnn, "cnn", path_names)
    path_mpnn_r2 = _mean_shift_r2(path_mpnn, "mpnn", path_names)
    path_tab_r2 = max(
        _mean_shift_r2(path_tab, model, path_names)
        for model in path_tab["metrics"]["base"]
        if model in ("linear", "gbdt", "mlp")
    )
    merge_cnn_r2 = _mean_shift_r2(merge_cnn, "cnn", merge_names)
    merge_mpnn_r2 = _mean_shift_r2(merge_mpnn, "mpnn", merge_names)
    merge_tab_r2 = max(
        _mean_shift_r2(merge_tab, model, merge_names)
        for model in merge_tab["metrics"]["base"]
        if model in ("linear", "gbdt", "mlp")
    )
    path_gates = {
        "H1_base_skill": path_cnn["gates"]["H1_base_skill"],
        "H2_cnn_path_gap": path_cnn["gates"]["H2_ood_gap"],
        "H3_mpnn_retention": path_mpnn_r2 >= 0.90,
        "H4_model_ordering": path_mpnn_r2 >= path_cnn_r2 + 0.10,
        "H5_no_seed_leakage": path_cnn["gates"]["H3_no_seed_leakage"]
        and path_mpnn["gates"]["H3_no_seed_leakage"],
        "H6_metrics_complete": path_cnn["gates"]["H4_metrics_complete"]
        and path_mpnn["gates"]["H4_metrics_complete"],
    }
    queue_max_relative_mae = max(
        float(row["relative_mae"]) for row in queue["shifts"].values()
    )
    best_learned_merge_r2 = max(
        merge_cnn_r2, merge_mpnn_r2, merge_tab_r2
    )
    merge_gates = {
        "H1_base_skill": merge_mpnn["gates"]["H1_base_skill"],
        "H2_topology_gap": merge_mpnn["gates"]["H2_ood_gap"],
        "H3_no_seed_leakage": merge_mpnn["gates"]["H3_no_seed_leakage"],
        "H4_queue_reference": queue_max_relative_mae <= 0.20,
        "H5_metrics_complete": merge_mpnn["gates"]["H4_metrics_complete"],
        "best_learned_shift_r2": best_learned_merge_r2,
        "queue_max_relative_mae": queue_max_relative_mae,
    }
    merge_challenge = best_learned_merge_r2 < 0.50
    path_status = "standard" if all(
        value for key, value in path_gates.items() if key.startswith("H")
    ) else "not frozen"
    result = {
        "benchmark": BENCHMARK_ID,
        "version": BENCHMARK_VERSION,
        "date": BENCHMARK_DATE,
        "status": "frozen"
        if path_status == "standard"
        and merge_gates["H1_base_skill"]
        and merge_gates["H2_topology_gap"]
        and merge_gates["H3_no_seed_leakage"]
        and merge_gates["H4_queue_reference"]
        else "not frozen",
        "tier": "spatial",
        "plan": "spatial-v0.7",
        "tolerance": EXPECTED_TOLERANCE,
        "challenge_tasks": ["merge-topology"] if merge_challenge else [],
        "tasks": {
            "path-shift": {
                "task": "factory.throughput.path-shift.v1",
                "status": path_status,
                "results": {
                    "cnn": _compact_profile(path_cnn, "cnn"),
                    "mpnn": _compact_profile(path_mpnn, "mpnn"),
                    "tabular": {
                        model: _compact_profile(path_tab, model)
                        for model in ("linear", "gbdt", "mlp")
                    },
                },
                "summary": {
                    "cnn_shift_r2": path_cnn_r2,
                    "mpnn_shift_r2": path_mpnn_r2,
                    "best_tabular_shift_r2": path_tab_r2,
                    "cnn_gap": path_cnn["gates"]["primary_gap"],
                },
                "gates": path_gates,
                "challenge": False,
            },
            "merge-topology": {
                "task": "factory.throughput.merge-topology.v1",
                "status": "challenge" if merge_challenge else "standard",
                "results": {
                    "cnn": _compact_profile(merge_cnn, "cnn"),
                    "mpnn": _compact_profile(merge_mpnn, "mpnn"),
                    "tabular": {
                        model: _compact_profile(merge_tab, model)
                        for model in ("linear", "gbdt", "mlp")
                    },
                    "queue_reference": queue,
                },
                "summary": {
                    "cnn_shift_r2": merge_cnn_r2,
                    "mpnn_shift_r2": merge_mpnn_r2,
                    "best_tabular_shift_r2": merge_tab_r2,
                    "mpnn_gap": merge_mpnn["gates"]["primary_gap"],
                    "best_learned_shift_r2": best_learned_merge_r2,
                },
                "gates": merge_gates,
                "challenge": merge_challenge,
            },
        },
    }
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "spatial_v07_results.json").write_text(
        json.dumps(result, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    _write_report(out, result)
    return result


def _write_report(out: Path, result: dict[str, Any]) -> Path:
    path = result["tasks"]["path-shift"]
    merge = result["tasks"]["merge-topology"]
    lines = [
        "# factory-v0.7 spatial grammar",
        "",
        f"- status: {result['status']}",
        f"- challenge tasks: {', '.join(result['challenge_tasks']) or 'none'}",
        "",
        "## Path shift (standard)",
        "",
        "| model | base R² | bend R² | wall R² |",
        "|---|---:|---:|---:|",
    ]
    for model in ("cnn", "mpnn"):
        row = path["results"][model]
        lines.append(
            f"| {model} | {row['base']['r2']:.3f} | "
            f"{row['shifts']['bend-24x20']['r2']:.3f} | "
            f"{row['shifts']['wall-24x20']['r2']:.3f} |"
        )
    lines.extend(
        [
            f"- CNN mean gap: {path['summary']['cnn_gap']:.3f}",
            f"- MPNN mean shift R²: {path['summary']['mpnn_shift_r2']:.3f}",
            "",
            "## Merge topology (challenge)",
            "",
            "| model | base R² | merge furnace R² | merge assembler R² |",
            "|---|---:|---:|---:|",
        ]
    )
    for model in ("cnn", "mpnn"):
        row = merge["results"][model]
        lines.append(
            f"| {model} | {row['base']['r2']:.3f} | "
            f"{row['shifts']['merge-furnace-24x20']['r2']:.3f} | "
            f"{row['shifts']['merge-assembler-24x20']['r2']:.3f} |"
        )
    lines.extend(
        [
            f"- best learned shift R²: "
            f"{merge['summary']['best_learned_shift_r2']:.3f}",
            f"- queue reference max relative MAE: "
            f"{merge['gates']['queue_max_relative_mae']:.3f}",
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
    path_out = out / "spatial_v07_report.md"
    path_out.write_text("\n".join(lines), encoding="utf-8")
    return path_out


def _boolean_gates(gates: dict[str, Any]) -> dict[str, bool]:
    return {
        name: value
        for name, value in gates.items()
        if isinstance(value, bool)
    }


def build_expected_summary(result: dict[str, Any]) -> dict[str, Any]:
    """Machine-independent contract summary.

    Torch CNN/MPNN scores vary across CPU kernels even at a fixed version and
    seed. The check pins the gates, dataset/seed counts, and the deterministic
    queueing reference; the learned scores are recorded in the report and card.
    """

    path = result["tasks"]["path-shift"]
    merge = result["tasks"]["merge-topology"]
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
            "path-shift": {
                "task": path["task"],
                "status": path["status"],
                "challenge": path["challenge"],
                "gates": _boolean_gates(path["gates"]),
                "dataset": path["results"]["cnn"]["dataset"],
            },
            "merge-topology": {
                "task": merge["task"],
                "status": merge["status"],
                "challenge": merge["challenge"],
                "gates": _boolean_gates(merge["gates"]),
                "queue_max_relative_mae": merge["gates"][
                    "queue_max_relative_mae"
                ],
                "dataset": merge["results"]["cnn"]["dataset"],
                "queue_reference": merge["results"]["queue_reference"],
            },
        },
    }
