"""World-level junction backpressure prediction.

Predict blocked ticks per entity from the initial `junctions.v1` layout graph.
The task is a 14-variant diagnostic: counts, positional features, and a small
graph encoder are compared under leave-one-out cross-validation.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.junction_ranking import build_variants
from fabline.harness.junction_task import (
    FIXED_DOWNSTREAM,
    JunctionTaskConfig,
    build_state,
    run_candidate,
)
from fabline.obs.junctions import (
    JunctionGraphObservation,
    JunctionsObservation,
)
from fabline.worlds.factory import (
    EntityType,
    FactoryConfig,
    JunctionConfig,
)

JUNCTION_BACKPRESSURE_EXPERIMENT = "0130"
JUNCTION_BACKPRESSURE_TASK = "factory.junction.backpressure.v1"
COUNT_FEATURES = 8


def _torch() -> Any:
    import torch  # type: ignore[import-not-found,unused-ignore]

    torch.set_num_threads(1)
    return torch


@dataclass(frozen=True)
class JunctionBackpressureConfig:
    ticks: int = 500
    hidden: int = 32
    layers: int = 2
    epochs: int = 120
    learning_rate: float = 1e-2
    weight_decay: float = 1e-4
    ridge_alpha: float = 1.0

    def __post_init__(self) -> None:
        if self.ticks <= 0:
            raise ValueError("ticks must be positive")
        if self.hidden <= 0 or self.layers <= 0 or self.epochs <= 0:
            raise ValueError("model dimensions must be positive")
        if self.learning_rate <= 0 or self.weight_decay < 0:
            raise ValueError("optimizer settings must be valid")
        if self.ridge_alpha < 0:
            raise ValueError("ridge_alpha must be non-negative")


@dataclass(frozen=True)
class BackpressureSample:
    name: str
    observation: JunctionGraphObservation
    counts: tuple[float, ...]
    positions: tuple[float, ...]
    label: float
    blocked_ticks: int
    gears: int
    final_hash: str


def _counts(state: Any) -> tuple[float, ...]:
    values = {entity_type: 0 for entity_type in EntityType}
    for entity in state.entities.values():
        values[entity.type] += 1
    return tuple(
        [float(values[entity_type]) for entity_type in EntityType]
        + [float(len(state.entities))]
    )


def _positions(state: Any) -> tuple[float, ...]:
    values: list[float] = []
    for entity_type in (
        EntityType.MINER,
        EntityType.FURNACE,
        EntityType.SPLITTER,
        EntityType.MERGER,
        EntityType.ASSEMBLER,
    ):
        entities = [
            entity
            for entity in state.entities.values()
            if entity.type is entity_type
        ]
        values.append(float(len(entities)))
        values.append(
            sum(entity.x for entity in entities) / len(entities)
            if entities
            else -1.0
        )
        values.append(
            sum(entity.y for entity in entities) / len(entities)
            if entities
            else -1.0
        )
    return tuple(values)


def build_dataset(
    config: JunctionBackpressureConfig | None = None,
) -> list[BackpressureSample]:
    config = config or JunctionBackpressureConfig()
    task_config = JunctionTaskConfig(ticks=config.ticks)
    adapter = JunctionsObservation(
        FactoryConfig(
            width=task_config.width,
            height=task_config.height,
        ),
        JunctionConfig(enabled=True),
    )
    samples: list[BackpressureSample] = []
    for layout in build_variants():
        state = build_state(layout, task_config)
        result = run_candidate(layout, task_config)
        samples.append(
            BackpressureSample(
                name=layout.name,
                observation=adapter.observe(state),
                counts=_counts(state),
                positions=_positions(state),
                label=result.blocked_per_entity,
                blocked_ticks=result.blocked_ticks,
                gears=result.delivered_gears,
                final_hash=result.final_hash,
            )
        )
    return samples


def _average_ranks(values: np.ndarray) -> np.ndarray:
    order = np.argsort(values, kind="mergesort")
    sorted_values = values[order]
    ranks = np.empty(len(values), dtype=np.float64)
    index = 0
    while index < len(values):
        end = index + 1
        while end < len(values) and sorted_values[end] == sorted_values[index]:
            end += 1
        ranks[order[index:end]] = (index + end - 1) / 2.0
        index = end
    return ranks


def _spearman(actual: np.ndarray, predicted: np.ndarray) -> float:
    actual_ranks = _average_ranks(actual)
    predicted_ranks = _average_ranks(predicted)
    if actual_ranks.std() == 0 or predicted_ranks.std() == 0:
        return 0.0
    return float(np.corrcoef(actual_ranks, predicted_ranks)[0, 1])


def _metrics(actual: np.ndarray, predicted: np.ndarray) -> dict[str, float]:
    mae = float(np.mean(np.abs(actual - predicted)))
    denominator = float(np.sum((actual - actual.mean()) ** 2))
    r2 = (
        1.0 - float(np.sum((actual - predicted) ** 2)) / denominator
        if denominator > 0
        else 0.0
    )
    return {
        "mae": mae,
        "r2": r2,
        "spearman": _spearman(actual, predicted),
    }


def _loo_sklearn(
    features: np.ndarray,
    labels: np.ndarray,
    make_model: Any,
) -> np.ndarray:
    predictions = np.zeros(len(labels), dtype=np.float64)
    for index in range(len(labels)):
        train = [j for j in range(len(labels)) if j != index]
        model = make_model()
        model.fit(features[train], labels[train])
        predictions[index] = float(model.predict(features[index : index + 1])[0])
    return predictions


def _mean_predictions(labels: np.ndarray) -> np.ndarray:
    predictions = np.zeros(len(labels), dtype=np.float64)
    for index in range(len(labels)):
        train = [j for j in range(len(labels)) if j != index]
        predictions[index] = float(np.mean(labels[train]))
    return predictions


def _graph_predictions(
    samples: list[BackpressureSample],
    labels: np.ndarray,
    config: JunctionBackpressureConfig,
) -> np.ndarray:
    torch = _torch()
    from torch import nn

    torch.manual_seed(0)
    hidden = config.hidden
    layers = config.layers

    class Net(nn.Module):  # type: ignore[misc,unused-ignore]
        def __init__(self) -> None:
            super().__init__()
            self.node_in = nn.Linear(24, hidden)
            self.layers = nn.ModuleList(
                [
                    nn.Sequential(
                        nn.Linear(2 * hidden, hidden),
                        nn.ReLU(),
                        nn.Linear(hidden, hidden),
                    )
                    for _ in range(layers)
                ]
            )
            self.head = nn.Sequential(
                nn.Linear(hidden + COUNT_FEATURES, hidden),
                nn.ReLU(),
                nn.Linear(hidden, 1),
            )

        def forward(
            self,
            nodes: Any,
            adjacency: Any,
            mask: Any,
            counts: Any,
        ) -> Any:
            state = self.node_in(nodes)
            for layer in self.layers:
                degree = adjacency.sum(-1, keepdim=True).clamp(min=1)
                message = adjacency @ state / degree
                state = state + layer(
                    torch.cat([state, message], dim=-1)
                )
                state = state * mask.unsqueeze(-1)
            denominator = mask.sum(1, keepdim=True).clamp(min=1)
            pooled = (
                state * mask.unsqueeze(-1)
            ).sum(1) / denominator
            return self.head(
                torch.cat([pooled, counts], dim=-1)
            ).squeeze(-1)

    predictions = np.zeros(len(labels), dtype=np.float64)
    for index in range(len(labels)):
        train = [j for j in range(len(labels)) if j != index]
        nodes = torch.as_tensor(
            np.stack([samples[j].observation.entity_features for j in train])
        )
        adjacency = torch.as_tensor(
            np.stack([samples[j].observation.adjacency for j in train])
        )
        mask = torch.as_tensor(
            np.stack(
                [samples[j].observation.entity_mask for j in train]
            ).astype(np.float32)
        )
        counts = torch.as_tensor(
            np.asarray([samples[j].counts for j in train], dtype=np.float32)
        )
        target = torch.as_tensor(
            np.asarray([labels[j] for j in train], dtype=np.float32)
        )
        model = Net()
        optimizer = torch.optim.Adam(
            model.parameters(),
            lr=config.learning_rate,
            weight_decay=config.weight_decay,
        )
        offset = float(target.mean())
        scale = float(target.std()) or 1.0
        for _ in range(config.epochs):
            predicted = model(nodes, adjacency, mask, counts)
            loss = torch.nn.functional.mse_loss(
                predicted, (target - offset) / scale
            )
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
        test_nodes = torch.as_tensor(
            samples[index].observation.entity_features[None]
        )
        test_adjacency = torch.as_tensor(
            samples[index].observation.adjacency[None]
        )
        test_mask = torch.as_tensor(
            samples[index].observation.entity_mask[None].astype(np.float32)
        )
        test_counts = torch.as_tensor(
            np.asarray([samples[index].counts], dtype=np.float32)
        )
        with torch.no_grad():
            value = model(
                test_nodes,
                test_adjacency,
                test_mask,
                test_counts,
            )[0]
        predictions[index] = float(value) * scale + offset
    return predictions


def run_junction_backpressure(
    config: JunctionBackpressureConfig | None = None,
) -> dict[str, Any]:
    config = config or JunctionBackpressureConfig()
    samples = build_dataset(config)
    labels = np.asarray([sample.label for sample in samples], dtype=np.float64)
    counts = np.asarray([sample.counts for sample in samples], dtype=np.float64)
    positions = np.asarray(
        [sample.positions for sample in samples], dtype=np.float64
    )
    deterministic = True
    task_config = JunctionTaskConfig(ticks=config.ticks)
    for layout in build_variants():
        result = run_candidate(layout, task_config)
        original = next(
            sample for sample in samples if sample.name == layout.name
        )
        deterministic = deterministic and result.final_hash == original.final_hash
    fixed_states = [
        [
            (entity.type, entity.x, entity.y, entity.direction)
            for entity in sorted(
                build_state(layout, task_config).entities.values(),
                key=lambda entity: entity.id,
            )[:3]
        ]
        for layout in build_variants()
    ]
    fixed_match = all(state == fixed_states[0] for state in fixed_states)

    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.linear_model import Ridge

    predictions = {
        "mean": _mean_predictions(labels),
        "ridge_counts": _loo_sklearn(
            counts,
            labels,
            lambda: Ridge(alpha=config.ridge_alpha),
        ),
        "gbdt_counts": _loo_sklearn(
            counts,
            labels,
            lambda: HistGradientBoostingRegressor(
                max_iter=100,
                max_depth=2,
                min_samples_leaf=2,
                random_state=0,
            ),
        ),
        "ridge_positions": _loo_sklearn(
            positions,
            labels,
            lambda: Ridge(alpha=config.ridge_alpha),
        ),
        "graph": _graph_predictions(samples, labels, config),
    }
    metrics = {
        name: _metrics(labels, values)
        for name, values in predictions.items()
    }
    count_best = min(
        metrics["ridge_counts"]["mae"],
        metrics["gbdt_counts"]["mae"],
    )
    tabular_best = min(
        metrics["ridge_counts"]["mae"],
        metrics["gbdt_counts"]["mae"],
        metrics["ridge_positions"]["mae"],
    )
    gates = {
        "H1_dataset_valid": (
            len(samples) == 14 and fixed_match and bool(np.all(labels > 0))
        ),
        "H2_label_diversity": (
            len({round(float(value), 6) for value in labels}) >= 10
        ),
        "H3_count_baseline": count_best <= 0.90 * metrics["mean"]["mae"],
        "H4_graph_gain": metrics["graph"]["mae"] <= 0.80 * metrics["mean"]["mae"],
        "H5_graph_beats_tabular": metrics["graph"]["mae"] <= tabular_best,
        "H6_graph_rank": metrics["graph"]["spearman"] >= 0.70,
        "H7_reported": deterministic,
    }
    return {
        "experiment": JUNCTION_BACKPRESSURE_EXPERIMENT,
        "task": JUNCTION_BACKPRESSURE_TASK,
        "world": "FactoryWorld + JunctionConfig(enabled=True)",
        "config": asdict(config),
        "dataset": {
            "samples": len(samples),
            "names": [sample.name for sample in samples],
            "labels": [sample.label for sample in samples],
            "blocked_ticks": [sample.blocked_ticks for sample in samples],
            "gears": [sample.gears for sample in samples],
            "gear_levels": sorted({sample.gears for sample in samples}),
            "blocked_levels": len(
                {sample.blocked_ticks for sample in samples}
            ),
            "fixed_downstream": [
                {
                    "type": spec.kind.name,
                    "x": spec.x,
                    "y": spec.y,
                    "direction": spec.direction.name,
                }
                for spec in FIXED_DOWNSTREAM
            ],
            "deterministic": deterministic,
        },
        "predictions": {
            name: [float(value) for value in values]
            for name, values in predictions.items()
        },
        "metrics": metrics,
        "gates": gates,
        "positive": all(gates.values()),
        "benchmark": "none; world-level backpressure diagnostic",
    }


def write_junction_backpressure_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "junction_backpressure_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# World junction backpressure prediction",
        "",
        f"- samples: {report['dataset']['samples']}",
        f"- gear levels: {report['dataset']['gear_levels']}",
        f"- blocked levels: {report['dataset']['blocked_levels']} distinct",
        "",
        "| model | MAE | R² | Spearman |",
        "|---|---:|---:|---:|",
    ]
    for name, metrics in report["metrics"].items():
        lines.append(
            f"| {name} | {metrics['mae']:.2f} | {metrics['r2']:.3f} | "
            f"{metrics['spearman']:.3f} |"
        )
    lines.extend(["", "## Gates", "", "| Gate | Result |", "|---|---|"])
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "junction_backpressure_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
