"""Learned acquisition for active intervention.

Experiment 0110's active-low heuristic is strong. This follow-up trains a
response-based node scorer to predict node degree and selects the highest
predicted candidate at each intervention step. It never sees the hidden graph
at execution. The question is whether learned acquisition beats active-low.
"""

from __future__ import annotations

import json
import random
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.active_intervention import (
    ACTIVE_INTERVENTION_TASK_ID,
    ActiveInterventionConfig,
    _evaluate_policy,
    _simulate_sources,
    generate_active_data,
)
from fabline.harness.edge_recovery import (
    _data_digest,
    _frozen_world_hash,
    _pair_features,
)
from fabline.harness.root_cause import NODE_COUNT, _graph

ACTIVE_LEARNED_EXPERIMENT = "0144"


@dataclass(frozen=True)
class ActiveLearnedConfig:
    data: ActiveInterventionConfig = ActiveInterventionConfig()
    source_sets: int = 10
    max_iter: int = 200
    random_seed: int = 7

    def __post_init__(self) -> None:
        if self.source_sets <= 0:
            raise ValueError("source_sets must be positive")
        if self.max_iter <= 0:
            raise ValueError("max_iter must be positive")


def _node_features(
    responses: np.ndarray,
    sources: list[int],
    budget: int,
) -> np.ndarray:
    profile = np.full((NODE_COUNT, budget), -1.0, dtype=np.float32)
    if sources:
        profile[:, : len(sources)] = np.asarray(
            responses, dtype=np.float32
        ).T
    flags = np.zeros((NODE_COUNT, budget), dtype=np.float32)
    for column, source in enumerate(sources):
        flags[int(source), column] = 1.0
    means = responses.mean(axis=0)
    variances = responses.var(axis=0)
    maxima = responses.max(axis=0)
    minima = responses.min(axis=0)
    return np.concatenate(
        [
            profile,
            means[:, None],
            variances[:, None],
            maxima[:, None],
            minima[:, None],
            flags,
        ],
        axis=1,
    )


def _train_node_model(
    cfg: ActiveLearnedConfig,
) -> tuple[Any, dict[str, Any]]:
    from sklearn.ensemble import HistGradientBoostingRegressor

    data = cfg.data
    rng = random.Random(cfg.random_seed)
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    started = time.perf_counter()
    graphs = 0
    for family in data.train_families:
        for offset in range(data.train_graphs_per_family):
            seed = data.train_seed_start + family * 1_000 + offset
            adjacency, _ = _graph(seed, family)
            degree = adjacency.sum(axis=1).astype(np.float64)
            for _ in range(cfg.source_sets):
                size = rng.randrange(1, data.budget + 1)
                sources = sorted(rng.sample(range(NODE_COUNT), size))
                _, _, responses = _simulate_sources(
                    seed, family, sources, data.noise
                )
                features.append(
                    _node_features(responses, sources, data.budget)
                )
                labels.append(degree)
            graphs += 1
    design = np.concatenate(features)
    target = np.concatenate(labels)
    model = HistGradientBoostingRegressor(
        max_iter=cfg.max_iter,
        random_state=0,
    )
    model.fit(design, target)
    return model, {
        "rows": int(len(design)),
        "graphs": graphs,
        "source_sets": cfg.source_sets,
        "max_iter": cfg.max_iter,
        "train_seconds": float(time.perf_counter() - started),
    }


def _learned_sources(
    seed: int,
    family: int,
    model: Any,
    cfg: ActiveLearnedConfig,
    rng: random.Random,
) -> list[int]:
    data = cfg.data
    sources = [rng.randrange(NODE_COUNT)]
    while len(sources) < data.budget:
        _, _, responses = _simulate_sources(
            seed, family, sources, data.noise
        )
        scores = model.predict(
            _node_features(responses, sources, data.budget)
        )
        candidates = [
            node for node in range(NODE_COUNT) if node not in sources
        ]
        if not candidates:
            candidates = list(range(NODE_COUNT))
        choice = max(candidates, key=lambda node: float(scores[node]))
        sources.append(choice)
    return sources


def _build_policy_data(
    model: Any,
    cfg: ActiveLearnedConfig,
) -> dict[str, np.ndarray]:
    data = cfg.data
    pair_features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    splits: list[str] = []
    families: list[int] = []
    sources_all: list[np.ndarray] = []
    responses_all: list[np.ndarray] = []
    for split, split_families, count, start in (
        (
            "train",
            data.train_families,
            data.train_graphs_per_family,
            data.train_seed_start,
        ),
        ("val", (data.val_family,), data.val_graphs, data.val_seed_start),
        (
            "test",
            (data.test_family,),
            data.test_graphs,
            data.test_seed_start,
        ),
    ):
        for family in split_families:
            for offset in range(count):
                seed = start + family * 1_000 + offset
                rng = random.Random(seed * 104_729 + 31)
                sources = _learned_sources(
                    seed, family, model, cfg, rng
                )
                adjacency, source_array, responses = _simulate_sources(
                    seed, family, sources, data.noise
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


def run_active_learned(
    cfg: ActiveLearnedConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or ActiveLearnedConfig()
    before = _frozen_world_hash()
    model, meta = _train_node_model(cfg)
    learned = _build_policy_data(model, cfg)
    replay = _build_policy_data(model, cfg)
    after = _frozen_world_hash()
    baseline = generate_active_data(cfg.data)
    baselines = {
        name: _evaluate_policy(data)
        for name, data in baseline["policies"].items()
    }
    learned_metrics = _evaluate_policy(learned)
    random_test = baselines["random"]["test"]
    active_test = baselines["active_low"]["test"]
    oracle_test = baselines["oracle_degree"]["test"]
    learned_test = learned_metrics["test"]
    gates = {
        "H1_task_validity": float(oracle_test["auroc"])
        >= float(random_test["auroc"]) + 0.05,
        "H2_learned_gain": float(learned_test["auroc"])
        >= float(random_test["auroc"]) + 0.03,
        "H3_beats_active_low": float(learned_test["auroc"])
        >= float(active_test["auroc"]),
        "H4_edge_recovery": float(learned_test["auroc"]) >= 0.75,
        "H5_precision": float(
            learned_test["average_precision"]
        )
        >= 0.60,
        "H6_calibration": float(learned_test["ece"]) <= 0.10,
        "H7_replay_hash": (
            _data_digest(
                {
                    "pair_features": learned["pair_features"],
                    "labels": learned["labels"],
                    "sources": learned["sources"],
                    "responses": learned["responses"],
                    "family": learned["family"],
                }
            )
            == _data_digest(
                {
                    "pair_features": replay["pair_features"],
                    "labels": replay["labels"],
                    "sources": replay["sources"],
                    "responses": replay["responses"],
                    "family": replay["family"],
                }
            )
            and before == after
        ),
        "H8_cost_reported": bool(
            meta["rows"] > 0
            and meta["graphs"] > 0
            and meta["train_seconds"] > 0.0
        ),
    }
    return {
        "experiment": ACTIVE_LEARNED_EXPERIMENT,
        "task": ACTIVE_INTERVENTION_TASK_ID,
        "config": {
            "train_families": list(cfg.data.train_families),
            "val_family": cfg.data.val_family,
            "test_family": cfg.data.test_family,
            "train_graphs_per_family": cfg.data.train_graphs_per_family,
            "val_graphs": cfg.data.val_graphs,
            "test_graphs": cfg.data.test_graphs,
            "budget": cfg.data.budget,
            "noise": cfg.data.noise,
            "source_sets": cfg.source_sets,
            "max_iter": cfg.max_iter,
        },
        "node_model": meta,
        "results": {
            **baselines,
            "learned": learned_metrics,
        },
        "gates": gates,
        "negative": not all(gates.values()),
    }


def write_active_learned_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "active_learned_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Learned acquisition for active intervention",
        "",
        f"- graphs: {report['config']['train_graphs_per_family']} per train family",
        f"- budget: {report['config']['budget']}",
        f"- node rows: {report['node_model']['rows']}",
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
        [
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
    path = out / "active_learned_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
