"""Value-of-information acquisition for active intervention.

Each candidate is labeled by the edge-recovery AUROC after adding it and
completing the budget with active-low. A regressor learns to rank candidates
from the current response state. The policy never sees the hidden graph at
execution.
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
    _train_acquisition,
    generate_active_data,
)
from fabline.harness.edge_recovery import (
    _data_digest,
    _frozen_world_hash,
    _pair_features,
)
from fabline.harness.root_cause import NODE_COUNT, _graph

ACTIVE_VOI_EXPERIMENT = "0145"


@dataclass(frozen=True)
class ActiveVOIConfig:
    data: ActiveInterventionConfig = ActiveInterventionConfig()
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
    values = np.concatenate(
        [
            responses.mean(axis=0),
            responses.var(axis=0),
            responses.max(axis=0),
            responses.min(axis=0),
            flags,
            [len(sources) / max(1, budget - 1)],
        ]
    )
    return np.asarray(values, dtype=np.float32)


def _candidate_vector(
    candidate: int,
    responses: np.ndarray,
) -> np.ndarray:
    one_hot = np.zeros(NODE_COUNT, dtype=np.float32)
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
            node for node in range(NODE_COUNT) if node not in completed
        ]
        if not candidates:
            candidates = list(range(NODE_COUNT))
        completed.append(
            min(candidates, key=lambda node: float(means[node]))
        )
    return completed


def _truth(adjacency: np.ndarray) -> np.ndarray:
    return np.asarray(
        [
            1.0 if adjacency[source, target] else 0.0
            for source in range(NODE_COUNT)
            for target in range(source + 1, NODE_COUNT)
        ],
        dtype=np.float64,
    )


def _candidate_label(
    seed: int,
    family: int,
    sources: list[int],
    candidate: int,
    budget: int,
    noise: float,
    reference: Any,
    truth: np.ndarray,
) -> float:
    from sklearn.metrics import roc_auc_score

    completed = _complete_low(
        seed,
        family,
        sources + [candidate],
        budget,
        noise,
    )
    _, source_array, responses = _simulate_sources(
        seed, family, completed, noise
    )
    features, _ = _pair_features(
        np.zeros((NODE_COUNT, NODE_COUNT), dtype=np.int8),
        np.asarray(source_array, dtype=np.int32),
        responses,
    )
    probabilities = reference.predict_proba(features)[:, 1]
    try:
        return float(roc_auc_score(truth, probabilities))
    except ValueError:
        return 0.5


def _train_voi_model(
    cfg: ActiveVOIConfig,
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
            adjacency, _ = _graph(seed, family)
            truth = _truth(adjacency)
            for _ in range(cfg.states_per_graph):
                size = rng.randrange(1, data.budget)
                sources = sorted(rng.sample(range(NODE_COUNT), size))
                _, _, responses = _simulate_sources(
                    seed, family, sources, data.noise
                )
                state = _state_vector(responses, sources, data.budget)
                for candidate in range(NODE_COUNT):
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
                            data.budget,
                            data.noise,
                            reference,
                            truth,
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
    cfg: ActiveVOIConfig,
    rng: random.Random,
) -> list[int]:
    data = cfg.data
    sources = [rng.randrange(NODE_COUNT)]
    while len(sources) < data.budget:
        _, _, responses = _simulate_sources(
            seed, family, sources, data.noise
        )
        state = _state_vector(responses, sources, data.budget)
        candidates = [
            node for node in range(NODE_COUNT) if node not in sources
        ]
        if not candidates:
            candidates = list(range(NODE_COUNT))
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


def _build_policy_data(
    model: Any,
    cfg: ActiveVOIConfig,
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
                sources = _voi_sources(seed, family, model, cfg, rng)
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


def run_active_voi(
    cfg: ActiveVOIConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or ActiveVOIConfig()
    before = _frozen_world_hash()
    reference = _train_acquisition(cfg.data)
    model, meta = _train_voi_model(cfg, reference)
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
        "experiment": ACTIVE_VOI_EXPERIMENT,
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
            "states_per_graph": cfg.states_per_graph,
            "max_iter": cfg.max_iter,
        },
        "voi_model": meta,
        "results": {
            **baselines,
            "voi": learned_metrics,
        },
        "gates": gates,
        "negative": not all(gates.values()),
    }


def write_active_voi_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "active_voi_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Value-of-information acquisition",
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
    path = out / "active_voi_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
