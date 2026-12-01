"""Hidden-node identity recovery.

Multiple hidden confounders influence disjoint sets of observed nodes. The
number of hidden nodes is unknown and changes across splits: train families use
two, validation three, test four. The task is to recover the hidden-node
partition, the hidden count, and the hidden-to-observed edges.

This extends latent-cluster recovery from a fixed two-group partition to
unknown-count identity recovery. Overlapping child sets and hidden-hidden edges
are out of scope.
"""

from __future__ import annotations

import itertools
import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.edge_recovery import (
    PAIR_COUNT,
    _data_digest,
    _fit_classifier,
    _frozen_world_hash,
    _pair_features,
    _score_metrics,
)
from fabline.harness.latent_cluster import _correlation_scores
from fabline.harness.root_cause import NODE_COUNT, _graph

HIDDEN_NODE_TASK_ID = "factory.causal.hidden-node.v1"
HIDDEN_NODE_TASK_VERSION = "0.1.0"

PAIRS = [
    (source, target)
    for source in range(NODE_COUNT)
    for target in range(source + 1, NODE_COUNT)
]


@dataclass(frozen=True)
class HiddenNodeConfig:
    train_families: tuple[int, ...] = (0, 1)
    val_family: int = 2
    test_family: int = 3
    train_graphs_per_family: int = 80
    val_graphs: int = 40
    test_graphs: int = 80
    train_seed_start: int = 130_000
    val_seed_start: int = 132_000
    test_seed_start: int = 133_000
    interventions: int = 16
    noise: float = 0.05

    def __post_init__(self) -> None:
        if not self.train_families:
            raise ValueError("train_families must not be empty")
        if set(self.train_families) & {self.val_family, self.test_family}:
            raise ValueError("train, validation, and test families must differ")
        if self.val_family == self.test_family:
            raise ValueError("validation and test families must differ")
        if self.train_graphs_per_family <= 0:
            raise ValueError("train graphs must be positive")
        if self.val_graphs <= 0 or self.test_graphs <= 0:
            raise ValueError("validation and test graphs must be positive")
        if self.train_seed_start < 0 or self.val_seed_start < 0:
            raise ValueError("seed starts must be non-negative")
        if self.test_seed_start < 0:
            raise ValueError("seed starts must be non-negative")
        if self.interventions < NODE_COUNT:
            raise ValueError("each node must be intervened at least once")
        if self.noise < 0.0:
            raise ValueError("noise must be non-negative")


def _sizes_for_family(family: int, rng: random.Random) -> list[int]:
    if family == 0:
        return [rng.choice((2, 3)), rng.choice((2, 3))]
    if family == 1:
        return [rng.choice((3, 4)), rng.choice((3, 4))]
    if family == 2:
        return [rng.choice((2, 3)) for _ in range(3)]
    if family == 3:
        return [2, 2, 2, 2]
    raise ValueError(f"unknown hidden-node family {family}")


def _groups(
    seed: int,
    family: int,
    adjacency: np.ndarray,
) -> list[list[int]]:
    rng = random.Random(seed * 7_919 + 211)
    sizes = _sizes_for_family(family, rng)
    groups: list[list[int]] = []
    for _ in range(500):
        nodes = sorted(rng.sample(range(NODE_COUNT), sum(sizes)))
        groups = []
        index = 0
        for size in sizes:
            groups.append(nodes[index : index + size])
            index += size
        if all(
            adjacency[first, second] == 0
            and adjacency[second, first] == 0
            for group in groups
            for first, second in itertools.combinations(group, 2)
        ):
            return groups
    return groups


def _simulate(
    seed: int,
    family: int,
    sources: list[int],
    cfg: HiddenNodeConfig,
) -> dict[str, Any]:
    adjacency, weights = _graph(seed, family)
    groups = _groups(seed, family, adjacency)
    rng = random.Random(seed * 991 + 11)
    loadings = [
        {child: rng.uniform(0.6, 1.0) for child in group}
        for group in groups
    ]
    responses = np.zeros((len(sources), NODE_COUNT), dtype=np.float32)
    for index, source in enumerate(sources):
        severity = np.zeros(NODE_COUNT, dtype=np.float32)
        severity[source] = 1.0
        for node in range(NODE_COUNT):
            for target in np.flatnonzero(adjacency[node]):
                target_id = int(target)
                propagated = severity[node] * weights[(node, target_id)]
                if propagated > severity[target_id]:
                    severity[target_id] = propagated
        observed = severity.copy()
        for group_loadings in loadings:
            state = rng.gauss(0.0, 1.0)
            for child, loading in group_loadings.items():
                observed[child] += state * loading
        responses[index] = np.clip(
            observed
            + np.asarray(
                [rng.gauss(0.0, cfg.noise) for _ in range(NODE_COUNT)],
                dtype=np.float32,
            ),
            0.0,
            1.0,
        )
    same = np.asarray(
        [
            1.0
            if any(first in group and second in group for group in groups)
            else 0.0
            for first, second in PAIRS
        ],
        dtype=np.float32,
    )
    return {
        "adjacency": adjacency,
        "sources": np.asarray(sources, dtype=np.int32),
        "responses": responses,
        "same": same,
        "groups": groups,
    }


def generate_hidden_node_data(
    cfg: HiddenNodeConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or HiddenNodeConfig()
    pair_features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    splits: list[str] = []
    families: list[int] = []
    correlation: list[np.ndarray] = []
    groups_all: list[list[list[int]]] = []

    def append(seed: int, family: int, split: str) -> None:
        rng = random.Random(seed * 104_729 + 31)
        sources = list(range(NODE_COUNT))
        while len(sources) < cfg.interventions:
            sources.append(rng.randrange(NODE_COUNT))
        episode = _simulate(seed, family, sources, cfg)
        pair, _ = _pair_features(
            episode["adjacency"],
            episode["sources"],
            episode["responses"],
        )
        pair_features.append(pair)
        labels.append(episode["same"])
        splits.append(split)
        families.append(family)
        correlation.append(_correlation_scores(episode["responses"]))
        groups_all.append(episode["groups"])

    for family in cfg.train_families:
        for offset in range(cfg.train_graphs_per_family):
            append(
                cfg.train_seed_start + family * 1_000 + offset,
                family,
                "train",
            )
    for offset in range(cfg.val_graphs):
        append(cfg.val_seed_start + cfg.val_family * 1_000 + offset, cfg.val_family, "val")
    for offset in range(cfg.test_graphs):
        append(cfg.test_seed_start + cfg.test_family * 1_000 + offset, cfg.test_family, "test")
    return {
        "pair_features": np.stack(pair_features),
        "labels": np.stack(labels),
        "split": np.asarray(splits),
        "family": np.asarray(families, dtype=np.int32),
        "correlation": np.stack(correlation),
        "groups": groups_all,
    }


def _model_features(
    data: dict[str, Any],
    *,
    use_correlation: bool,
) -> np.ndarray:
    features = data["pair_features"].reshape(
        -1, data["pair_features"].shape[-1]
    )
    if not use_correlation:
        return np.asarray(features)
    return np.concatenate(
        [features, data["correlation"].reshape(-1, 1)], axis=1
    )


def _true_labels(groups: list[list[int]]) -> np.ndarray:
    labels = np.full(NODE_COUNT, -1, dtype=np.int32)
    for group_index, group in enumerate(groups):
        for child in group:
            labels[child] = group_index
    next_label = len(groups)
    for node in range(NODE_COUNT):
        if labels[node] < 0:
            labels[node] = next_label
            next_label += 1
    return labels


def _partition_from_scores(
    scores: np.ndarray,
    threshold: float,
) -> tuple[np.ndarray, list[list[int]]]:
    parent = list(range(NODE_COUNT))

    def find(node: int) -> int:
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for index, (first, second) in enumerate(PAIRS):
        if scores[index] >= threshold:
            root_first = find(first)
            root_second = find(second)
            if root_first != root_second:
                parent[root_second] = root_first
    components: dict[int, list[int]] = {}
    for node in range(NODE_COUNT):
        components.setdefault(find(node), []).append(node)
    groups = [group for group in components.values() if len(group) >= 2]
    labels = np.full(NODE_COUNT, -1, dtype=np.int32)
    for group_index, group in enumerate(groups):
        for child in group:
            labels[child] = group_index
    next_label = len(groups)
    for node in range(NODE_COUNT):
        if labels[node] < 0:
            labels[node] = next_label
            next_label += 1
    return labels, groups


def _match_groups(
    predicted: list[list[int]],
    truth: list[list[int]],
) -> tuple[float, float]:
    padded = predicted + [[] for _ in range(len(truth))]
    best_f1 = -1.0
    exact = 0.0
    for permutation in itertools.permutations(
        range(len(padded)), len(truth)
    ):
        f1_scores = []
        exact_match = len(predicted) == len(truth)
        for true_group, predicted_index in zip(truth, permutation, strict=True):
            predicted_group = padded[predicted_index]
            intersection = len(set(predicted_group) & set(true_group))
            denominator = len(predicted_group) + len(true_group)
            f1_scores.append(
                2.0 * intersection / denominator if denominator else 0.0
            )
            exact_match = exact_match and set(predicted_group) == set(true_group)
        mean_f1 = float(np.mean(f1_scores)) if f1_scores else 0.0
        if mean_f1 > best_f1:
            best_f1 = mean_f1
            exact = 1.0 if exact_match else 0.0
        elif mean_f1 == best_f1 and exact_match:
            exact = 1.0
    return max(0.0, best_f1), exact


def _partition_metrics(
    scores: np.ndarray,
    groups: list[list[list[int]]],
    threshold: float,
) -> dict[str, float]:
    from sklearn.metrics import adjusted_rand_score

    aris: list[float] = []
    counts: list[float] = []
    edges: list[float] = []
    exact: list[float] = []
    for episode, truth in enumerate(groups):
        episode_scores = scores[
            episode * PAIR_COUNT : (episode + 1) * PAIR_COUNT
        ]
        labels, predicted = _partition_from_scores(
            episode_scores, threshold
        )
        aris.append(
            float(
                adjusted_rand_score(
                    _true_labels(truth), labels
                )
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
    }


def _select_threshold(
    scores: np.ndarray,
    groups: list[list[list[int]]],
) -> tuple[float, dict[str, float]]:
    best_threshold = 0.5
    best_metrics = _partition_metrics(scores, groups, best_threshold)
    for threshold in np.linspace(0.05, 0.95, 37):
        metrics = _partition_metrics(
            scores, groups, float(threshold)
        )
        if metrics["ari"] > best_metrics["ari"]:
            best_threshold = float(threshold)
            best_metrics = metrics
    return best_threshold, best_metrics


def _evaluate_model(
    data: dict[str, Any],
    kind: str,
    *,
    use_correlation: bool,
) -> dict[str, Any]:
    splits = data["split"]
    train = splits == "train"
    val = splits == "val"
    test = splits == "test"
    features = _model_features(data, use_correlation=use_correlation)
    model = _fit_classifier(
        kind,
        features[np.repeat(train, PAIR_COUNT)],
        data["labels"][train].reshape(-1),
    )
    probabilities = model.predict_proba(features)[:, 1]
    val_scores = probabilities[np.repeat(val, PAIR_COUNT)]
    test_scores = probabilities[np.repeat(test, PAIR_COUNT)]
    val_groups = [
        data["groups"][index] for index in np.flatnonzero(val)
    ]
    test_groups = [
        data["groups"][index] for index in np.flatnonzero(test)
    ]
    threshold, val_partition = _select_threshold(val_scores, val_groups)
    test_partition = _partition_metrics(
        test_scores, test_groups, threshold
    )
    return {
        "kind": kind,
        "threshold": threshold,
        "val": {
            **_score_metrics(
                data["labels"][val].reshape(-1), val_scores
            ),
            **val_partition,
        },
        "test": {
            **_score_metrics(
                data["labels"][test].reshape(-1), test_scores
            ),
            **test_partition,
        },
    }


def _correlation_result(data: dict[str, Any]) -> dict[str, Any]:
    val = data["split"] == "val"
    test = data["split"] == "test"
    val_groups = [data["groups"][i] for i in np.flatnonzero(val)]
    test_groups = [data["groups"][i] for i in np.flatnonzero(test)]
    val_scores = data["correlation"][val].reshape(-1)
    test_scores = data["correlation"][test].reshape(-1)
    threshold, val_partition = _select_threshold(val_scores, val_groups)
    return {
        "threshold": threshold,
        "val": {
            **_score_metrics(
                data["labels"][val].reshape(-1), val_scores
            ),
            **val_partition,
        },
        "test": {
            **_score_metrics(
                data["labels"][test].reshape(-1), test_scores
            ),
            **_partition_metrics(test_scores, test_groups, threshold),
        },
    }


def _prior_result(data: dict[str, Any]) -> dict[str, Any]:
    train = data["split"] == "train"
    test = data["split"] == "test"
    rate = float(data["labels"][train].mean())
    scores = np.full(int(test.sum()) * PAIR_COUNT, rate, dtype=np.float64)
    groups = [data["groups"][i] for i in np.flatnonzero(test)]
    return {
        "threshold": 0.5,
        "test": {
            **_score_metrics(
                data["labels"][test].reshape(-1), scores
            ),
            **_partition_metrics(scores, groups, 0.5),
        },
    }


def _hidden_digest(data: dict[str, Any]) -> str:
    digest_data = {
        key: value for key, value in data.items() if key != "groups"
    }
    digest_data["labels_true"] = np.asarray(
        [_true_labels(groups) for groups in data["groups"]],
        dtype=np.int32,
    )
    return _data_digest(digest_data)


def run_hidden_node(
    cfg: HiddenNodeConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or HiddenNodeConfig()
    before = _frozen_world_hash()
    data = generate_hidden_node_data(cfg)
    replay = generate_hidden_node_data(cfg)
    after = _frozen_world_hash()
    results: dict[str, Any] = {
        "prior": _prior_result(data),
        "correlation": _correlation_result(data),
    }
    for name, kind in (
        ("intervention_logistic", "logistic"),
        ("intervention_gbdt", "gbdt"),
        ("intervention_mlp", "mlp"),
        ("combined_logistic", "logistic"),
        ("combined_gbdt", "gbdt"),
        ("combined_mlp", "mlp"),
    ):
        results[name] = _evaluate_model(
            data,
            kind,
            use_correlation=name.startswith("combined_"),
        )
    combined = ("combined_logistic", "combined_gbdt", "combined_mlp")
    selected_name = max(
        combined,
        key=lambda name: float(results[name]["val"]["ari"]),
    )
    selected = results[selected_name]["test"]
    correlation = results["correlation"]["test"]
    gates = {
        "H1_task_validity": float(correlation["ari"]) >= 0.50,
        "H2_combined_gain": float(selected["ari"])
        >= float(correlation["ari"]) + 0.03,
        "H3_identity_recovery": float(selected["ari"]) >= 0.70,
        "H4_hidden_count": float(selected["count_accuracy"]) >= 0.40,
        "H5_edge_f1": float(selected["edge_f1"]) >= 0.60,
        "H6_exact_identity": float(selected["exact_identity"]) >= 0.25,
        "H7_pair_precision": float(selected["average_precision"]) >= 0.80,
        "H8_replay": _hidden_digest(data) == _hidden_digest(replay),
        "H9_frozen_hash": before == after,
    }
    counts = {
        "train": sorted(
            {
                len(group)
                for index, groups in enumerate(data["groups"])
                if data["split"][index] == "train"
                for group in groups
            }
        ),
        "val": sorted(
            {
                len(data["groups"][int(index)])
                for index in np.flatnonzero(data["split"] == "val")
            }
        ),
        "test": sorted(
            {
                len(data["groups"][int(index)])
                for index in np.flatnonzero(data["split"] == "test")
            }
        ),
    }
    return {
        "task": HIDDEN_NODE_TASK_ID,
        "task_version": HIDDEN_NODE_TASK_VERSION,
        "config": {
            "train_families": list(cfg.train_families),
            "val_family": cfg.val_family,
            "test_family": cfg.test_family,
            "train_graphs_per_family": cfg.train_graphs_per_family,
            "val_graphs": cfg.val_graphs,
            "test_graphs": cfg.test_graphs,
            "train_seed_start": cfg.train_seed_start,
            "val_seed_start": cfg.val_seed_start,
            "test_seed_start": cfg.test_seed_start,
            "interventions": cfg.interventions,
            "noise": cfg.noise,
            "pair_count": PAIR_COUNT,
        },
        "data": {
            "graphs": int(len(data["split"])),
            "train_graphs": int((data["split"] == "train").sum()),
            "val_graphs": int((data["split"] == "val").sum()),
            "test_graphs": int((data["split"] == "test").sum()),
            "candidate_pairs": int(data["labels"].size),
            "positive_rate": float(data["labels"].mean()),
            "hidden_counts": counts,
        },
        "results": results,
        "selected": selected_name,
        "gates": gates,
        "standard": all(gates.values()),
        "challenge": bool(
            gates["H1_task_validity"] and not all(gates.values())
        ),
    }


def write_hidden_node_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "hidden_node_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Hidden-node identity recovery",
        "",
        f"- selected: {report['selected']}",
        f"- graphs: {report['data']['graphs']}",
        f"- positive rate: {report['data']['positive_rate']:.3f}",
        "",
        "| model | threshold | ARI | count | edge F1 | exact | AP |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, result in report["results"].items():
        test = result["test"]
        lines.append(
            f"| {name} | {result['threshold']:.2f} | {test['ari']:.3f} | "
            f"{test['count_accuracy']:.3f} | {test['edge_f1']:.3f} | "
            f"{test['exact_identity']:.3f} | "
            f"{test['average_precision']:.3f} |"
        )
    lines.extend(["", "## Gates", "", "| Gate | Result |", "|---|---|"])
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "hidden_node_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
