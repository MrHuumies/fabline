"""Queue-aware merge composition experiment.

Train on straight layouts plus one merge; test on a held-out merge. The method
question is whether an explicit bottleneck/queue feature can generalize when
grid and graph models cannot. This is a method experiment, not a frozen
benchmark.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, cast

import numpy as np
from sklearn.linear_model import LinearRegression

from fabline.harness.baselines import evaluate_baselines
from fabline.harness.layout_shift import (
    LayoutShiftConfig,
    LayoutSpec,
    ShiftSpec,
    run_layout_shift,
)
from fabline.harness.metrics import regression_metrics
from fabline.harness.spatial_v07 import queueing_prediction
from fabline.obs.layout import LayoutSummaryObservation
from fabline.tasks.throughput import ThroughputConfig
from fabline.worlds.factory.generator import SCENARIOS
from fabline.worlds.factory.labels import future_score
from fabline.worlds.factory.state import EntityType, entity_counts
from fabline.worlds.factory.world import FactoryWorld

MERGE_COMPOSITION_TASK_ID = "factory.throughput.merge-composition.v1"

EXTRA_FEATURES = (
    "miner_count_norm",
    "furnace_count_norm",
    "assembler_count_norm",
    "miner_per_furnace",
    "miner_per_assembler",
    "furnace_per_assembler",
    "queue_score_norm",
)


@dataclass(frozen=True)
class MergeCompositionConfig:
    train_seeds: tuple[int, ...] = tuple(range(800_000, 800_016))
    val_seeds: tuple[int, ...] = tuple(range(800_016, 800_022))
    test_seeds: tuple[int, ...] = tuple(range(800_022, 800_028))
    heldout_seed_start: int = 820_000
    heldout_count: int = 10
    task_config: ThroughputConfig = field(
        default_factory=lambda: ThroughputConfig(
            horizon=100,
            warmup_ticks=200,
            episode_ticks=500,
            sample_interval=10,
        )
    )
    cnn_epochs: int = 50
    cnn_hidden: int = 32

    def __post_init__(self) -> None:
        if not self.train_seeds or not self.val_seeds or not self.test_seeds:
            raise ValueError("seeds must not be empty")
        if self.heldout_count <= 0:
            raise ValueError("heldout_count must be positive")
        if self.cnn_epochs <= 0 or self.cnn_hidden <= 0:
            raise ValueError("model budget must be positive")


def _base_specs() -> tuple[LayoutSpec, ...]:
    return LayoutShiftConfig.spatial_v2().base_specs


def _merge_train_spec() -> LayoutSpec:
    return LayoutSpec(
        name="merge-assembler-train",
        width=24,
        height=20,
        scenario="merge_gear",
        rock_density=0.04,
        ore_patches=2,
        entity_budget=64,
        normalizer=2,
    )


def _merge_test_spec() -> LayoutSpec:
    return LayoutSpec(
        name="merge-furnace-test",
        width=24,
        height=20,
        scenario="merge_furnace_gear",
        rock_density=0.04,
        ore_patches=2,
        entity_budget=64,
        normalizer=2,
    )


def collect_features(
    spec: LayoutSpec,
    seeds: tuple[int, ...],
    task_config: ThroughputConfig,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return full topology features, the queue feature, and labels."""

    factory_config = spec.factory_config()
    adapter = LayoutSummaryObservation(
        factory_config, line_count=spec.line_count()
    )
    full: list[np.ndarray] = []
    queue: list[float] = []
    labels: list[float] = []
    normalizer = spec.normalizer_value()
    for seed in seeds:
        world = FactoryWorld(factory_config)
        world.reset(seed, SCENARIOS[spec.scenario])
        world.run_ticks(task_config.warmup_ticks)
        while (
            world.state.tick + task_config.horizon
            <= task_config.episode_ticks
        ):
            counts = entity_counts(world.state)
            miners = counts[EntityType.MINER]
            furnaces = counts[EntityType.FURNACE]
            assemblers = counts[EntityType.ASSEMBLER]
            q = queueing_prediction(
                world.state,
                factory_config,
                task_config.horizon,
                normalizer,
            )
            extra = np.asarray(
                (
                    miners / 4.0,
                    furnaces / 4.0,
                    assemblers / 4.0,
                    miners / max(1, furnaces),
                    miners / max(1, assemblers),
                    furnaces / max(1, assemblers),
                    q / 100.0,
                ),
                dtype=np.float32,
            )
            full.append(
                np.concatenate(
                    [adapter.observe(world.state), extra]
                ).astype(np.float32)
            )
            queue.append(q)
            labels.append(
                float(future_score(world, task_config.horizon)) / normalizer
            )
            if (
                world.state.tick
                + task_config.sample_interval
                + task_config.horizon
                > task_config.episode_ticks
            ):
                break
            world.run_ticks(task_config.sample_interval)
    return (
        np.stack(full),
        np.asarray(queue, dtype=np.float32),
        np.asarray(labels, dtype=np.float32),
    )


def _queue_linear_metrics(
    train_q: np.ndarray,
    train_y: np.ndarray,
    test_q: np.ndarray,
    test_y: np.ndarray,
) -> tuple[dict[str, float], float]:
    model = LinearRegression().fit(
        np.asarray(train_q, dtype=np.float64).reshape(-1, 1),
        np.asarray(train_y, dtype=np.float64),
    )
    predictions = model.predict(
        np.asarray(test_q, dtype=np.float64).reshape(-1, 1)
    )
    metrics = regression_metrics(test_y, predictions)
    relative_mae = float(metrics["mae"]) / max(
        1e-9, float(np.mean(np.abs(test_y)))
    )
    return {name: float(value) for name, value in metrics.items()}, relative_mae


def _profile_metrics(
    report: dict[str, Any],
    model: str,
    shift_name: str,
) -> dict[str, float]:
    shift = report["metrics"]["shift"][shift_name][model]["shift"]
    return {name: float(value) for name, value in shift.items()}


def _relative_mae(metrics: dict[str, float], labels: np.ndarray) -> float:
    return float(metrics["mae"]) / max(
        1e-9, float(np.mean(np.abs(labels)))
    )


def run_merge_composition(
    config: MergeCompositionConfig | None = None,
) -> dict[str, Any]:
    config = config or MergeCompositionConfig()
    base_specs = _base_specs()
    merge_train = _merge_train_spec()
    merge_test = _merge_test_spec()
    train_parts = [
        collect_features(spec, config.train_seeds, config.task_config)
        for spec in (*base_specs, merge_train)
    ]
    val_parts = [
        collect_features(spec, config.val_seeds, config.task_config)
        for spec in (*base_specs, merge_train)
    ]
    test_parts = [
        collect_features(spec, config.test_seeds, config.task_config)
        for spec in (*base_specs, merge_train)
    ]
    heldout_seeds = tuple(
        range(
            config.heldout_seed_start,
            config.heldout_seed_start + config.heldout_count,
        )
    )
    heldout = collect_features(
        merge_test, heldout_seeds, config.task_config
    )

    def concatenate(parts: Sequence[tuple[np.ndarray, ...]], index: int) -> np.ndarray:
        return np.concatenate([part[index] for part in parts], axis=0)

    train_x = concatenate(train_parts, 0)
    train_q = concatenate(train_parts, 1)
    train_y = concatenate(train_parts, 2)
    val_x = concatenate(val_parts, 0)
    val_y = concatenate(val_parts, 2)
    test_x = concatenate(test_parts, 0)
    test_y = concatenate(test_parts, 2)
    held_x, held_q, held_y = heldout

    base_adapter = LayoutSummaryObservation(
        base_specs[0].factory_config(),
        line_count=base_specs[0].line_count(),
    )
    feature_names = tuple(
        [*(base_adapter.spec.feature_names or ()), *EXTRA_FEATURES]
    )
    full = evaluate_baselines(
        train_x,
        train_y,
        val_x,
        val_y,
        test_x,
        test_y,
        feature_names,
        include_models=True,
        X_extra=held_x,
        y_extra=held_y,
    )
    test_q = concatenate(test_parts, 1)
    queue_base, queue_base_rel = _queue_linear_metrics(
        train_q, train_y, test_q, test_y
    )
    queue_heldout, queue_heldout_rel = _queue_linear_metrics(
        train_q, train_y, held_q, held_y
    )

    shift_config = LayoutShiftConfig(
        base_specs=(*base_specs, merge_train),
        shifts=(
            ShiftSpec(
                merge_test,
                seed_start=config.heldout_seed_start,
                count=config.heldout_count,
            ),
        ),
        train_seeds=config.train_seeds,
        val_seeds=config.val_seeds,
        test_seeds=config.test_seeds,
        task_config=config.task_config,
        observation="entities",
        normalize_target=True,
        target_name="score_per_miner",
        primary_shifts=(merge_test.name,),
        gate_model="mpnn",
        cnn_epochs=config.cnn_epochs,
        cnn_hidden=config.cnn_hidden,
    )
    mpnn_report = run_layout_shift(shift_config)
    cnn_report = run_layout_shift(
        replace(
            shift_config,
            observation="padded-grid",
            gate_model="cnn",
        )
    )
    mpnn = _profile_metrics(mpnn_report, "mpnn", merge_test.name)
    cnn = _profile_metrics(cnn_report, "cnn", merge_test.name)
    mpnn_rel = _relative_mae(mpnn, held_y)
    cnn_rel = _relative_mae(cnn, held_y)
    # The raw queue reference is the held-out queue feature itself.
    queue_ref_metrics = regression_metrics(held_y, held_q)
    queue_ref_rel = _relative_mae(queue_ref_metrics, held_y)

    best_base = max(
        float(cast(dict[str, Any], row["test"])["r2"])
        for row in full.values()
        if isinstance(row.get("test"), dict)
    )
    best_shift_rel = min(mpnn_rel, cnn_rel)
    base_seed_set = set(config.train_seeds) | set(config.val_seeds) | set(
        config.test_seeds
    )
    heldout_seed_set = set(heldout_seeds)
    gates = {
        "H1_base_skill": best_base >= 0.20,
        "H2_queue_linear_relative_mae": queue_heldout_rel <= 0.20,
        "H3_model_ordering": queue_heldout_rel <= 0.50 * best_shift_rel,
        "H4_no_seed_leakage": base_seed_set.isdisjoint(heldout_seed_set),
        "H5_metrics_complete": bool(full) and bool(mpnn) and bool(cnn),
    }
    result = {
        "task": MERGE_COMPOSITION_TASK_ID,
        "config": {
            "train_seeds": list(config.train_seeds),
            "val_seeds": list(config.val_seeds),
            "test_seeds": list(config.test_seeds),
            "heldout_seed_start": config.heldout_seed_start,
            "heldout_count": config.heldout_count,
            "train_layouts": [
                spec.name for spec in (*base_specs, merge_train)
            ],
            "heldout_layout": merge_test.name,
            "task": {
                "horizon": config.task_config.horizon,
                "warmup_ticks": config.task_config.warmup_ticks,
                "episode_ticks": config.task_config.episode_ticks,
                "sample_interval": config.task_config.sample_interval,
            },
        },
        "results": {
            "queue_linear": {
                "base": queue_base,
                "base_relative_mae": queue_base_rel,
                "heldout": queue_heldout,
                "heldout_relative_mae": queue_heldout_rel,
            },
            "queue_reference": {
                "heldout": queue_ref_metrics,
                "heldout_relative_mae": queue_ref_rel,
            },
            "tabular": full,
            "mpnn": {
                "heldout": mpnn,
                "heldout_relative_mae": mpnn_rel,
            },
            "cnn": {
                "heldout": cnn,
                "heldout_relative_mae": cnn_rel,
            },
        },
        "gates": gates,
        "hidden_label_mean": float(np.mean(held_y)),
        "hidden_label_std": float(np.std(held_y)),
    }
    return result


def write_merge_composition_report(
    out: str | Path,
    result: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "merge_composition_results.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Queue-aware merge composition",
        "",
        f"- train: {', '.join(result['config']['train_layouts'])}",
        f"- held out: {result['config']['heldout_layout']}",
        f"- held-out label mean/std: {result['hidden_label_mean']:.2f} / "
        f"{result['hidden_label_std']:.2f}",
        "",
        "| model | base R² | held-out R² | held-out MAE | relative MAE |",
        "|---|---:|---:|---:|---:|",
    ]
    for name in ("queue_linear", "mpnn", "cnn"):
        row = result["results"][name]
        base = row.get("base", {})
        heldout = row["heldout"]
        lines.append(
            f"| {name} | {base.get('r2', float('nan')):.3f} | "
            f"{heldout['r2']:.3f} | {heldout['mae']:.3f} | "
            f"{row['heldout_relative_mae']:.3f} |"
        )
    lines.extend(
        [
            "",
            f"- raw queue reference relative MAE: "
            f"{result['results']['queue_reference']['heldout_relative_mae']:.3f}",
            "",
            "## Gates",
            "",
            "| Gate | Result |",
            "|---|---|",
        ]
    )
    for name, passed in result["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "merge_composition_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def build_expected_summary(result: dict[str, Any]) -> dict[str, Any]:
    """Machine-independent expected summary.

    The queue-linear calibration and queue reference are deterministic. The
    CNN/MPNN diagnostics are Torch CPU-sensitive, so their scores are recorded
    in the report but not compared by the expected-summary check.
    """

    return {
        "benchmark": "factory-v0.9",
        "version": "0.9.0",
        "status": "frozen",
        "tier": "spatial-composition",
        "plan": "merge-composition-v0.9",
        "date": "2026-11-29",
        "tolerance": {"rtol": 0.03, "atol": 0.02},
        "challenge_diagnostics": ["cnn", "mpnn"],
        "task": {
            "task": result["task"],
            "config": result["config"],
            "gates": {
                name: value
                for name, value in result["gates"].items()
                if isinstance(value, bool)
            },
            "queue_linear": result["results"]["queue_linear"],
            "queue_reference": result["results"]["queue_reference"],
            "hidden_label_mean": result["hidden_label_mean"],
            "hidden_label_std": result["hidden_label_std"],
        },
    }
