"""Learned observed-edge residualization for overlapping hidden children.

The oracle residualization in 0138 subtracts the true DAG propagation. This audit
replaces it with propagation estimated from recovered observed edges and
contrast weights. It is the deployable version of 0138.
"""

from __future__ import annotations

import json
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.metrics import f1_score

from fabline.harness.edge_recovery import (
    PAIR_COUNT,
    _data_digest,
    _fit_classifier,
    _frozen_world_hash,
    _pair_features,
    _score_metrics,
)
from fabline.harness.hidden_factor import (
    HiddenFactorConfig,
    _clique_result,
    _metrics_from_loadings,
    _nmf_loadings,
    _prepare_loadings,
    _select_threshold_from_loadings,
)
from fabline.harness.hidden_overlap import (
    HiddenOverlapConfig,
    _simulate,
)
from fabline.harness.latent_cluster import _correlation_scores
from fabline.harness.root_cause import NODE_COUNT

HIDDEN_LEARNED_RESIDUAL_EXPERIMENT = "0139"
PAIRS = [
    (source, target)
    for source in range(NODE_COUNT)
    for target in range(source + 1, NODE_COUNT)
]


@dataclass(frozen=True)
class HiddenLearnedResidualConfig:
    data: HiddenOverlapConfig = HiddenOverlapConfig()
    k_min: int = 2
    k_max: int = 4

    def __post_init__(self) -> None:
        if self.k_min < 2 or self.k_max < self.k_min:
            raise ValueError("invalid factor k range")


def _generate_data(config: HiddenLearnedResidualConfig) -> dict[str, Any]:
    data = config.data
    pair_features: list[np.ndarray] = []
    observed_labels: list[np.ndarray] = []
    responses: list[np.ndarray] = []
    correlation: list[np.ndarray] = []
    sources_all: list[np.ndarray] = []
    groups_all: list[list[list[int]]] = []
    bipartite: list[np.ndarray] = []
    splits: list[str] = []
    families: list[int] = []

    def append(seed: int, family: int, split: str) -> None:
        rng = random.Random(seed * 104_729 + 37)
        sources = list(range(NODE_COUNT))
        while len(sources) < data.interventions:
            sources.append(rng.randrange(NODE_COUNT))
        episode = _simulate(seed, family, sources, data)
        pair, observed = _pair_features(
            episode["adjacency"],
            episode["sources"],
            episode["responses"],
        )
        pair_features.append(pair)
        observed_labels.append(observed)
        responses.append(episode["responses"])
        correlation.append(_correlation_scores(episode["responses"]))
        sources_all.append(np.asarray(sources, dtype=np.int32))
        groups_all.append(episode["groups"])
        bipartite.append(episode["bipartite"])
        splits.append(split)
        families.append(family)

    for family in data.train_families:
        for offset in range(data.train_graphs_per_family):
            append(
                data.train_seed_start + family * 1_000 + offset,
                family,
                "train",
            )
    for offset in range(data.val_graphs):
        append(
            data.val_seed_start + data.val_family * 1_000 + offset,
            data.val_family,
            "val",
        )
    for offset in range(data.test_graphs):
        append(
            data.test_seed_start + data.test_family * 1_000 + offset,
            data.test_family,
            "test",
        )
    return {
        "pair_features": np.stack(pair_features),
        "observed_labels": np.stack(observed_labels),
        "responses": np.stack(responses),
        "correlation": np.stack(correlation),
        "sources": np.stack(sources_all),
        "groups": groups_all,
        "bipartite": np.stack(bipartite),
        "split": np.asarray(splits),
        "family": np.asarray(families, dtype=np.int32),
    }


def _features(data: dict[str, Any], index: np.ndarray) -> np.ndarray:
    pair = data["pair_features"][index].reshape(-1, 10)
    corr = data["correlation"][index].reshape(-1, 1)
    return np.concatenate([pair, corr], axis=1)


def _threshold_edges(
    labels: np.ndarray,
    probabilities: np.ndarray,
) -> tuple[float, float]:
    best_threshold = 0.5
    best_f1 = -1.0
    for threshold in np.linspace(0.1, 0.9, 33):
        predictions = (probabilities >= threshold).astype(np.int64)
        value = float(f1_score(labels, predictions, average="macro"))
        if value > best_f1:
            best_f1 = value
            best_threshold = float(threshold)
    return best_threshold, best_f1


def _estimated_severity(
    source: int,
    adjacency: np.ndarray,
    weights: np.ndarray,
) -> np.ndarray:
    severity = np.zeros(NODE_COUNT, dtype=np.float32)
    severity[source] = 1.0
    for _ in range(NODE_COUNT):
        for first in range(NODE_COUNT):
            for second in range(NODE_COUNT):
                if adjacency[first, second]:
                    value = severity[first] * weights[first, second]
                    if value > severity[second]:
                        severity[second] = value
    return severity


def _residualize(
    data: dict[str, Any],
    index: int,
    probabilities: np.ndarray,
    threshold: float,
) -> np.ndarray:
    pair = data["pair_features"][index]
    adjacency = np.zeros((NODE_COUNT, NODE_COUNT), dtype=np.float32)
    weights = np.zeros((NODE_COUNT, NODE_COUNT), dtype=np.float32)
    for pair_index, (first, second) in enumerate(PAIRS):
        if probabilities[pair_index] >= threshold:
            contrast = max(0.0, float(pair[pair_index, 5]))
            adjacency[first, second] = 1.0
            adjacency[second, first] = 1.0
            weights[first, second] = min(1.0, contrast)
            weights[second, first] = min(1.0, contrast)
    residual: np.ndarray = np.asarray(
        data["responses"][index], dtype=np.float32
    ).copy()
    for row, source in enumerate(data["sources"][index]):
        residual[row] -= _estimated_severity(
            int(source), adjacency, weights
        )
    return residual


def _digest(data: dict[str, Any]) -> str:
    return _data_digest(
        {
            "responses": data["responses"],
            "observed_labels": data["observed_labels"],
            "bipartite": data["bipartite"].reshape(len(data["split"]), -1),
            "split": data["split"],
        }
    )


def run_hidden_learned_residual(
    config: HiddenLearnedResidualConfig | None = None,
) -> dict[str, Any]:
    config = config or HiddenLearnedResidualConfig()
    before = _frozen_world_hash()
    data = _generate_data(config)
    replay = _generate_data(config)
    after = _frozen_world_hash()
    train = data["split"] == "train"
    val = data["split"] == "val"
    test = data["split"] == "test"
    val_labels = data["observed_labels"][val].reshape(-1)
    test_labels = data["observed_labels"][test].reshape(-1)
    edge_results: dict[str, Any] = {}
    for kind in ("logistic", "gbdt"):
        model = _fit_classifier(
            kind,
            _features(data, train),
            data["observed_labels"][train].reshape(-1),
        )
        val_prob = model.predict_proba(_features(data, val))[:, 1]
        test_prob = model.predict_proba(_features(data, test))[:, 1]
        threshold, val_f1 = _threshold_edges(val_labels, val_prob)
        edge_results[kind] = {
            "threshold": threshold,
            "val_macro_f1": val_f1,
            "val_prob": val_prob,
            "test_prob": test_prob,
            "test": {
                **_score_metrics(test_labels, test_prob),
                "macro_f1_at_threshold": float(
                    f1_score(
                        test_labels,
                        (test_prob >= threshold).astype(np.int64),
                        average="macro",
                    )
                ),
            },
        }
    selected = max(
        edge_results, key=lambda name: edge_results[name]["val_macro_f1"]
    )
    threshold = float(edge_results[selected]["threshold"])
    val_prob = edge_results[selected]["val_prob"]
    test_prob = edge_results[selected]["test_prob"]
    val_residual = [
        _residualize(data, int(index), val_prob[
            offset * PAIR_COUNT : (offset + 1) * PAIR_COUNT
        ], threshold)
        for offset, index in enumerate(np.flatnonzero(val))
    ]
    test_residual = [
        _residualize(data, int(index), test_prob[
            offset * PAIR_COUNT : (offset + 1) * PAIR_COUNT
        ], threshold)
        for offset, index in enumerate(np.flatnonzero(test))
    ]
    factor_config = HiddenFactorConfig(
        data=config.data,
        k_min=config.k_min,
        k_max=config.k_max,
    )
    val_subset = {
        "responses": np.stack(val_residual),
        "groups": [
            data["groups"][int(index)]
            for index in np.flatnonzero(val)
        ],
    }
    test_subset = {
        "responses": np.stack(test_residual),
        "groups": [
            data["groups"][int(index)]
            for index in np.flatnonzero(test)
        ],
    }
    val_loadings = _prepare_loadings(
        _nmf_loadings, val_subset, factor_config, oracle_k=False
    )
    test_loadings = _prepare_loadings(
        _nmf_loadings, test_subset, factor_config, oracle_k=False
    )
    threshold_factor, val_metrics = _select_threshold_from_loadings(
        val_loadings
    )
    test_metrics = _metrics_from_loadings(test_loadings, threshold_factor)
    clique = _clique_result(data)
    expected_graphs = (
        len(config.data.train_families) * config.data.train_graphs_per_family
        + config.data.val_graphs
        + config.data.test_graphs
    )
    gates = {
        "H1_data_valid": len(data["split"]) == expected_graphs,
        "H2_observed_edge_f1": edge_results[selected]["test"][
            "macro_f1_at_threshold"
        ]
        >= 0.65,
        "H3_learned_residual_f1": test_metrics["edge_f1"] >= 0.60,
        "H4_beats_clique": test_metrics["edge_f1"] > clique["edge_f1"],
        "H5_estimated_count": test_metrics["count_accuracy"] >= 0.30,
        "H6_exact_residual": test_metrics["exact_bipartite"] >= 0.10,
        "H7_replay_hash": (
            _digest(data) == _digest(replay) and before == after
        ),
    }
    return {
        "experiment": HIDDEN_LEARNED_RESIDUAL_EXPERIMENT,
        "task": "factory.causal.hidden-overlap.v1",
        "config": {
            "data": asdict(config.data),
            "k_min": config.k_min,
            "k_max": config.k_max,
            "edge_model": selected,
            "edge_threshold": threshold,
            "factor_threshold": threshold_factor,
        },
        "data": {
            "graphs": int(len(data["split"])),
            "train_graphs": int(train.sum()),
            "val_graphs": int(val.sum()),
            "test_graphs": int(test.sum()),
        },
        "edges": {
            name: {
                key: value
                for key, value in result.items()
                if key not in ("val_prob", "test_prob")
            }
            for name, result in edge_results.items()
        },
        "selected_edge_model": selected,
        "residual": test_metrics,
        "clique": clique,
        "gates": gates,
        "standard": all(gates.values()),
        "challenge": bool(gates["H1_data_valid"] and not all(gates.values())),
    }


def write_hidden_learned_residual_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "hidden_learned_residual_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Learned residualization for overlapping hidden children",
        "",
        f"- edge model: {report['selected_edge_model']}",
        f"- graphs: {report['data']['graphs']}",
        "",
        "| policy | edge F1 | exact | count |",
        "|---|---:|---:|---:|",
        f"| learned residual NMF | {report['residual']['edge_f1']:.3f} | "
        f"{report['residual']['exact_bipartite']:.3f} | "
        f"{report['residual']['count_accuracy']:.3f} |",
        f"| correlation clique | {report['clique']['edge_f1']:.3f} | "
        f"{report['clique']['exact_bipartite']:.3f} | "
        f"{report['clique']['count_accuracy']:.3f} |",
        "",
        "## Gates",
        "",
        "| Gate | Result |",
        "|---|---|",
    ]
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "hidden_learned_residual_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
