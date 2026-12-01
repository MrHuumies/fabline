"""Overlapping hidden-children audit.

Hidden confounders may share observed children, so a partition decoder cannot
recover the full hidden-to-observed graph. Pair scores are decoded with maximal
cliques; edge F1, hidden count, and exact bipartite recovery are reported.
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

HIDDEN_OVERLAP_EXPERIMENT = "0136"
HIDDEN_OVERLAP_TASK_ID = "factory.causal.hidden-overlap.v1"
PAIRS = [
    (source, target)
    for source in range(NODE_COUNT)
    for target in range(source + 1, NODE_COUNT)
]


@dataclass(frozen=True)
class HiddenOverlapConfig:
    train_families: tuple[int, ...] = (0, 1)
    val_family: int = 2
    test_family: int = 3
    train_graphs_per_family: int = 80
    val_graphs: int = 40
    test_graphs: int = 80
    train_seed_start: int = 150_000
    val_seed_start: int = 152_000
    test_seed_start: int = 153_000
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
        if self.interventions < NODE_COUNT:
            raise ValueError("each node must be intervened at least once")
        if self.noise < 0.0:
            raise ValueError("noise must be non-negative")


def _hidden_count(family: int) -> int:
    return {0: 2, 1: 2, 2: 3, 3: 4}.get(family, 2)


def _sets(
    seed: int,
    family: int,
    adjacency: np.ndarray,
) -> list[list[int]]:
    rng = random.Random(seed * 7_919 + 311)
    count = _hidden_count(family)
    sets: list[list[int]] = []
    for _ in range(500):
        sets = []
        for _hidden in range(count):
            size = rng.choice((2, 2, 3, 3, 4))
            sets.append(sorted(rng.sample(range(NODE_COUNT), size)))
        if len({tuple(group) for group in sets}) < count:
            continue
        if len(set().union(*sets)) > NODE_COUNT - 1:
            continue
        if any(
            adjacency[first, second]
            or adjacency[second, first]
            for group in sets
            for first, second in itertools.combinations(group, 2)
        ):
            continue
        return sets
    return sets


def _simulate(
    seed: int,
    family: int,
    sources: list[int],
    config: HiddenOverlapConfig,
) -> dict[str, Any]:
    adjacency, weights = _graph(seed, family)
    groups = _sets(seed, family, adjacency)
    rng = random.Random(seed * 991 + 17)
    loadings = [
        {child: rng.uniform(0.6, 1.0) for child in group}
        for group in groups
    ]
    responses = np.zeros((len(sources), NODE_COUNT), dtype=np.float32)
    severity_rows = np.zeros((len(sources), NODE_COUNT), dtype=np.float32)
    residual_rows = np.zeros((len(sources), NODE_COUNT), dtype=np.float32)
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
        raw = observed + np.asarray(
            [rng.gauss(0.0, config.noise) for _ in range(NODE_COUNT)],
            dtype=np.float32,
        )
        responses[index] = np.clip(raw, 0.0, 1.0)
        severity_rows[index] = severity
        residual_rows[index] = raw - severity
    shared = np.asarray(
        [
            1.0
            if any(first in group and second in group for group in groups)
            else 0.0
            for first, second in PAIRS
        ],
        dtype=np.float32,
    )
    bipartite = np.zeros((4, NODE_COUNT), dtype=np.int8)
    for group_index, group in enumerate(groups):
        for child in group:
            bipartite[group_index, child] = 1
    return {
        "adjacency": adjacency,
        "sources": np.asarray(sources, dtype=np.int32),
        "responses": responses,
        "shared": shared,
        "groups": groups,
        "bipartite": bipartite,
        "severity": severity_rows,
        "residual": residual_rows,
    }


def generate_hidden_overlap_data(
    config: HiddenOverlapConfig | None = None,
) -> dict[str, Any]:
    config = config or HiddenOverlapConfig()
    pair_features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    splits: list[str] = []
    families: list[int] = []
    correlation: list[np.ndarray] = []
    groups_all: list[list[list[int]]] = []
    bipartite: list[np.ndarray] = []

    def append(seed: int, family: int, split: str) -> None:
        rng = random.Random(seed * 104_729 + 37)
        sources = list(range(NODE_COUNT))
        while len(sources) < config.interventions:
            sources.append(rng.randrange(NODE_COUNT))
        episode = _simulate(seed, family, sources, config)
        pair, _ = _pair_features(
            episode["adjacency"],
            episode["sources"],
            episode["responses"],
        )
        pair_features.append(pair)
        labels.append(episode["shared"])
        splits.append(split)
        families.append(family)
        correlation.append(_correlation_scores(episode["responses"]))
        groups_all.append(episode["groups"])
        bipartite.append(episode["bipartite"])

    for family in config.train_families:
        for offset in range(config.train_graphs_per_family):
            append(
                config.train_seed_start + family * 1_000 + offset,
                family,
                "train",
            )
    for offset in range(config.val_graphs):
        append(
            config.val_seed_start + config.val_family * 1_000 + offset,
            config.val_family,
            "val",
        )
    for offset in range(config.test_graphs):
        append(
            config.test_seed_start + config.test_family * 1_000 + offset,
            config.test_family,
            "test",
        )
    return {
        "pair_features": np.stack(pair_features),
        "labels": np.stack(labels),
        "split": np.asarray(splits),
        "family": np.asarray(families, dtype=np.int32),
        "correlation": np.stack(correlation),
        "groups": groups_all,
        "bipartite": np.stack(bipartite),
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


def _maximal_cliques(adjacency: dict[int, set[int]], nodes: list[int]) -> list[list[int]]:
    cliques: list[list[int]] = []

    def bron_kerbosch(
        current: set[int],
        candidates: set[int],
        excluded: set[int],
    ) -> None:
        if not candidates and not excluded:
            if len(current) >= 2:
                cliques.append(sorted(current))
            return
        pivot = max(
            candidates | excluded,
            key=lambda node: len(adjacency[node] & candidates),
            default=None,
        )
        blocked = adjacency[pivot] if pivot is not None else set()
        for node in list(candidates - blocked):
            bron_kerbosch(
                current | {node},
                candidates & adjacency[node],
                excluded & adjacency[node],
            )
            candidates.remove(node)
            excluded.add(node)

    bron_kerbosch(set(), set(nodes), set())
    return cliques


def _cliques_from_scores(scores: np.ndarray, threshold: float) -> list[list[int]]:
    nodes = [
        node
        for node in range(NODE_COUNT)
        if any(
            scores[PAIRS.index((min(node, other), max(node, other)))] >= threshold
            for other in range(NODE_COUNT)
            if other != node
        )
    ]
    adjacency = {
        node: {
            other
            for other in nodes
            if other != node
            and scores[PAIRS.index((min(node, other), max(node, other)))]
            >= threshold
        }
        for node in nodes
    }
    return _maximal_cliques(adjacency, nodes)


def _match_metrics(
    predicted: list[list[int]],
    truth: list[list[int]],
) -> tuple[float, float, float]:
    padded = predicted + [[] for _ in range(len(truth))]
    best_f1 = -1.0
    best_exact = 0.0
    for permutation in itertools.permutations(
        range(len(padded)), len(truth)
    ):
        f1_scores: list[float] = []
        exact = len(predicted) == len(truth)
        for true_group, predicted_index in zip(truth, permutation, strict=True):
            predicted_group = padded[predicted_index]
            intersection = len(set(predicted_group) & set(true_group))
            denominator = len(predicted_group) + len(true_group)
            f1_scores.append(
                2.0 * intersection / denominator if denominator else 0.0
            )
            exact = exact and set(predicted_group) == set(true_group)
        mean_f1 = float(np.mean(f1_scores)) if f1_scores else 0.0
        if mean_f1 > best_f1:
            best_f1 = mean_f1
            best_exact = 1.0 if exact else 0.0
    return max(0.0, best_f1), best_exact, 1.0 if len(predicted) == len(truth) else 0.0


def _clique_metrics(
    scores: np.ndarray,
    groups: list[list[list[int]]],
    threshold: float,
) -> dict[str, float]:
    f1s: list[float] = []
    exacts: list[float] = []
    counts: list[float] = []
    predicted_counts: list[float] = []
    for episode, truth in enumerate(groups):
        episode_scores = scores[
            episode * PAIR_COUNT : (episode + 1) * PAIR_COUNT
        ]
        predicted = _cliques_from_scores(episode_scores, threshold)
        f1, exact, count = _match_metrics(predicted, truth)
        f1s.append(f1)
        exacts.append(exact)
        counts.append(count)
        predicted_counts.append(float(len(predicted)))
    return {
        "edge_f1": float(np.mean(f1s)),
        "exact_bipartite": float(np.mean(exacts)),
        "count_accuracy": float(np.mean(counts)),
        "predicted_cliques": float(np.mean(predicted_counts)),
    }


def _select_threshold(
    scores: np.ndarray,
    groups: list[list[list[int]]],
) -> tuple[float, dict[str, float]]:
    best_threshold = 0.5
    best_metrics = _clique_metrics(scores, groups, best_threshold)
    best_f1 = best_metrics["edge_f1"]
    for threshold in np.linspace(0.10, 0.90, 33):
        metrics = _clique_metrics(scores, groups, float(threshold))
        if metrics["edge_f1"] > best_f1:
            best_threshold = float(threshold)
            best_metrics = metrics
            best_f1 = metrics["edge_f1"]
    return best_threshold, best_metrics


def _evaluate_model(
    data: dict[str, Any],
    kind: str,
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
    threshold, val_metrics = _select_threshold(val_scores, val_groups)
    return {
        "kind": kind,
        "threshold": threshold,
        "val": {
            **_score_metrics(
                data["labels"][val].reshape(-1), val_scores
            ),
            **val_metrics,
        },
        "test": {
            **_score_metrics(
                data["labels"][test].reshape(-1), test_scores
            ),
            **_clique_metrics(test_scores, test_groups, threshold),
        },
    }


def _correlation_result(data: dict[str, Any]) -> dict[str, Any]:
    val = data["split"] == "val"
    test = data["split"] == "test"
    val_groups = [data["groups"][i] for i in np.flatnonzero(val)]
    test_groups = [data["groups"][i] for i in np.flatnonzero(test)]
    val_scores = data["correlation"][val].reshape(-1)
    test_scores = data["correlation"][test].reshape(-1)
    threshold, val_metrics = _select_threshold(val_scores, val_groups)
    return {
        "threshold": threshold,
        "val": {
            **_score_metrics(
                data["labels"][val].reshape(-1), val_scores
            ),
            **val_metrics,
        },
        "test": {
            **_score_metrics(
                data["labels"][test].reshape(-1), test_scores
            ),
            **_clique_metrics(test_scores, test_groups, threshold),
        },
    }


def _overlap_digest(data: dict[str, Any]) -> str:
    digest_data = {
        key: value
        for key, value in data.items()
        if key not in ("groups",)
    }
    digest_data["bipartite"] = data["bipartite"].reshape(
        len(data["split"]), -1
    )
    return _data_digest(digest_data)


def run_hidden_overlap(
    config: HiddenOverlapConfig | None = None,
) -> dict[str, Any]:
    config = config or HiddenOverlapConfig()
    before = _frozen_world_hash()
    data = generate_hidden_overlap_data(config)
    replay = generate_hidden_overlap_data(config)
    after = _frozen_world_hash()
    results: dict[str, Any] = {"correlation": _correlation_result(data)}
    for name, kind in (
        ("combined_logistic", "logistic"),
        ("combined_gbdt", "gbdt"),
        ("combined_mlp", "mlp"),
    ):
        results[name] = _evaluate_model(data, kind)
    combined = ("combined_logistic", "combined_gbdt", "combined_mlp")
    selected_name = max(
        combined,
        key=lambda name: float(results[name]["val"]["edge_f1"]),
    )
    selected = results[selected_name]["test"]
    overlap_rate = float(
        np.mean(
            [
                len({child for group in groups for child in group})
                < sum(len(group) for group in groups)
                for groups in data["groups"]
            ]
        )
    )
    expected_graphs = (
        len(config.train_families) * config.train_graphs_per_family
        + config.val_graphs
        + config.test_graphs
    )
    gates = {
        "H1_data_valid": (
            len(data["split"]) == expected_graphs
            and overlap_rate >= 0.50
            and len({tuple(group) for groups in data["groups"] for group in groups})
            > 0
        ),
        "H2_pair_precision": selected["average_precision"] >= 0.55,
        "H3_edge_f1": selected["edge_f1"] >= 0.60,
        "H4_hidden_count": selected["count_accuracy"] >= 0.30,
        "H5_exact_bipartite": selected["exact_bipartite"] >= 0.10,
        "H6_replay_hash": (
            _overlap_digest(data) == _overlap_digest(replay)
            and before == after
        ),
        "H7_reported": True,
    }
    return {
        "experiment": HIDDEN_OVERLAP_EXPERIMENT,
        "task": HIDDEN_OVERLAP_TASK_ID,
        "config": {
            "train_families": list(config.train_families),
            "val_family": config.val_family,
            "test_family": config.test_family,
            "train_graphs_per_family": config.train_graphs_per_family,
            "val_graphs": config.val_graphs,
            "test_graphs": config.test_graphs,
            "train_seed_start": config.train_seed_start,
            "val_seed_start": config.val_seed_start,
            "test_seed_start": config.test_seed_start,
            "interventions": config.interventions,
            "noise": config.noise,
        },
        "data": {
            "graphs": int(len(data["split"])),
            "train_graphs": int((data["split"] == "train").sum()),
            "val_graphs": int((data["split"] == "val").sum()),
            "test_graphs": int((data["split"] == "test").sum()),
            "positive_rate": float(data["labels"].mean()),
            "overlap_rate": overlap_rate,
            "hidden_counts": {
                "train": sorted(
                    {
                        len(groups)
                        for index, groups in enumerate(data["groups"])
                        if data["split"][index] == "train"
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
            },
        },
        "results": results,
        "selected": selected_name,
        "gates": gates,
        "standard": all(gates.values()),
        "challenge": bool(gates["H1_data_valid"] and not all(gates.values())),
    }


def write_hidden_overlap_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "hidden_overlap_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Overlapping hidden-children audit",
        "",
        f"- selected: {report['selected']}",
        f"- graphs: {report['data']['graphs']}",
        f"- overlap rate: {report['data']['overlap_rate']:.3f}",
        "",
        "| model | edge F1 | exact | count | pair AP |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, result in report["results"].items():
        test = result["test"]
        lines.append(
            f"| {name} | {test['edge_f1']:.3f} | "
            f"{test['exact_bipartite']:.3f} | "
            f"{test['count_accuracy']:.3f} | "
            f"{test['average_precision']:.3f} |"
        )
    lines.extend(["", "## Gates", "", "| Gate | Result |", "|---|---|"])
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "hidden_overlap_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
