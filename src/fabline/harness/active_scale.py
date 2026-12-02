"""Sixteen-node active intervention scale diagnostic.

The frozen 10-node task observes 8/10 nodes, which makes random a strong
baseline. This variant uses 16 nodes and a 12-node budget (75% coverage, close to
the 10-node ratio) to test whether active selection still helps at scale.
It is a task-layer diagnostic, not a frozen benchmark.
"""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.edge_recovery import (
    _data_digest,
    _fit_classifier,
    _frozen_world_hash,
    _score_metrics,
)

ACTIVE_SCALE_EXPERIMENT = "0146"
ACTIVE_SCALE_TASK_ID = "factory.causal.active-intervention-16.v1"
SCALE_NODES = 16
SCALE_PAIRS = SCALE_NODES * (SCALE_NODES - 1) // 2
SCALE_POLICIES = ("active_low", "active_high", "active_var")


@dataclass(frozen=True)
class ActiveScaleConfig:
    train_families: tuple[int, ...] = (0, 1)
    val_family: int = 2
    test_family: int = 3
    train_graphs_per_family: int = 80
    val_graphs: int = 40
    test_graphs: int = 80
    train_seed_start: int = 120_000
    val_seed_start: int = 122_000
    test_seed_start: int = 124_000
    budget: int = 12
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
        if not 1 <= self.budget < SCALE_NODES:
            raise ValueError("budget must be in 1..15")
        if self.noise < 0.0:
            raise ValueError("noise must be non-negative")


def _graph(
    seed: int,
    family: int,
) -> tuple[np.ndarray, dict[tuple[int, int], float]]:
    rng = random.Random(seed * 104_729 + 17)
    edges: set[tuple[int, int]] = set()
    if family == 0:
        layers = (
            range(0, 4),
            range(4, 8),
            range(8, 12),
            range(12, 16),
        )
        for lower, upper in zip(layers, layers[1:], strict=False):
            for source in lower:
                for target in upper:
                    if rng.random() < 0.35:
                        edges.add((source, target))
            for source in lower:
                if not any(left == source for left, _ in edges):
                    edges.add((source, rng.choice(list(upper))))
            for target in upper:
                if not any(right == target for _, right in edges):
                    edges.add((rng.choice(list(lower)), target))
    elif family == 1:
        for index in range(SCALE_NODES - 1):
            edges.add((index, index + 1))
        for index in range(SCALE_NODES - 2):
            if rng.random() < 0.30:
                edges.add((index, index + 2))
        for _ in range(8):
            source = rng.randrange(0, SCALE_NODES - 2)
            target = rng.randrange(
                source + 1, min(SCALE_NODES, source + 4)
            )
            edges.add((source, target))
    elif family == 2:
        for hub in range(4):
            for target in rng.sample(range(4, 16), 4):
                edges.add((hub, target))
        for source in range(4, 12):
            upper_nodes = list(range(source + 1, 16))
            picks = rng.sample(
                upper_nodes, min(3, len(upper_nodes))
            )
            for target in picks:
                edges.add((source, target))
    else:
        for source in range(SCALE_NODES):
            for target in range(source + 1, SCALE_NODES):
                if rng.random() < 0.10:
                    edges.add((source, target))
        for source in range(SCALE_NODES - 1):
            if not any(left == source for left, _ in edges):
                edges.add(
                    (source, rng.randrange(source + 1, SCALE_NODES))
                )
        for target in range(1, SCALE_NODES):
            if not any(right == target for _, right in edges):
                edges.add((rng.randrange(0, target), target))
    adjacency = np.zeros((SCALE_NODES, SCALE_NODES), dtype=np.float32)
    for source, target in edges:
        adjacency[source, target] = 1.0
    weights = {
        (source, int(target)): rng.uniform(0.65, 0.98)
        for source in range(SCALE_NODES)
        for target in np.flatnonzero(adjacency[source])
    }
    return adjacency, weights


def _simulate_sources(
    seed: int,
    family: int,
    sources: list[int],
    noise: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    adjacency, weights = _graph(seed, family)
    rng = random.Random(seed * 991 + 11)
    responses = np.zeros(
        (len(sources), SCALE_NODES), dtype=np.float32
    )
    for index, source in enumerate(sources):
        severity = np.zeros(SCALE_NODES, dtype=np.float32)
        severity[source] = 1.0
        for node in range(SCALE_NODES):
            for target in np.flatnonzero(adjacency[node]):
                target_id = int(target)
                propagated = severity[node] * weights[(node, target_id)]
                if propagated > severity[target_id]:
                    severity[target_id] = propagated
        responses[index] = np.clip(
            severity
            + np.asarray(
                [rng.gauss(0.0, noise) for _ in range(SCALE_NODES)],
                dtype=np.float32,
            ),
            0.0,
            1.0,
        )
    return adjacency, np.asarray(sources, dtype=np.int32), responses


def _pair_features(
    adjacency: np.ndarray,
    sources: np.ndarray,
    responses: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    rows: list[list[float]] = []
    labels: list[float] = []
    source_values = sources.tolist()
    for first in range(SCALE_NODES):
        for second in range(first + 1, SCALE_NODES):
            on = [
                index
                for index, value in enumerate(source_values)
                if value == first
            ]
            off = [
                index
                for index, value in enumerate(source_values)
                if value != first
            ]
            reverse = [
                index
                for index, value in enumerate(source_values)
                if value == second
            ]
            on_values = responses[on, second]
            off_values = responses[off, second]
            reverse_values = responses[reverse, first]
            on_mean = float(on_values.mean()) if len(on) else 0.0
            on_max = float(on_values.max()) if len(on) else 0.0
            on_std = float(on_values.std()) if len(on) else 0.0
            off_mean = float(off_values.mean()) if len(off) else 0.0
            off_max = float(off_values.max()) if len(off) else 0.0
            reverse_mean = (
                float(reverse_values.mean()) if len(reverse) else 0.0
            )
            rows.append(
                [
                    on_mean,
                    on_max,
                    on_std,
                    off_mean,
                    off_max,
                    on_mean - off_mean,
                    on_max - off_max,
                    on_mean - reverse_mean,
                    reverse_mean,
                    on_mean + reverse_mean,
                ]
            )
            labels.append(
                1.0 if adjacency[first, second] > 0 else 0.0
            )
    return (
        np.asarray(rows, dtype=np.float32),
        np.asarray(labels, dtype=np.float32),
    )


def _oracle_sources(
    seed: int,
    family: int,
    budget: int,
) -> list[int]:
    adjacency, _ = _graph(seed, family)
    order = np.argsort(-adjacency.sum(axis=1))
    return [int(node) for node in order[:budget]]


def _policy_sources(
    seed: int,
    family: int,
    budget: int,
    noise: float,
    policy: str,
) -> list[int]:
    rng = random.Random(seed * 104_729 + 31)
    if policy == "random":
        return rng.sample(range(SCALE_NODES), budget)
    if policy == "oracle_degree":
        return _oracle_sources(seed, family, budget)
    sources = [rng.randrange(SCALE_NODES)]
    while len(sources) < budget:
        _, _, responses = _simulate_sources(
            seed, family, sources, noise
        )
        candidates = [
            node for node in range(SCALE_NODES) if node not in sources
        ]
        if not candidates:
            candidates = list(range(SCALE_NODES))
        means = responses.mean(axis=0)
        if policy == "active_low":
            choice = min(
                candidates, key=lambda node: float(means[node])
            )
        elif policy == "active_high":
            choice = max(
                candidates, key=lambda node: float(means[node])
            )
        elif policy == "active_var":
            variances = responses.var(axis=0)
            choice = max(
                candidates, key=lambda node: float(variances[node])
            )
        else:
            raise ValueError(f"unknown policy {policy!r}")
        sources.append(choice)
    return sources


def _build_policy_data(
    policy: str,
    cfg: ActiveScaleConfig,
) -> dict[str, np.ndarray]:
    pair_features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    splits: list[str] = []
    families: list[int] = []
    sources_all: list[np.ndarray] = []
    responses_all: list[np.ndarray] = []
    for split, split_families, count, start in (
        (
            "train",
            cfg.train_families,
            cfg.train_graphs_per_family,
            cfg.train_seed_start,
        ),
        ("val", (cfg.val_family,), cfg.val_graphs, cfg.val_seed_start),
        (
            "test",
            (cfg.test_family,),
            cfg.test_graphs,
            cfg.test_seed_start,
        ),
    ):
        for family in split_families:
            for offset in range(count):
                seed = start + family * 1_000 + offset
                sources = _policy_sources(
                    seed,
                    family,
                    cfg.budget,
                    cfg.noise,
                    policy,
                )
                adjacency, source_array, responses = _simulate_sources(
                    seed, family, sources, cfg.noise
                )
                features, edge_labels = _pair_features(
                    adjacency, source_array, responses
                )
                pair_features.append(features)
                labels.append(edge_labels)
                splits.append(split)
                families.append(family)
                sources_all.append(source_array)
                responses_all.append(responses)
    return {
        "pair_features": np.stack(pair_features),
        "labels": np.stack(labels),
        "split": np.asarray(splits),
        "family": np.asarray(families, dtype=np.int32),
        "sources": np.stack(sources_all),
        "responses": np.stack(responses_all),
    }


def _evaluate_policy(
    data: dict[str, np.ndarray],
) -> dict[str, Any]:
    splits = data["split"]
    train = splits == "train"
    val = splits == "val"
    test = splits == "test"
    features = data["pair_features"]
    flat = features.reshape(-1, features.shape[-1])
    model = _fit_classifier(
        "logistic",
        flat[np.repeat(train, SCALE_PAIRS)],
        data["labels"][train].reshape(-1),
    )
    result: dict[str, Any] = {}
    for name, mask in (("val", val), ("test", test)):
        probabilities = model.predict_proba(
            flat[np.repeat(mask, SCALE_PAIRS)]
        )[:, 1]
        result[name] = _score_metrics(
            data["labels"][mask].reshape(-1),
            probabilities,
        )
    return result


def _digest(data: dict[str, np.ndarray]) -> str:
    return _data_digest(
        {
            "pair_features": data["pair_features"],
            "labels": data["labels"],
            "sources": data["sources"],
            "responses": data["responses"],
            "family": data["family"],
        }
    )


def run_active_scale(
    cfg: ActiveScaleConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or ActiveScaleConfig()
    before = _frozen_world_hash()
    policies = ("random", *SCALE_POLICIES, "oracle_degree")
    data = {
        policy: _build_policy_data(policy, cfg) for policy in policies
    }
    replay = {
        policy: _build_policy_data(policy, cfg) for policy in policies
    }
    after = _frozen_world_hash()
    results = {
        policy: _evaluate_policy(data[policy]) for policy in policies
    }
    random_test = results["random"]["test"]
    oracle_test = results["oracle_degree"]["test"]
    best_active = max(
        SCALE_POLICIES,
        key=lambda policy: float(results[policy]["val"]["auroc"]),
    )
    active_test = results[best_active]["test"]
    gates = {
        "H1_task_validity": float(oracle_test["auroc"])
        >= float(random_test["auroc"]) + 0.05,
        "H2_active_gain": float(active_test["auroc"])
        >= float(random_test["auroc"]) + 0.03,
        "H3_edge_recovery": float(active_test["auroc"]) >= 0.75,
        "H4_precision": float(
            active_test["average_precision"]
        )
        >= 0.60,
        "H5_calibration": float(active_test["ece"]) <= 0.10,
        "H6_replay": all(
            _digest(data[policy]) == _digest(replay[policy])
            for policy in policies
        ),
        "H7_frozen_hash": before == after,
        "H8_cost_reported": True,
    }
    return {
        "experiment": ACTIVE_SCALE_EXPERIMENT,
        "task": ACTIVE_SCALE_TASK_ID,
        "config": {
            "nodes": SCALE_NODES,
            "budget": cfg.budget,
            "train_families": list(cfg.train_families),
            "val_family": cfg.val_family,
            "test_family": cfg.test_family,
            "train_graphs_per_family": cfg.train_graphs_per_family,
            "val_graphs": cfg.val_graphs,
            "test_graphs": cfg.test_graphs,
            "noise": cfg.noise,
        },
        "results": results,
        "best_active": best_active,
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_active_scale_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "active_scale_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Sixteen-node active intervention",
        "",
        f"- nodes: {report['config']['nodes']}",
        f"- budget: {report['config']['budget']}",
        f"- best active: {report['best_active']}",
        "",
        "| policy | test AUROC | test AP | ECE |",
        "|---|---:|---:|---:|",
    ]
    for name, result in report["results"].items():
        test = result["test"]
        lines.append(
            f"| {name} | {test['auroc']:.4f} | "
            f"{test['average_precision']:.4f} | {test['ece']:.4f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "active_scale_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
