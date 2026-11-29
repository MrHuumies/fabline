"""Generic bottleneck learning on a merge family.

Train on straight layouts plus two merge ratios; test on a held-out ratio. The
generic models receive raw entity/graph counts and buffers, not the analytic
queueing formula. This is a method experiment, not a frozen benchmark.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, cast

import numpy as np

from fabline.harness.baselines import evaluate_baselines
from fabline.harness.layout_shift import LayoutShiftConfig, LayoutSpec
from fabline.harness.merge_composition import (
    _queue_linear_metrics,
    collect_features,
)
from fabline.harness.metrics import regression_metrics
from fabline.harness.models import (
    CountMPNNRegressor,
    MPNNRegressor,
    TorchTrainConfig,
    torch_available,
)
from fabline.obs.entities import EntitiesObservation
from fabline.obs.layout import LayoutSummaryObservation
from fabline.tasks.throughput import ThroughputConfig
from fabline.worlds.factory.generator import SCENARIOS
from fabline.worlds.factory.labels import future_score
from fabline.worlds.factory.state import EntityType, entity_counts
from fabline.worlds.factory.world import FactoryWorld

MERGE_FAMILY_TASK_ID = "factory.throughput.merge-family.v1"

GLOBAL_FEATURES = (
    "miner_norm",
    "furnace_norm",
    "assembler_norm",
    "depot_norm",
    "belt_norm",
    "entity_norm",
    "input_norm",
    "output_norm",
    "blocked_norm",
    "edge_norm",
    "miner_per_furnace",
    "miner_per_assembler",
)


@dataclass(frozen=True)
class MergeFamilyConfig:
    train_seeds: tuple[int, ...] = tuple(range(1_000_000, 1_000_016))
    val_seeds: tuple[int, ...] = tuple(range(1_000_016, 1_000_022))
    test_seeds: tuple[int, ...] = tuple(range(1_000_022, 1_000_028))
    assembler_seed_start: int = 1_010_000
    furnace3_seed_start: int = 1_020_000
    heldout_seed_start: int = 1_030_000
    merge_count: int = 10
    task_config: ThroughputConfig = field(
        default_factory=lambda: ThroughputConfig(
            horizon=100,
            warmup_ticks=200,
            episode_ticks=500,
            sample_interval=10,
        )
    )
    epochs: int = 50
    hidden: int = 32

    def __post_init__(self) -> None:
        if not self.train_seeds or not self.val_seeds or not self.test_seeds:
            raise ValueError("seeds must not be empty")
        if self.merge_count <= 0:
            raise ValueError("merge_count must be positive")
        if self.epochs <= 0 or self.hidden <= 0:
            raise ValueError("model budget must be positive")


def _base_specs() -> tuple[LayoutSpec, ...]:
    return LayoutShiftConfig.spatial_v2().base_specs


def _merge_specs() -> tuple[LayoutSpec, LayoutSpec, LayoutSpec]:
    assembler = LayoutSpec(
        name="merge-assembler-train",
        width=24,
        height=20,
        scenario="merge_gear",
        rock_density=0.04,
        ore_patches=2,
        entity_budget=64,
        normalizer=2,
    )
    furnace3 = LayoutSpec(
        name="merge-furnace3-train",
        width=24,
        height=20,
        scenario="merge_furnace3_gear",
        rock_density=0.04,
        ore_patches=2,
        entity_budget=64,
        normalizer=3,
    )
    furnace2 = LayoutSpec(
        name="merge-furnace2-test",
        width=24,
        height=20,
        scenario="merge_furnace_gear",
        rock_density=0.04,
        ore_patches=2,
        entity_budget=64,
        normalizer=2,
    )
    return assembler, furnace3, furnace2


def _global_features(state: Any) -> np.ndarray:
    counts = entity_counts(state)
    entities = list(state.entities.values())
    total_input = sum(entity.total_input() for entity in entities)
    total_output = sum(entity.total_output() for entity in entities)
    blocked = sum(entity.blocked_ticks for entity in entities)
    edges = 0
    for entity in entities:
        dx, dy = entity.direction.delta
        if (entity.x + dx, entity.y + dy) in state.occupancy:
            edges += 1
    miners = counts[EntityType.MINER]
    furnaces = counts[EntityType.FURNACE]
    assemblers = counts[EntityType.ASSEMBLER]
    return np.asarray(
        (
            miners / 4.0,
            furnaces / 4.0,
            assemblers / 4.0,
            counts[EntityType.DEPOT] / 4.0,
            counts[EntityType.BELT] / 8.0,
            len(entities) / 32.0,
            total_input / 32.0,
            total_output / 32.0,
            blocked / 100.0,
            edges / 32.0,
            miners / max(1, furnaces),
            miners / max(1, assemblers),
        ),
        dtype=np.float32,
    )


def collect_graph(
    spec: LayoutSpec,
    seeds: tuple[int, ...],
    task_config: ThroughputConfig,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    factory_config = spec.factory_config()
    graph_adapter = EntitiesObservation(factory_config)
    features: list[np.ndarray] = []
    masks: list[np.ndarray] = []
    adjacency: list[np.ndarray] = []
    globals_: list[np.ndarray] = []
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
            graph = graph_adapter.observe(world.state)
            features.append(graph.entity_features)
            masks.append(graph.entity_mask)
            adjacency.append(graph.adjacency)
            globals_.append(_global_features(world.state))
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
        np.stack(features),
        np.stack(masks),
        np.stack(adjacency),
        np.stack(globals_),
        np.asarray(labels, dtype=np.float32),
    )


def collect_tabular(
    spec: LayoutSpec,
    seeds: tuple[int, ...],
    task_config: ThroughputConfig,
) -> tuple[np.ndarray, np.ndarray]:
    factory_config = spec.factory_config()
    adapter = LayoutSummaryObservation(
        factory_config, line_count=spec.line_count()
    )
    rows: list[np.ndarray] = []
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
            rows.append(
                np.concatenate(
                    [adapter.observe(world.state), _global_features(world.state)]
                ).astype(np.float32)
            )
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
    return np.stack(rows), np.asarray(labels, dtype=np.float32)


def _cat(parts: Sequence[tuple[np.ndarray, ...]], index: int) -> np.ndarray:
    return np.concatenate([part[index] for part in parts], axis=0)


def _relative_mae(metrics: dict[str, float], labels: np.ndarray) -> float:
    return float(metrics["mae"]) / max(
        1e-9, float(np.mean(np.abs(labels)))
    )


def run_merge_family(
    config: MergeFamilyConfig | None = None,
) -> dict[str, Any]:
    if not torch_available():
        raise RuntimeError(
            "merge-family generic models require the optional Torch dependency"
        )
    config = config or MergeFamilyConfig()
    base_specs = _base_specs()
    assembler, furnace3, furnace2 = _merge_specs()
    train_base = [
        collect_graph(spec, config.train_seeds, config.task_config)
        for spec in base_specs
    ]
    train_assembler = collect_graph(
        assembler,
        tuple(
            range(
                config.assembler_seed_start,
                config.assembler_seed_start + config.merge_count,
            )
        ),
        config.task_config,
    )
    train_furnace3 = collect_graph(
        furnace3,
        tuple(
            range(
                config.furnace3_seed_start,
                config.furnace3_seed_start + config.merge_count,
            )
        ),
        config.task_config,
    )
    train = [*train_base, train_assembler, train_furnace3]
    test_parts = [
        collect_graph(spec, config.test_seeds, config.task_config)
        for spec in (*base_specs, assembler, furnace3)
    ]
    heldout = collect_graph(
        furnace2,
        tuple(
            range(
                config.heldout_seed_start,
                config.heldout_seed_start + config.merge_count,
            )
        ),
        config.task_config,
    )

    train_x = _cat(train, 0)
    train_mask = _cat(train, 1)
    train_adj = _cat(train, 2)
    train_global = _cat(train, 3)
    train_y = _cat(train, 4)
    test_x = _cat(test_parts, 0)
    test_mask = _cat(test_parts, 1)
    test_adj = _cat(test_parts, 2)
    test_global = _cat(test_parts, 3)
    test_y = _cat(test_parts, 4)
    held_x, held_mask, held_adj, held_global, held_y = heldout

    count_model = CountMPNNRegressor(
        TorchTrainConfig(epochs=config.epochs, hidden=config.hidden)
    ).fit(train_x, train_mask, train_adj, train_global, train_y)
    count_base = regression_metrics(
        test_y,
        count_model.predict(test_x, test_mask, test_adj, test_global),
    )
    count_heldout = regression_metrics(
        held_y,
        count_model.predict(held_x, held_mask, held_adj, held_global),
    )
    count_rel = _relative_mae(count_heldout, held_y)

    mean_model = MPNNRegressor(
        TorchTrainConfig(epochs=config.epochs, hidden=config.hidden)
    ).fit(train_x, train_mask, train_adj, train_y)
    mean_base = regression_metrics(
        test_y, mean_model.predict(test_x, test_mask, test_adj)
    )
    mean_heldout = regression_metrics(
        held_y, mean_model.predict(held_x, held_mask, held_adj)
    )
    mean_rel = _relative_mae(mean_heldout, held_y)

    tabular_train = [
        collect_tabular(spec, config.train_seeds, config.task_config)
        for spec in base_specs
    ]
    tabular_train.append(
        collect_tabular(
            assembler,
            tuple(
                range(
                    config.assembler_seed_start,
                    config.assembler_seed_start + config.merge_count,
                )
            ),
            config.task_config,
        )
    )
    tabular_train.append(
        collect_tabular(
            furnace3,
            tuple(
                range(
                    config.furnace3_seed_start,
                    config.furnace3_seed_start + config.merge_count,
                )
            ),
            config.task_config,
        )
    )
    tabular_val = [
        collect_tabular(spec, config.val_seeds, config.task_config)
        for spec in (*base_specs, assembler, furnace3)
    ]
    tabular_test = [
        collect_tabular(spec, config.test_seeds, config.task_config)
        for spec in (*base_specs, assembler, furnace3)
    ]
    tabular_held = collect_tabular(
        furnace2,
        tuple(
            range(
                config.heldout_seed_start,
                config.heldout_seed_start + config.merge_count,
            )
        ),
        config.task_config,
    )

    def cat2(parts: Sequence[tuple[np.ndarray, np.ndarray]], index: int) -> np.ndarray:
        return np.concatenate([part[index] for part in parts], axis=0)

    tab_x = cat2(tabular_train, 0)
    tab_y = cat2(tabular_train, 1)
    tab_val_x = cat2(tabular_val, 0)
    tab_val_y = cat2(tabular_val, 1)
    tab_test_x = cat2(tabular_test, 0)
    tab_test_y = cat2(tabular_test, 1)
    tab_held_x, tab_held_y = tabular_held
    tabular = evaluate_baselines(
        tab_x,
        tab_y,
        tab_val_x,
        tab_val_y,
        tab_test_x,
        tab_test_y,
        tuple(f"tab_{index}" for index in range(tab_x.shape[1])),
        include_models=True,
        X_extra=tab_held_x,
        y_extra=tab_held_y,
    )

    queue_parts = [
        collect_features(spec, config.train_seeds, config.task_config)
        for spec in base_specs
    ]
    queue_parts.append(
        collect_features(
            assembler,
            tuple(
                range(
                    config.assembler_seed_start,
                    config.assembler_seed_start + config.merge_count,
                )
            ),
            config.task_config,
        )
    )
    queue_parts.append(
        collect_features(
            furnace3,
            tuple(
                range(
                    config.furnace3_seed_start,
                    config.furnace3_seed_start + config.merge_count,
                )
            ),
            config.task_config,
        )
    )
    queue_train_q = np.concatenate([part[1] for part in queue_parts])
    queue_train_y = np.concatenate([part[2] for part in queue_parts])
    _, queue_held_q, queue_held_y = collect_features(
        furnace2,
        tuple(
            range(
                config.heldout_seed_start,
                config.heldout_seed_start + config.merge_count,
            )
        ),
        config.task_config,
    )
    queue_metrics, queue_rel = _queue_linear_metrics(
        queue_train_q, queue_train_y, queue_held_q, queue_held_y
    )
    queue_ref_metrics = regression_metrics(held_y, queue_held_q)
    queue_ref_rel = _relative_mae(queue_ref_metrics, held_y)

    best_tabular_rel = min(
        _relative_mae(
            {
                name: float(value)
                for name, value in cast(
                    dict[str, Any], row["shift"]
                ).items()
            },
            held_y,
        )
        for row in tabular.values()
        if "shift" in row
    )
    base_seed_set = set(config.train_seeds) | set(config.val_seeds) | set(
        config.test_seeds
    )
    merge_seed_set = set(
        range(
            config.assembler_seed_start,
            config.assembler_seed_start + config.merge_count,
        )
    ) | set(
        range(
            config.furnace3_seed_start,
            config.furnace3_seed_start + config.merge_count,
        )
    )
    heldout_seed_set = set(
        range(
            config.heldout_seed_start,
            config.heldout_seed_start + config.merge_count,
        )
    )
    gates = {
        "H1_base_skill": float(count_base["r2"]) >= 0.20,
        "H2_generic_heldout": count_rel <= 0.20,
        "H3_model_ordering": count_rel <= 0.50 * mean_rel,
        "H4_no_queue_formula": "queue_score_norm" not in GLOBAL_FEATURES,
        "H5_no_seed_leakage": not (
            base_seed_set & merge_seed_set
            or base_seed_set & heldout_seed_set
            or merge_seed_set & heldout_seed_set
        ),
        "H6_metrics_complete": bool(count_base) and bool(mean_base),
    }
    return {
        "task": MERGE_FAMILY_TASK_ID,
        "config": {
            "train_seeds": list(config.train_seeds),
            "val_seeds": list(config.val_seeds),
            "test_seeds": list(config.test_seeds),
            "assembler_seed_start": config.assembler_seed_start,
            "furnace3_seed_start": config.furnace3_seed_start,
            "heldout_seed_start": config.heldout_seed_start,
            "merge_count": config.merge_count,
            "train_layouts": [
                spec.name
                for spec in (*base_specs, assembler, furnace3)
            ],
            "heldout_layout": furnace2.name,
            "task": {
                "horizon": config.task_config.horizon,
                "warmup_ticks": config.task_config.warmup_ticks,
                "episode_ticks": config.task_config.episode_ticks,
                "sample_interval": config.task_config.sample_interval,
            },
        },
        "results": {
            "count_mpnn": {
                "base": count_base,
                "heldout": count_heldout,
                "heldout_relative_mae": count_rel,
            },
            "mean_mpnn": {
                "base": mean_base,
                "heldout": mean_heldout,
                "heldout_relative_mae": mean_rel,
            },
            "tabular": tabular,
            "queue_linear": {
                "heldout": queue_metrics,
                "heldout_relative_mae": queue_rel,
            },
            "queue_reference": {
                "heldout": queue_ref_metrics,
                "heldout_relative_mae": queue_ref_rel,
            },
        },
        "gates": gates,
        "hidden_label_mean": float(np.mean(held_y)),
        "hidden_label_std": float(np.std(held_y)),
        "best_tabular_relative_mae": best_tabular_rel,
        "samples": {
            "train": int(len(train_y)),
            "test": int(len(test_y)),
            "heldout": int(len(held_y)),
        },
    }


def write_merge_family_report(
    out: str | Path,
    result: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "merge_family_results.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Generic bottleneck learning on a merge family",
        "",
        f"- held out: {result['config']['heldout_layout']}",
        f"- held-out label mean/std: {result['hidden_label_mean']:.2f} / "
        f"{result['hidden_label_std']:.2f}",
        "",
        "| model | base R² | held-out R² | held-out MAE | relative MAE |",
        "|---|---:|---:|---:|---:|",
    ]
    for name in ("count_mpnn", "mean_mpnn"):
        row = result["results"][name]
        lines.append(
            f"| {name} | {row['base']['r2']:.3f} | "
            f"{row['heldout']['r2']:.3f} | {row['heldout']['mae']:.3f} | "
            f"{row['heldout_relative_mae']:.3f} |"
        )
    lines.extend(
        [
            "",
            f"- queue-linear relative MAE: "
            f"{result['results']['queue_linear']['heldout_relative_mae']:.3f}",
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
    path = out / "merge_family_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def build_expected_summary(result: dict[str, Any]) -> dict[str, Any]:
    """Machine-independent contract summary for the frozen benchmark."""

    return {
        "benchmark": "factory-v0.10",
        "version": "0.10.0",
        "status": "frozen",
        "tier": "spatial-composition",
        "plan": "merge-family-v0.10",
        "date": "2026-11-29",
        "tolerance": {"rtol": 0.03, "atol": 0.02},
        "challenge_diagnostics": ["mean_mpnn"],
        "task": {
            "task": result["task"],
            "status": "standard",
            "config": result["config"],
            "gates": {
                name: value
                for name, value in result["gates"].items()
                if isinstance(value, bool)
            },
            "samples": result["samples"],
            "queue_linear": result["results"]["queue_linear"],
            "queue_reference": result["results"]["queue_reference"],
            "hidden_label_mean": result["hidden_label_mean"],
            "hidden_label_std": result["hidden_label_std"],
        },
    }
