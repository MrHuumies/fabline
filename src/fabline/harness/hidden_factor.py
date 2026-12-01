"""Factor/NMF audit for overlapping hidden children.

Low-rank methods can recover latent factors in principle, but observed DAG
propagation and overlapping child sets may defeat them. This audit compares PCA,
factor analysis, and NMF against the 0136 clique decoder on the same data.
"""

from __future__ import annotations

import json
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.edge_recovery import (
    PAIR_COUNT,
    _data_digest,
    _frozen_world_hash,
)
from fabline.harness.hidden_overlap import (
    HiddenOverlapConfig,
    _cliques_from_scores,
    _match_metrics,
    _select_threshold,
    _simulate,
)
from fabline.harness.latent_cluster import _correlation_scores
from fabline.harness.root_cause import NODE_COUNT

HIDDEN_FACTOR_EXPERIMENT = "0137"


@dataclass(frozen=True)
class HiddenFactorConfig:
    data: HiddenOverlapConfig = HiddenOverlapConfig()
    k_min: int = 2
    k_max: int = 4

    def __post_init__(self) -> None:
        if self.k_min < 2 or self.k_max < self.k_min:
            raise ValueError("invalid factor k range")


def _generate_data(config: HiddenFactorConfig) -> dict[str, Any]:
    data = config.data
    responses: list[np.ndarray] = []
    correlation: list[np.ndarray] = []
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
        responses.append(episode["responses"])
        correlation.append(_correlation_scores(episode["responses"]))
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
        "responses": np.stack(responses),
        "correlation": np.stack(correlation),
        "groups": groups_all,
        "bipartite": np.stack(bipartite),
        "split": np.asarray(splits),
        "family": np.asarray(families, dtype=np.int32),
    }


def _pca_loadings(responses: np.ndarray, k: int) -> np.ndarray:
    centered = responses - responses.mean(axis=0)
    _, _, right = np.linalg.svd(centered, full_matrices=False)
    return right[:k]


def _factor_loadings(responses: np.ndarray, k: int) -> np.ndarray:
    from sklearn.decomposition import FactorAnalysis

    model = FactorAnalysis(n_components=k, random_state=0)
    model.fit(responses - responses.mean(axis=0))
    return np.asarray(model.components_)


def _nmf_loadings(responses: np.ndarray, k: int) -> np.ndarray:
    from sklearn.decomposition import NMF

    model = NMF(
        n_components=k,
        random_state=0,
        max_iter=500,
        init="nndsvda",
    )
    model.fit(np.clip(responses, 0.0, None))
    return np.asarray(model.components_)


def _estimate_k(responses: np.ndarray, config: HiddenFactorConfig) -> int:
    centered = responses - responses.mean(axis=0)
    eigenvalues = np.linalg.eigvalsh(np.cov(centered, rowvar=False))[::-1]
    best_k = config.k_min
    best_gap = -1.0
    for k in range(config.k_min, config.k_max + 1):
        gap = float(eigenvalues[k - 1] - eigenvalues[k])
        if gap > best_gap:
            best_gap = gap
            best_k = k
    return best_k


def _groups_from_loadings(
    loadings: np.ndarray,
    threshold: float,
) -> list[list[int]]:
    groups: list[list[int]] = []
    for row in loadings:
        group = [
            index
            for index, value in enumerate(np.abs(row))
            if value >= threshold
        ]
        if len(group) >= 2:
            groups.append(sorted(group))
    return groups


def _prepare_loadings(
    loader: Any,
    data: dict[str, Any],
    config: HiddenFactorConfig,
    *,
    oracle_k: bool,
) -> list[tuple[np.ndarray, list[list[int]]]]:
    prepared: list[tuple[np.ndarray, list[list[int]]]] = []
    for responses, truth in zip(
        data["responses"], data["groups"], strict=True
    ):
        k = len(truth) if oracle_k else _estimate_k(responses, config)
        prepared.append((loader(responses, k), truth))
    return prepared


def _metrics_from_loadings(
    prepared: list[tuple[np.ndarray, list[list[int]]]],
    threshold: float,
) -> dict[str, float]:
    f1s: list[float] = []
    exacts: list[float] = []
    counts: list[float] = []
    for loadings, truth in prepared:
        predicted = _groups_from_loadings(loadings, threshold)
        f1, exact, count = _match_metrics(predicted, truth)
        f1s.append(f1)
        exacts.append(exact)
        counts.append(count)
    return {
        "edge_f1": float(np.mean(f1s)),
        "exact_bipartite": float(np.mean(exacts)),
        "count_accuracy": float(np.mean(counts)),
    }


def _select_threshold_from_loadings(
    prepared: list[tuple[np.ndarray, list[list[int]]]],
) -> tuple[float, dict[str, float]]:
    best_threshold = 0.2
    best_metrics = _metrics_from_loadings(prepared, best_threshold)
    best_f1 = best_metrics["edge_f1"]
    for threshold in np.linspace(0.05, 0.95, 37):
        metrics = _metrics_from_loadings(prepared, float(threshold))
        if metrics["edge_f1"] > best_f1:
            best_threshold = float(threshold)
            best_metrics = metrics
            best_f1 = metrics["edge_f1"]
    return best_threshold, best_metrics


def _clique_result(data: dict[str, Any]) -> dict[str, float]:
    val = data["split"] == "val"
    test = data["split"] == "test"
    val_groups = [data["groups"][i] for i in np.flatnonzero(val)]
    test_groups = [data["groups"][i] for i in np.flatnonzero(test)]
    val_scores = data["correlation"][val].reshape(-1)
    test_scores = data["correlation"][test].reshape(-1)
    threshold, _ = _select_threshold(val_scores, val_groups)
    f1s: list[float] = []
    exacts: list[float] = []
    counts: list[float] = []
    for index, truth in enumerate(test_groups):
        scores = test_scores[
            index * PAIR_COUNT : (index + 1) * PAIR_COUNT
        ]
        predicted = _cliques_from_scores(scores, threshold)
        f1, exact, count = _match_metrics(predicted, truth)
        f1s.append(f1)
        exacts.append(exact)
        counts.append(count)
    return {
        "threshold": threshold,
        "edge_f1": float(np.mean(f1s)),
        "exact_bipartite": float(np.mean(exacts)),
        "count_accuracy": float(np.mean(counts)),
    }


def _factor_digest(data: dict[str, Any]) -> str:
    return _data_digest(
        {
            "responses": data["responses"],
            "bipartite": data["bipartite"].reshape(len(data["split"]), -1),
            "split": data["split"],
        }
    )


def run_hidden_factor(
    config: HiddenFactorConfig | None = None,
) -> dict[str, Any]:
    config = config or HiddenFactorConfig()
    before = _frozen_world_hash()
    data = _generate_data(config)
    replay = _generate_data(config)
    after = _frozen_world_hash()
    val = {
        "responses": data["responses"][data["split"] == "val"],
        "groups": [
            data["groups"][i]
            for i in np.flatnonzero(data["split"] == "val")
        ],
    }
    test = {
        "responses": data["responses"][data["split"] == "test"],
        "groups": [
            data["groups"][i]
            for i in np.flatnonzero(data["split"] == "test")
        ],
    }
    loaders = {
        "pca": _pca_loadings,
        "factor_analysis": _factor_loadings,
        "nmf": _nmf_loadings,
    }
    results: dict[str, Any] = {}
    for name, loader in loaders.items():
        oracle_val_loadings = _prepare_loadings(
            loader, val, config, oracle_k=True
        )
        oracle_test_loadings = _prepare_loadings(
            loader, test, config, oracle_k=True
        )
        estimated_val_loadings = _prepare_loadings(
            loader, val, config, oracle_k=False
        )
        estimated_test_loadings = _prepare_loadings(
            loader, test, config, oracle_k=False
        )
        oracle_threshold, oracle_val = _select_threshold_from_loadings(
            oracle_val_loadings
        )
        estimated_threshold, estimated_val = _select_threshold_from_loadings(
            estimated_val_loadings
        )
        results[name] = {
            "oracle_k": {
                "threshold": oracle_threshold,
                "val": oracle_val,
                "test": _metrics_from_loadings(
                    oracle_test_loadings, oracle_threshold
                ),
            },
            "estimated_k": {
                "threshold": estimated_threshold,
                "val": estimated_val,
                "test": _metrics_from_loadings(
                    estimated_test_loadings, estimated_threshold
                ),
            },
        }
    clique = _clique_result(data)
    oracle_best = max(
        results[name]["oracle_k"]["test"]["edge_f1"]
        for name in results
    )
    estimated_best = max(
        results[name]["estimated_k"]["test"]["edge_f1"]
        for name in results
    )
    estimated_count = max(
        results[name]["estimated_k"]["test"]["count_accuracy"]
        for name in results
    )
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
        len(config.data.train_families) * config.data.train_graphs_per_family
        + config.data.val_graphs
        + config.data.test_graphs
    )
    gates = {
        "H1_data_valid": (
            len(data["split"]) == expected_graphs and overlap_rate >= 0.50
        ),
        "H2_oracle_factor_f1": oracle_best >= 0.60,
        "H3_estimated_factor_f1": estimated_best >= 0.50,
        "H4_factor_beats_clique": oracle_best > clique["edge_f1"],
        "H5_estimated_count": estimated_count >= 0.30,
        "H6_replay_hash": (
            _factor_digest(data) == _factor_digest(replay)
            and before == after
        ),
        "H7_reported": True,
    }
    return {
        "experiment": HIDDEN_FACTOR_EXPERIMENT,
        "task": "factory.causal.hidden-overlap.v1",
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
            "overlap_rate": overlap_rate,
        },
        "results": results,
        "clique": clique,
        "gates": gates,
        "standard": all(gates.values()),
        "challenge": bool(gates["H1_data_valid"] and not all(gates.values())),
    }


def write_hidden_factor_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "hidden_factor_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Factor/NMF hidden-overlap audit",
        "",
        "O = oracle k; E = estimated k.",
        f"- graphs: {report['data']['graphs']}",
        f"- overlap rate: {report['data']['overlap_rate']:.3f}",
        "",
        "| method | O-F1 | O-exact | O-count | E-F1 | E-exact | E-count |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, result in report["results"].items():
        oracle = result["oracle_k"]["test"]
        estimated = result["estimated_k"]["test"]
        lines.append(
            f"| {name} | {oracle['edge_f1']:.3f} | "
            f"{oracle['exact_bipartite']:.3f} | "
            f"{oracle['count_accuracy']:.3f} | "
            f"{estimated['edge_f1']:.3f} | "
            f"{estimated['exact_bipartite']:.3f} | "
            f"{estimated['count_accuracy']:.3f} |"
        )
    clique = report["clique"]
    lines.append(
        f"| correlation clique | {clique['edge_f1']:.3f} | "
        f"{clique['exact_bipartite']:.3f} | "
        f"{clique['count_accuracy']:.3f} | — | — | — |"
    )
    lines.extend(["", "## Gates", "", "| Gate | Result |", "|---|---|"])
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "hidden_factor_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
