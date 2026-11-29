"""Latent-cluster recovery.

Two disjoint hidden confounders each influence three observed nodes. The task
is to recover the two groups, not just pair-level latent edges. A pair-level
classifier scores same-cluster pairs; the top-6 edges are decoded into clusters
and evaluated with adjusted Rand index and exact group recovery.

This is cluster-level latent-structure recovery. Hidden node identities and a
full latent graph are out of scope.
"""

from __future__ import annotations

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
from fabline.harness.root_cause import NODE_COUNT, _graph

LATENT_CLUSTER_TASK_ID = "factory.causal.latent-cluster.v1"
LATENT_CLUSTER_TASK_VERSION = "0.1.0"

GROUPS = 2
GROUP_SIZE = 3
PAIRS = [
    (source, target)
    for source in range(NODE_COUNT)
    for target in range(source + 1, NODE_COUNT)
]


@dataclass(frozen=True)
class LatentClusterConfig:
    train_families: tuple[int, ...] = (0, 1)
    val_family: int = 2
    test_family: int = 3
    train_graphs_per_family: int = 80
    val_graphs: int = 40
    test_graphs: int = 80
    train_seed_start: int = 120_000
    val_seed_start: int = 122_000
    test_seed_start: int = 123_000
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
        if GROUPS * GROUP_SIZE > NODE_COUNT:
            raise ValueError("too many latent children")


def _groups(
    seed: int,
    family: int,
) -> tuple[np.ndarray, dict[tuple[int, int], float], list[list[int]]]:
    adjacency, weights = _graph(seed, family)
    rng = random.Random(seed * 7_919 + 101)
    for _ in range(200):
        nodes = sorted(rng.sample(range(NODE_COUNT), GROUPS * GROUP_SIZE))
        groups = [
            nodes[index * GROUP_SIZE : (index + 1) * GROUP_SIZE]
            for index in range(GROUPS)
        ]
        if all(
            adjacency[first, second] == 0
            and adjacency[second, first] == 0
            for group in groups
            for index, first in enumerate(group)
            for second in group[index + 1 :]
        ):
            break
    return adjacency, weights, groups


def _simulate(
    seed: int,
    family: int,
    sources: list[int],
    cfg: LatentClusterConfig,
) -> dict[str, Any]:
    adjacency, weights, groups = _groups(seed, family)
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


def _correlation_scores(responses: np.ndarray) -> np.ndarray:
    with np.errstate(invalid="ignore", divide="ignore"):
        correlation = np.corrcoef(responses.T)
    correlation = np.nan_to_num(correlation, nan=0.0)
    return np.asarray(
        [abs(correlation[source, target]) for source, target in PAIRS],
        dtype=np.float32,
    )


def generate_latent_cluster_data(
    cfg: LatentClusterConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or LatentClusterConfig()
    features: list[np.ndarray] = []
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
        pair_features, _ = _pair_features(
            episode["adjacency"],
            episode["sources"],
            episode["responses"],
        )
        features.append(pair_features)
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
        append(
            cfg.val_seed_start + cfg.val_family * 1_000 + offset,
            cfg.val_family,
            "val",
        )
    for offset in range(cfg.test_graphs):
        append(
            cfg.test_seed_start + cfg.test_family * 1_000 + offset,
            cfg.test_family,
            "test",
        )
    return {
        "pair_features": np.stack(features),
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


def _cluster_from_scores(scores: np.ndarray, k: int = 6) -> np.ndarray:
    order = np.argsort(-scores)[:k]
    parent = list(range(NODE_COUNT))

    def find(node: int) -> int:
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    def union(first: int, second: int) -> None:
        root_first = find(first)
        root_second = find(second)
        if root_first != root_second:
            parent[root_second] = root_first

    for index in order:
        first, second = PAIRS[int(index)]
        union(first, second)
    return np.asarray([find(node) for node in range(NODE_COUNT)])


def _true_labels(groups: list[list[int]]) -> np.ndarray:
    labels = np.full(NODE_COUNT, -1, dtype=np.int32)
    for group_index, group in enumerate(groups):
        for child in group:
            labels[child] = group_index
    next_label = GROUPS
    for node in range(NODE_COUNT):
        if labels[node] < 0:
            labels[node] = next_label
            next_label += 1
    return labels


def _cluster_metrics(
    scores: np.ndarray,
    groups: list[list[list[int]]],
) -> tuple[float, float]:
    from sklearn.metrics import adjusted_rand_score

    aris: list[float] = []
    exact: list[float] = []
    for episode, episode_groups in enumerate(groups):
        episode_scores = scores[
            episode * PAIR_COUNT : (episode + 1) * PAIR_COUNT
        ]
        predicted = _cluster_from_scores(episode_scores, k=6)
        aris.append(
            float(
                adjusted_rand_score(
                    _true_labels(episode_groups), predicted
                )
            )
        )
        first_group = predicted[episode_groups[0]]
        second_group = predicted[episode_groups[1]]
        exact.append(
            1.0
            if len(set(first_group.tolist())) == 1
            and len(set(second_group.tolist())) == 1
            and first_group[0] != second_group[0]
            else 0.0
        )
    return float(np.mean(aris)), float(np.mean(exact))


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
    result: dict[str, Any] = {"kind": kind}
    for name, mask in (("val", val), ("test", test)):
        probabilities = model.predict_proba(
            features[np.repeat(mask, PAIR_COUNT)]
        )[:, 1]
        pair = _score_metrics(
            data["labels"][mask].reshape(-1),
            probabilities,
        )
        groups = [
            data["groups"][index]
            for index in np.flatnonzero(mask)
        ]
        ari, exact = _cluster_metrics(probabilities, groups)
        result[name] = {
            **pair,
            "ari": ari,
            "exact": exact,
        }
    return result


def _correlation_result(data: dict[str, Any]) -> dict[str, Any]:
    test = data["split"] == "test"
    groups = [
        data["groups"][index] for index in np.flatnonzero(test)
    ]
    scores = data["correlation"][test].reshape(-1)
    result = _score_metrics(
        data["labels"][test].reshape(-1), scores
    )
    ari, exact = _cluster_metrics(scores, groups)
    return {
        "test": {**result, "ari": ari, "exact": exact},
    }


def _prior_result(data: dict[str, Any]) -> dict[str, Any]:
    train = data["split"] == "train"
    test = data["split"] == "test"
    rate = float(data["labels"][train].mean())
    scores = np.full(int(test.sum()) * PAIR_COUNT, rate, dtype=np.float64)
    return {
        "test": {
            **_score_metrics(
                data["labels"][test].reshape(-1), scores
            ),
            "ari": 0.0,
            "exact": 0.0,
        }
    }


def _cluster_digest(data: dict[str, Any]) -> str:
    digest_data = {
        key: value for key, value in data.items() if key != "groups"
    }
    digest_data["groups_flat"] = np.asarray(
        [
            [child for group in groups for child in group]
            for groups in data["groups"]
        ],
        dtype=np.int32,
    )
    return _data_digest(digest_data)


def run_latent_cluster(
    cfg: LatentClusterConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or LatentClusterConfig()
    before = _frozen_world_hash()
    data = generate_latent_cluster_data(cfg)
    replay = generate_latent_cluster_data(cfg)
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
    best_combined = max(
        combined,
        key=lambda name: float(results[name]["val"]["ari"]),
    )
    selected = results[best_combined]["test"]
    correlation = results["correlation"]["test"]
    gates = {
        "H1_task_validity": float(correlation["ari"]) >= 0.50,
        "H2_combined_gain": float(selected["ari"])
        >= float(correlation["ari"]) + 0.03,
        "H3_cluster_recovery": float(selected["ari"]) >= 0.70,
        "H4_exact_groups": float(selected["exact"]) >= 0.55,
        "H5_pair_precision": float(selected["average_precision"]) >= 0.80,
        "H6_calibration": float(selected["ece"]) <= 0.10,
        "H7_replay": _cluster_digest(data) == _cluster_digest(replay),
        "H8_frozen_hash": before == after,
    }
    return {
        "task": LATENT_CLUSTER_TASK_ID,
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
            "groups": GROUPS,
            "group_size": GROUP_SIZE,
            "pair_count": PAIR_COUNT,
        },
        "data": {
            "graphs": int(len(data["split"])),
            "train_graphs": int((data["split"] == "train").sum()),
            "val_graphs": int((data["split"] == "val").sum()),
            "test_graphs": int((data["split"] == "test").sum()),
            "candidate_pairs": int(data["labels"].size),
            "positive_rate": float(data["labels"].mean()),
        },
        "results": results,
        "selected": best_combined,
        "gates": gates,
        "challenge": bool(
            gates["H1_task_validity"]
            and not (
                gates["H2_combined_gain"]
                and gates["H3_cluster_recovery"]
                and gates["H4_exact_groups"]
                and gates["H5_pair_precision"]
                and gates["H6_calibration"]
            )
        ),
    }


def write_latent_cluster_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "latent_cluster_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Latent-cluster recovery",
        "",
        f"- task: `{report['task']}`",
        f"- interventions: {report['config']['interventions']}; "
        f"groups: {report['config']['groups']} "
        f"x {report['config']['group_size']} children",
        f"- graphs: {report['data']['graphs']} "
        f"({report['data']['train_graphs']} train, "
        f"{report['data']['val_graphs']} val, "
        f"{report['data']['test_graphs']} test)",
        "",
        "| model | val ARI | test ARI | exact | pair AUROC | pair AP | pair ECE |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        val = row.get("val", {})
        test = row["test"]
        lines.append(
            f"| {name} | "
            f"{float(val.get('ari', float('nan'))):.3f} | "
            f"{float(test['ari']):.3f} | "
            f"{float(test['exact']):.3f} | "
            f"{float(test['auroc']):.3f} | "
            f"{float(test['average_precision']):.3f} | "
            f"{float(test['ece']):.3f} |"
        )
    lines.extend(
        [
            "",
            f"- selected model: {report['selected']}",
            "",
            "## Gates",
            "",
            "| Gate | Result |",
            "|---|---|",
        ]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "latent_cluster_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
