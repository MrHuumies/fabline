"""Value-of-information acquisition at the 16-node active scale.

The candidate label is the edge-recovery AUROC after adding it and completing
the budget with active-low. A regressor ranks candidates from the current
response state. The policy never sees the hidden graph at execution.
"""

from __future__ import annotations

import json
import random
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.active_scale import (
    ACTIVE_SCALE_TASK_ID,
    SCALE_NODES,
    SCALE_PAIRS,
    ActiveScaleConfig,
    _build_policy_data,
    _digest,
    _evaluate_policy,
    _pair_features,
    _simulate_sources,
)
from fabline.harness.edge_recovery import (
    _fit_classifier,
    _frozen_world_hash,
)

ACTIVE_SCALE_VOI_EXPERIMENT = "0147"


@dataclass(frozen=True)
class ActiveScaleVOIConfig:
    data: ActiveScaleConfig = ActiveScaleConfig()
    states_per_graph: int = 10
    max_iter: int = 200
    random_seed: int = 11

    def __post_init__(self) -> None:
        if self.states_per_graph <= 0:
            raise ValueError("states_per_graph must be positive")
        if self.max_iter <= 0:
            raise ValueError("max_iter must be positive")


def _state_vector(
    responses: np.ndarray,
    sources: list[int],
    budget: int,
) -> np.ndarray:
    flags = np.zeros(budget, dtype=np.float32)
    for column, _source in enumerate(sources):
        flags[column] = 1.0
    return np.asarray(
        np.concatenate(
            [
                responses.mean(axis=0),
                responses.var(axis=0),
                responses.max(axis=0),
                responses.min(axis=0),
                flags,
                [len(sources) / max(1, budget - 1)],
            ]
        ),
        dtype=np.float32,
    )


def _candidate_vector(
    candidate: int,
    responses: np.ndarray,
) -> np.ndarray:
    one_hot = np.zeros(SCALE_NODES, dtype=np.float32)
    one_hot[candidate] = 1.0
    column = responses[:, candidate]
    return np.asarray(
        [
            *one_hot,
            float(column.mean()),
            float(column.var()),
            float(column.max()),
            float(column.min()),
        ],
        dtype=np.float32,
    )


def _complete_low(
    seed: int,
    family: int,
    sources: list[int],
    budget: int,
    noise: float,
) -> list[int]:
    completed = list(sources)
    while len(completed) < budget:
        _, _, responses = _simulate_sources(
            seed, family, completed, noise
        )
        means = responses.mean(axis=0)
        candidates = [
            node
            for node in range(SCALE_NODES)
            if node not in completed
        ]
        completed.append(
            min(candidates, key=lambda node: float(means[node]))
        )
    return completed


def _truth(adjacency: np.ndarray) -> np.ndarray:
    return np.asarray(
        [
            1.0 if adjacency[source, target] else 0.0
            for source in range(SCALE_NODES)
            for target in range(source + 1, SCALE_NODES)
        ],
        dtype=np.float64,
    )


def _candidate_label(
    seed: int,
    family: int,
    sources: list[int],
    candidate: int,
    cfg: ActiveScaleConfig,
    reference: Any,
) -> float:
    from sklearn.metrics import roc_auc_score

    completed = _complete_low(
        seed,
        family,
        sources + [candidate],
        cfg.budget,
        cfg.noise,
    )
    adjacency, source_array, responses = _simulate_sources(
        seed, family, completed, cfg.noise
    )
    features, _ = _pair_features(
        np.zeros((SCALE_NODES, SCALE_NODES), dtype=np.float32),
        np.asarray(source_array, dtype=np.int32),
        responses,
    )
    probabilities = reference.predict_proba(features)[:, 1]
    try:
        return float(roc_auc_score(_truth(adjacency), probabilities))
    except ValueError:
        return 0.5


def _reference_model(cfg: ActiveScaleConfig) -> Any:
    data = _build_policy_data("random", cfg)
    features = data["pair_features"]
    flat = features.reshape(-1, features.shape[-1])
    train = data["split"] == "train"
    return _fit_classifier(
        "logistic",
        flat[np.repeat(train, SCALE_PAIRS)],
        data["labels"][train].reshape(-1),
    )


def _train_voi_model(
    cfg: ActiveScaleVOIConfig,
    reference: Any,
) -> tuple[Any, dict[str, Any]]:
    from sklearn.ensemble import HistGradientBoostingRegressor

    data = cfg.data
    rng = random.Random(cfg.random_seed)
    features: list[np.ndarray] = []
    labels: list[float] = []
    started = time.perf_counter()
    graphs = 0
    for family in data.train_families:
        for offset in range(data.train_graphs_per_family):
            seed = data.train_seed_start + family * 1_000 + offset
            for _ in range(cfg.states_per_graph):
                size = rng.randrange(1, data.budget)
                sources = sorted(
                    rng.sample(range(SCALE_NODES), size)
                )
                _, _, responses = _simulate_sources(
                    seed, family, sources, data.noise
                )
                state = _state_vector(
                    responses, sources, data.budget
                )
                for candidate in range(SCALE_NODES):
                    if candidate in sources:
                        continue
                    features.append(
                        np.concatenate(
                            [
                                state,
                                _candidate_vector(candidate, responses),
                            ]
                        )
                    )
                    labels.append(
                        _candidate_label(
                            seed,
                            family,
                            sources,
                            candidate,
                            data,
                            reference,
                        )
                    )
            graphs += 1
    design = np.stack(features)
    target = np.asarray(labels, dtype=np.float64)
    model = HistGradientBoostingRegressor(
        max_iter=cfg.max_iter,
        random_state=0,
    )
    model.fit(design, target)
    return model, {
        "rows": int(len(design)),
        "graphs": graphs,
        "states_per_graph": cfg.states_per_graph,
        "max_iter": cfg.max_iter,
        "label_mean": float(target.mean()),
        "train_seconds": float(time.perf_counter() - started),
    }


def _voi_sources(
    seed: int,
    family: int,
    model: Any,
    cfg: ActiveScaleVOIConfig,
) -> list[int]:
    data = cfg.data
    rng = random.Random(seed * 104_729 + 31)
    sources = [rng.randrange(SCALE_NODES)]
    while len(sources) < data.budget:
        _, _, responses = _simulate_sources(
            seed, family, sources, data.noise
        )
        state = _state_vector(responses, sources, data.budget)
        candidates = [
            node for node in range(SCALE_NODES) if node not in sources
        ]
        design = np.stack(
            [
                np.concatenate(
                    [state, _candidate_vector(candidate, responses)]
                )
                for candidate in candidates
            ]
        )
        scores = model.predict(design)
        sources.append(candidates[int(np.argmax(scores))])
    return sources


def _build_voi_data(
    model: Any,
    cfg: ActiveScaleVOIConfig,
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
                sources = _voi_sources(seed, family, model, cfg)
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


def run_active_scale_voi(
    cfg: ActiveScaleVOIConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or ActiveScaleVOIConfig()
    before = _frozen_world_hash()
    reference = _reference_model(cfg.data)
    model, meta = _train_voi_model(cfg, reference)
    learned = _build_voi_data(model, cfg)
    replay = _build_voi_data(model, cfg)
    after = _frozen_world_hash()
    baseline = {
        policy: _build_policy_data(policy, cfg.data)
        for policy in (
            "random",
            "active_low",
            "active_var",
            "oracle_degree",
        )
    }
    results = {
        policy: _evaluate_policy(data)
        for policy, data in baseline.items()
    }
    results["voi"] = _evaluate_policy(learned)
    random_test = results["random"]["test"]
    active_test = results["active_low"]["test"]
    oracle_test = results["oracle_degree"]["test"]
    learned_test = results["voi"]["test"]
    gates = {
        "H1_task_validity": float(oracle_test["auroc"])
        >= float(random_test["auroc"]) + 0.05,
        "H2_voi_gain": float(learned_test["auroc"])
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
            _digest(learned) == _digest(replay)
            and before == after
        ),
        "H8_cost_reported": bool(
            meta["rows"] > 0
            and meta["graphs"] > 0
            and meta["train_seconds"] > 0.0
        ),
    }
    return {
        "experiment": ACTIVE_SCALE_VOI_EXPERIMENT,
        "task": ACTIVE_SCALE_TASK_ID,
        "config": {
            "nodes": SCALE_NODES,
            "budget": cfg.data.budget,
            "train_graphs_per_family": cfg.data.train_graphs_per_family,
            "val_graphs": cfg.data.val_graphs,
            "test_graphs": cfg.data.test_graphs,
            "states_per_graph": cfg.states_per_graph,
            "max_iter": cfg.max_iter,
        },
        "voi_model": meta,
        "results": results,
        "gates": gates,
        "negative": not all(gates.values()),
    }


def write_active_scale_voi_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "active_scale_voi_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# VOI acquisition at 16 nodes",
        "",
        f"- training rows: {report['voi_model']['rows']}",
        f"- graphs: {report['voi_model']['graphs']}",
        f"- budget: {report['config']['budget']}",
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
    path = out / "active_scale_voi_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
