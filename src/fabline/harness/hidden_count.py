"""Count-aware hidden-node decoding.

The 0134 threshold decoder recovers the partition but not the hidden count. This
method estimates the count spectrally, then chooses the pair-score threshold
that yields that many groups. It is a decoder experiment on the same 0134 data.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.edge_recovery import (
    PAIR_COUNT,
    _fit_classifier,
    _frozen_world_hash,
    _score_metrics,
)
from fabline.harness.hidden_node import (
    HiddenNodeConfig,
    _hidden_digest,
    _match_groups,
    _model_features,
    _partition_from_scores,
    _partition_metrics,
    _select_threshold,
    _true_labels,
    generate_hidden_node_data,
)

HIDDEN_COUNT_EXPERIMENT = "0135"
PAIRS = [
    (source, target)
    for source in range(10)
    for target in range(source + 1, 10)
]


@dataclass(frozen=True)
class HiddenCountConfig:
    data: HiddenNodeConfig = HiddenNodeConfig()
    k_min: int = 2
    k_max: int = 4

    def __post_init__(self) -> None:
        if self.k_min < 2 or self.k_max < self.k_min:
            raise ValueError("invalid spectral k range")


def _affinity(scores: np.ndarray) -> np.ndarray:
    matrix = np.eye(10, dtype=np.float64)
    for index, (first, second) in enumerate(PAIRS):
        matrix[first, second] = float(scores[index])
        matrix[second, first] = float(scores[index])
    return matrix


def _spectral_k(scores: np.ndarray, config: HiddenCountConfig) -> int:
    from sklearn.cluster import SpectralClustering
    from sklearn.metrics import silhouette_score

    affinity = _affinity(scores)
    distance = 1.0 - affinity
    np.fill_diagonal(distance, 0.0)
    best_k = config.k_min
    best_score = -2.0
    for k in range(config.k_min, config.k_max + 1):
        try:
            labels = SpectralClustering(
                n_clusters=k,
                affinity="precomputed",
                assign_labels="kmeans",
                random_state=0,
            ).fit_predict(affinity)
        except Exception:
            continue
        if len(set(labels.tolist())) < 2:
            continue
        try:
            score = float(
                silhouette_score(distance, labels, metric="precomputed")
            )
        except Exception:
            continue
        if score > best_score:
            best_score = score
            best_k = k
    return best_k


def _hybrid_decode(
    scores: np.ndarray,
    k_estimate: int,
) -> tuple[np.ndarray, list[list[int]], float]:
    best_labels = np.zeros(10, dtype=np.int32)
    best_groups: list[list[int]] = []
    best_threshold = 0.5
    best_key: tuple[float, float] | None = None
    for threshold in np.linspace(0.05, 0.95, 37):
        labels, groups = _partition_from_scores(scores, float(threshold))
        difference = abs(len(groups) - k_estimate)
        values: list[float] = []
        for group in groups:
            for index, first in enumerate(group):
                for second in group[index + 1 :]:
                    pair_index = PAIRS.index(
                        (min(first, second), max(first, second))
                    )
                    values.append(float(scores[pair_index]))
        cohesion = float(np.mean(values)) if values else 0.0
        key = (float(difference), -cohesion)
        if best_key is None or key < best_key:
            best_key = key
            best_labels = labels
            best_groups = groups
            best_threshold = float(threshold)
    return best_labels, best_groups, best_threshold


def _hybrid_metrics(
    scores: np.ndarray,
    groups: list[list[list[int]]],
    config: HiddenCountConfig,
    *,
    oracle_k: bool = False,
) -> dict[str, float]:
    from sklearn.metrics import adjusted_rand_score

    aris: list[float] = []
    counts: list[float] = []
    edges: list[float] = []
    exact: list[float] = []
    k_estimates: list[int] = []
    for episode, truth in enumerate(groups):
        episode_scores = scores[
            episode * PAIR_COUNT : (episode + 1) * PAIR_COUNT
        ]
        k_estimate = (
            len(truth)
            if oracle_k
            else _spectral_k(episode_scores, config)
        )
        k_estimates.append(k_estimate)
        labels, predicted, _ = _hybrid_decode(
            episode_scores, k_estimate
        )
        aris.append(
            float(
                adjusted_rand_score(_true_labels(truth), labels)
            )
        )
        counts.append(1.0 if len(predicted) == len(truth) else 0.0)
        edge_f1, exact_match = _match_groups(predicted, truth)
        edges.append(edge_f1)
        exact.append(exact_match)
    return {
        "ari": float(np.mean(aris)),
        "count_accuracy": float(np.mean(counts)),
        "edge_f1": float(np.mean(edges)),
        "exact_identity": float(np.mean(exact)),
        "mean_k_estimate": float(np.mean(k_estimates)),
    }


def _evaluate_model(
    data: dict[str, Any],
    kind: str,
    config: HiddenCountConfig,
) -> dict[str, Any]:
    splits = data["split"]
    train = splits == "train"
    val = splits == "val"
    test = splits == "test"
    features = _model_features(data, use_correlation=True)
    model = _fit_classifier(
        kind,
        features[np.repeat(train, PAIR_COUNT)],
        data["labels"][train].reshape(-1),
    )
    probabilities = model.predict_proba(features)[:, 1]
    val_scores = probabilities[np.repeat(val, PAIR_COUNT)]
    test_scores = probabilities[np.repeat(test, PAIR_COUNT)]
    val_groups = [data["groups"][i] for i in np.flatnonzero(val)]
    test_groups = [data["groups"][i] for i in np.flatnonzero(test)]
    threshold, _ = _select_threshold(val_scores, val_groups)
    return {
        "kind": kind,
        "threshold": threshold,
        "hybrid_val": _hybrid_metrics(val_scores, val_groups, config),
        "hybrid_test": _hybrid_metrics(test_scores, test_groups, config),
        "threshold_test": _partition_metrics(
            test_scores, test_groups, threshold
        ),
        "oracle_k_test": _hybrid_metrics(
            test_scores, test_groups, config, oracle_k=True
        ),
        "pair": _score_metrics(
            data["labels"][test].reshape(-1), test_scores
        ),
    }


def _correlation_result(
    data: dict[str, Any],
    config: HiddenCountConfig,
) -> dict[str, Any]:
    val = data["split"] == "val"
    test = data["split"] == "test"
    val_groups = [data["groups"][i] for i in np.flatnonzero(val)]
    test_groups = [data["groups"][i] for i in np.flatnonzero(test)]
    val_scores = data["correlation"][val].reshape(-1)
    test_scores = data["correlation"][test].reshape(-1)
    threshold, _ = _select_threshold(val_scores, val_groups)
    return {
        "threshold": threshold,
        "hybrid_val": _hybrid_metrics(val_scores, val_groups, config),
        "hybrid_test": _hybrid_metrics(test_scores, test_groups, config),
        "threshold_test": _partition_metrics(
            test_scores, test_groups, threshold
        ),
        "oracle_k_test": _hybrid_metrics(
            test_scores, test_groups, config, oracle_k=True
        ),
        "pair": _score_metrics(
            data["labels"][test].reshape(-1), test_scores
        ),
    }


def run_hidden_count(
    config: HiddenCountConfig | None = None,
) -> dict[str, Any]:
    config = config or HiddenCountConfig()
    before = _frozen_world_hash()
    data = generate_hidden_node_data(config.data)
    replay = generate_hidden_node_data(config.data)
    after = _frozen_world_hash()
    results: dict[str, Any] = {
        "correlation": _correlation_result(data, config)
    }
    for name, kind in (
        ("combined_logistic", "logistic"),
        ("combined_gbdt", "gbdt"),
        ("combined_mlp", "mlp"),
    ):
        results[name] = _evaluate_model(data, kind, config)
    combined = ("combined_logistic", "combined_gbdt", "combined_mlp")

    def selection_key(name: str) -> tuple[float, float, float]:
        val = results[name]["hybrid_val"]
        return (
            float(val["count_accuracy"]),
            float(val["exact_identity"]),
            float(val["ari"]),
        )

    selected_name = max(combined, key=selection_key)
    selected = results[selected_name]
    correlation = results["correlation"]
    hybrid = selected["hybrid_test"]
    threshold = selected["threshold_test"]
    oracle = selected["oracle_k_test"]
    gates = {
        "H1_hidden_count": hybrid["count_accuracy"] >= 0.50,
        "H2_identity_recovery": hybrid["ari"] >= 0.80,
        "H3_edge_f1": hybrid["edge_f1"] >= 0.75,
        "H4_exact_identity": hybrid["exact_identity"] >= 0.40,
        "H5_count_gain": (
            hybrid["count_accuracy"] > threshold["count_accuracy"]
        ),
        "H6_exact_gain": (
            hybrid["exact_identity"] > threshold["exact_identity"]
        ),
        "H7_combined_gain": (
            hybrid["ari"]
            >= correlation["hybrid_test"]["ari"] + 0.03
        ),
        "H8_oracle_k_retention": (
            hybrid["count_accuracy"]
            >= 0.90 * oracle["count_accuracy"]
        ),
        "H9_replay_hash": (
            _hidden_digest(data) == _hidden_digest(replay)
            and before == after
        ),
    }
    return {
        "experiment": HIDDEN_COUNT_EXPERIMENT,
        "task": "factory.causal.hidden-node.v1",
        "config": {
            "data": asdict(config.data),
            "k_min": config.k_min,
            "k_max": config.k_max,
        },
        "data": {
            "graphs": int(len(data["split"])),
            "train_graphs": int((data["split"] == "train").sum()),
            "val_graphs": int((data["split"] == "val").sum()),
            "test_graphs": int((data["split"] == "test").sum()),
            "positive_rate": float(data["labels"].mean()),
        },
        "results": results,
        "selected": selected_name,
        "gates": gates,
        "standard": all(gates.values()),
    }


def build_expected_summary(report: dict[str, Any]) -> dict[str, Any]:
    """Build the compact frozen summary for factory-v0.19."""

    config = json.loads(json.dumps(report["config"]))
    results: dict[str, Any] = {}
    for name, result in report["results"].items():
        results[name] = {
            "hybrid_val": result["hybrid_val"],
            "hybrid_test": result["hybrid_test"],
            "threshold_test": result["threshold_test"],
            "oracle_k_test": result["oracle_k_test"],
            "pair": result["pair"],
        }
    return {
        "benchmark": "factory-v0.19",
        "version": "0.19.0",
        "date": "2026-12-01",
        "world_version": "factory-0.1.0",
        "plan": "hidden-node-v0.19",
        "task": report["task"],
        "tolerance": {"rtol": 0.03, "atol": 0.02},
        "config": config,
        "data": report["data"],
        "selected": report["selected"],
        "results": results,
        "gates": report["gates"],
        "standard": report["standard"],
    }


def write_hidden_count_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "hidden_count_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Count-aware hidden-node decoder",
        "",
        f"- selected: {report['selected']}",
        f"- graphs: {report['data']['graphs']}",
        "",
        "| model | hybrid ARI | count | edge F1 | exact | threshold count | threshold exact |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, result in report["results"].items():
        hybrid = result["hybrid_test"]
        threshold = result["threshold_test"]
        lines.append(
            f"| {name} | {hybrid['ari']:.3f} | "
            f"{hybrid['count_accuracy']:.3f} | "
            f"{hybrid['edge_f1']:.3f} | "
            f"{hybrid['exact_identity']:.3f} | "
            f"{threshold['count_accuracy']:.3f} | "
            f"{threshold['exact_identity']:.3f} |"
        )
    lines.extend(["", "## Gates", "", "| Gate | Result |", "|---|---|"])
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "hidden_count_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
