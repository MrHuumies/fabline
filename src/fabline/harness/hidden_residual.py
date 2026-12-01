"""Oracle observed-DAG residualization for overlapping hidden children.

Subtract the true deterministic intervention propagation, then factor-analyze
the hidden offsets. This is an upper-bound audit, not a deployable method: it
uses the generator's severity component.
"""

from __future__ import annotations

import json
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.edge_recovery import _data_digest, _frozen_world_hash
from fabline.harness.hidden_factor import (
    HiddenFactorConfig,
    _clique_result,
    _estimate_k,
    _factor_loadings,
    _metrics_from_loadings,
    _nmf_loadings,
    _pca_loadings,
    _select_threshold_from_loadings,
)
from fabline.harness.hidden_overlap import HiddenOverlapConfig, _simulate
from fabline.harness.latent_cluster import _correlation_scores
from fabline.harness.root_cause import NODE_COUNT

HIDDEN_RESIDUAL_EXPERIMENT = "0138"


@dataclass(frozen=True)
class HiddenResidualConfig:
    data: HiddenOverlapConfig = HiddenOverlapConfig()
    k_min: int = 2
    k_max: int = 4

    def __post_init__(self) -> None:
        if self.k_min < 2 or self.k_max < self.k_min:
            raise ValueError("invalid factor k range")


def _generate_data(config: HiddenResidualConfig) -> dict[str, Any]:
    data = config.data
    residual: list[np.ndarray] = []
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
        residual.append(episode["residual"])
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
        "residual": np.stack(residual),
        "responses": np.stack(responses),
        "correlation": np.stack(correlation),
        "groups": groups_all,
        "bipartite": np.stack(bipartite),
        "split": np.asarray(splits),
        "family": np.asarray(families, dtype=np.int32),
    }


def _prepare(
    loader: Any,
    subset: dict[str, Any],
    estimate_config: HiddenFactorConfig,
    oracle_k: bool,
) -> list[tuple[np.ndarray, list[list[int]]]]:
    prepared = []
    for residual, truth in zip(
        subset["responses"], subset["groups"], strict=True
    ):
        k = (
            len(truth)
            if oracle_k
            else _estimate_k(residual, estimate_config)
        )
        prepared.append((loader(residual, k), truth))
    return prepared


def _digest(data: dict[str, Any]) -> str:
    return _data_digest(
        {
            "residual": data["residual"],
            "bipartite": data["bipartite"].reshape(len(data["split"]), -1),
            "split": data["split"],
        }
    )


def run_hidden_residual(
    config: HiddenResidualConfig | None = None,
) -> dict[str, Any]:
    config = config or HiddenResidualConfig()
    before = _frozen_world_hash()
    data = _generate_data(config)
    replay = _generate_data(config)
    after = _frozen_world_hash()
    val = {
        "responses": data["residual"][data["split"] == "val"],
        "groups": [
            data["groups"][i]
            for i in np.flatnonzero(data["split"] == "val")
        ],
    }
    test = {
        "responses": data["residual"][data["split"] == "test"],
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
    estimate_config = HiddenFactorConfig(
        data=config.data,
        k_min=config.k_min,
        k_max=config.k_max,
    )
    results: dict[str, Any] = {}
    for name, loader in loaders.items():
        oracle_val = _prepare(loader, val, estimate_config, True)
        oracle_test = _prepare(loader, test, estimate_config, True)
        estimated_val = _prepare(loader, val, estimate_config, False)
        estimated_test = _prepare(loader, test, estimate_config, False)
        oracle_threshold, oracle_metrics = _select_threshold_from_loadings(
            oracle_val
        )
        estimated_threshold, estimated_metrics = (
            _select_threshold_from_loadings(estimated_val)
        )
        results[name] = {
            "oracle_k": {
                "threshold": oracle_threshold,
                "val": oracle_metrics,
                "test": _metrics_from_loadings(
                    oracle_test, oracle_threshold
                ),
            },
            "estimated_k": {
                "threshold": estimated_threshold,
                "val": estimated_metrics,
                "test": _metrics_from_loadings(
                    estimated_test, estimated_threshold
                ),
            },
        }
    clique = _clique_result(data)
    oracle_best = max(
        results[name]["oracle_k"]["test"]["edge_f1"] for name in results
    )
    estimated_best = max(
        results[name]["estimated_k"]["test"]["edge_f1"] for name in results
    )
    estimated_count = max(
        results[name]["estimated_k"]["test"]["count_accuracy"]
        for name in results
    )
    exact_best = max(
        results[name]["oracle_k"]["test"]["exact_bipartite"]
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
        "H2_oracle_residual_f1": oracle_best >= 0.75,
        "H3_estimated_residual_f1": estimated_best >= 0.50,
        "H4_residual_beats_clique": oracle_best > clique["edge_f1"],
        "H5_estimated_count": estimated_count >= 0.30,
        "H6_exact_residual": exact_best >= 0.10,
        "H7_replay_hash": (
            _digest(data) == _digest(replay) and before == after
        ),
    }
    return {
        "experiment": HIDDEN_RESIDUAL_EXPERIMENT,
        "task": "factory.causal.hidden-overlap.v1",
        "config": {
            "data": asdict(config.data),
            "k_min": config.k_min,
            "k_max": config.k_max,
            "oracle_residual": True,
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


def write_hidden_residual_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "hidden_residual_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Oracle residualization for overlapping hidden children",
        "",
        "Oracle residualization subtracts the true DAG propagation.",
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
        f"| clique | {clique['edge_f1']:.3f} | "
        f"{clique['exact_bipartite']:.3f} | "
        f"{clique['count_accuracy']:.3f} | — | — | — |"
    )
    lines.extend(["", "## Gates", "", "| Gate | Result |", "|---|---|"])
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "hidden_residual_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
