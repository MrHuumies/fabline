"""Edge recovery from intervention responses on a seeded causal graph.

The graph families are the same as the root-cause task (0108), but the task is
different: recover which directed edges exist from passive/intervention
responses. Interventions are sampled, not chosen adaptively. The graph is
hidden; the model sees the intervention sources and all-node response matrix.

This is direct-edge recovery on a known node set, not full causal discovery with
unknown variables.
"""

from __future__ import annotations

import hashlib
import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.metrics import (
    calibration_metrics,
    classification_metrics,
)
from fabline.harness.root_cause import NODE_COUNT, _graph
from fabline.worlds.factory.config import FactoryConfig
from fabline.worlds.factory.world import FactoryWorld

EDGE_RECOVERY_TASK_ID = "factory.causal.edge-recovery.v1"
EDGE_RECOVERY_TASK_VERSION = "0.1.0"

PAIR_COUNT = NODE_COUNT * (NODE_COUNT - 1) // 2


@dataclass(frozen=True)
class EdgeRecoveryConfig:
    train_families: tuple[int, ...] = (0, 1)
    val_family: int = 2
    test_family: int = 3
    train_graphs_per_family: int = 80
    val_graphs: int = 40
    test_graphs: int = 80
    train_seed_start: int = 75_000
    val_seed_start: int = 77_000
    test_seed_start: int = 79_000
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


def _simulate(
    seed: int,
    family: int,
    cfg: EdgeRecoveryConfig,
) -> dict[str, np.ndarray]:
    adjacency, weights = _graph(seed, family)
    rng = random.Random(seed * 991 + 11)
    sources = list(range(NODE_COUNT))
    rng.shuffle(sources)
    sources.extend(
        rng.randrange(NODE_COUNT)
        for _ in range(cfg.interventions - NODE_COUNT)
    )
    responses = np.zeros(
        (len(sources), NODE_COUNT), dtype=np.float32
    )
    for index, source in enumerate(sources):
        severity = np.zeros(NODE_COUNT, dtype=np.float32)
        severity[source] = 1.0
        for node in range(NODE_COUNT):
            for target in np.flatnonzero(adjacency[node]):
                target_id = int(target)
                propagated = severity[node] * weights[(node, target_id)]
                if propagated > severity[target_id]:
                    severity[target_id] = propagated
        responses[index] = np.clip(
            severity
            + np.asarray(
                [rng.gauss(0.0, cfg.noise) for _ in range(NODE_COUNT)],
                dtype=np.float32,
            ),
            0.0,
            1.0,
        )
    return {
        "adjacency": adjacency,
        "sources": np.asarray(sources, dtype=np.int32),
        "responses": responses,
    }


def _pair_features(
    adjacency: np.ndarray,
    sources: np.ndarray,
    responses: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    rows: list[list[float]] = []
    labels: list[float] = []
    source_values = sources.tolist()
    for source in range(NODE_COUNT):
        for target in range(source + 1, NODE_COUNT):
            on_indices = [
                index
                for index, value in enumerate(source_values)
                if value == source
            ]
            off_indices = [
                index
                for index, value in enumerate(source_values)
                if value != source
            ]
            reverse_indices = [
                index
                for index, value in enumerate(source_values)
                if value == target
            ]
            on = responses[on_indices, target]
            off = responses[off_indices, target]
            reverse = responses[reverse_indices, source]
            on_mean = float(on.mean()) if len(on) else 0.0
            on_max = float(on.max()) if len(on) else 0.0
            on_std = float(on.std()) if len(on) else 0.0
            off_mean = float(off.mean()) if len(off) else 0.0
            off_max = float(off.max()) if len(off) else 0.0
            reverse_mean = float(reverse.mean()) if len(reverse) else 0.0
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
            labels.append(1.0 if adjacency[source, target] > 0 else 0.0)
    return (
        np.asarray(rows, dtype=np.float32),
        np.asarray(labels, dtype=np.float32),
    )


def generate_edge_data(
    cfg: EdgeRecoveryConfig | None = None,
) -> dict[str, np.ndarray]:
    cfg = cfg or EdgeRecoveryConfig()
    pair_features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    splits: list[str] = []
    families: list[int] = []
    sources: list[np.ndarray] = []
    responses: list[np.ndarray] = []
    adjacency: list[np.ndarray] = []

    def append(seed: int, family: int, split: str) -> None:
        episode = _simulate(seed, family, cfg)
        features, edge_labels = _pair_features(
            episode["adjacency"],
            episode["sources"],
            episode["responses"],
        )
        pair_features.append(features)
        labels.append(edge_labels)
        splits.append(split)
        families.append(family)
        sources.append(episode["sources"])
        responses.append(episode["responses"])
        adjacency.append(episode["adjacency"])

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
        "pair_features": np.stack(pair_features),
        "labels": np.stack(labels),
        "split": np.asarray(splits),
        "family": np.asarray(families, dtype=np.int32),
        "sources": np.stack(sources),
        "responses": np.stack(responses),
        "adjacency": np.stack(adjacency),
    }


def _data_digest(data: dict[str, np.ndarray]) -> str:
    digest = hashlib.sha256()
    for key in sorted(data):
        digest.update(key.encode("utf-8"))
        digest.update(np.asarray(data[key]).tobytes())
    return digest.hexdigest()


def _score_metrics(
    labels: np.ndarray,
    scores: np.ndarray,
) -> dict[str, float]:
    truth = labels.reshape(-1)
    predictions = (scores.reshape(-1) >= 0.5).astype(np.float64)
    classification = classification_metrics(truth, predictions)
    try:
        from sklearn.metrics import average_precision_score, roc_auc_score

        auroc = float(roc_auc_score(truth, scores.reshape(-1)))
        average_precision = float(
            average_precision_score(truth, scores.reshape(-1))
        )
    except ValueError:
        auroc = float("nan")
        average_precision = float("nan")
    calibration = calibration_metrics(truth, scores.reshape(-1))
    return {
        "auroc": auroc,
        "average_precision": average_precision,
        "accuracy": float(classification["accuracy"]),
        "balanced_accuracy": float(classification["balanced_accuracy"]),
        "macro_f1": float(classification["macro_f1"]),
        "ece": float(calibration["ece"]),
        "brier": float(calibration["brier"]),
    }


def _fit_classifier(
    kind: str,
    features: np.ndarray,
    labels: np.ndarray,
) -> Any:
    if kind == "logistic":
        from sklearn.linear_model import LogisticRegression

        model = LogisticRegression(max_iter=500, random_state=0)
    elif kind == "gbdt":
        from sklearn.ensemble import HistGradientBoostingClassifier

        model = HistGradientBoostingClassifier(
            max_iter=200, random_state=0
        )
    elif kind == "mlp":
        from sklearn.neural_network import MLPClassifier

        model = MLPClassifier(
            hidden_layer_sizes=(64,),
            max_iter=500,
            random_state=0,
        )
    else:
        raise ValueError(f"unknown classifier {kind!r}")
    return model.fit(features, labels)


def _evaluate_learned(
    data: dict[str, np.ndarray],
    kind: str,
) -> dict[str, Any]:
    splits = data["split"]
    train = splits == "train"
    val = splits == "val"
    test = splits == "test"
    features = data["pair_features"]
    flat = features.reshape(-1, features.shape[-1])
    train_rows = np.repeat(train, PAIR_COUNT)
    model = _fit_classifier(
        kind,
        flat[train_rows],
        data["labels"][train].reshape(-1),
    )
    result: dict[str, Any] = {"kind": kind}
    for name, mask in (("val", val), ("test", test)):
        rows = np.repeat(mask, PAIR_COUNT)
        probabilities = model.predict_proba(flat[rows])[:, 1]
        result[name] = _score_metrics(
            data["labels"][mask].reshape(-1),
            probabilities,
        )
    return result


def _frozen_world_hash() -> str:
    world = FactoryWorld(FactoryConfig())
    return world.state_hash()


def run_edge_recovery(
    cfg: EdgeRecoveryConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or EdgeRecoveryConfig()
    before = _frozen_world_hash()
    data = generate_edge_data(cfg)
    replay_data = generate_edge_data(cfg)
    after = _frozen_world_hash()

    train = data["split"] == "train"
    val = data["split"] == "val"
    test = data["split"] == "test"
    train_labels = data["labels"][train].reshape(-1)
    test_labels = data["labels"][test].reshape(-1)
    train_positive = float(train_labels.mean())

    results: dict[str, Any] = {}
    prior = np.full(test_labels.shape, train_positive, dtype=np.float64)
    results["prior"] = {
        "test": _score_metrics(test_labels, prior),
    }
    contrast = data["pair_features"][:, :, 5].reshape(-1)
    results["correlation"] = {
        "test": _score_metrics(
            test_labels,
            _normalize_scores(contrast[np.repeat(test, PAIR_COUNT)]),
        ),
    }

    for name, kind in (
        ("logistic", "logistic"),
        ("gbdt", "gbdt"),
        ("mlp", "mlp"),
    ):
        results[name] = _evaluate_learned(data, kind)

    learned_names = ("logistic", "gbdt", "mlp")
    best_learned = max(
        learned_names,
        key=lambda name: float(results[name]["val"]["auroc"]),
    )
    learned_test = results[best_learned]["test"]
    correlation = results["correlation"]["test"]
    gates = {
        "H1_task_validity": float(correlation["auroc"]) >= 0.60,
        "H2_learned_recovery": float(learned_test["auroc"]) >= 0.75,
        "H3_precision": float(learned_test["average_precision"]) >= 0.60,
        "H4_calibration": float(learned_test["ece"]) <= 0.10,
        "H5_replay": _data_digest(data) == _data_digest(replay_data),
        "H6_frozen_hash": before == after,
    }
    return {
        "task": EDGE_RECOVERY_TASK_ID,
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
            "node_count": NODE_COUNT,
            "pair_count": PAIR_COUNT,
        },
        "data": {
            "graphs": int(len(data["split"])),
            "train_graphs": int(train.sum()),
            "val_graphs": int(val.sum()),
            "test_graphs": int(test.sum()),
            "candidate_pairs": int(data["labels"].size),
            "positive_rate": float(data["labels"].mean()),
            "train_positive_rate": train_positive,
            "test_positive_rate": float(test_labels.mean()),
            "train_topologies": list(cfg.train_families),
            "val_topology": cfg.val_family,
            "test_topology": cfg.test_family,
            "data_digest": _data_digest(data),
        },
        "results": results,
        "selected": best_learned,
        "gates": gates,
        "challenge": bool(
            gates["H1_task_validity"]
            and not (
                gates["H2_learned_recovery"]
                and gates["H3_precision"]
                and gates["H4_calibration"]
            )
        ),
    }


def _normalize_scores(scores: np.ndarray) -> np.ndarray:
    values = np.asarray(scores, dtype=np.float64)
    low = float(values.min())
    high = float(values.max())
    if high - low < 1e-12:
        return np.full(values.shape, 0.5, dtype=np.float64)
    return (values - low) / (high - low)


def write_edge_recovery_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "edge_recovery_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Edge recovery from interventions",
        "",
        f"- task: `{report['task']}`",
        f"- train topologies: {report['data']['train_topologies']}; "
        f"val {report['data']['val_topology']}; "
        f"test {report['data']['test_topology']}",
        f"- graphs: {report['data']['graphs']} "
        f"({report['data']['train_graphs']} train, "
        f"{report['data']['val_graphs']} val, "
        f"{report['data']['test_graphs']} test)",
        f"- candidate pairs: {report['data']['candidate_pairs']}; "
        f"positive rate {report['data']['positive_rate']:.3f}",
        "",
        "| model | val AUROC | test AUROC | test AP | test accuracy | test ECE |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        val = row.get("val", {})
        test = row["test"]
        lines.append(
            f"| {name} | "
            f"{float(val.get('auroc', float('nan'))):.3f} | "
            f"{float(test['auroc']):.3f} | "
            f"{float(test['average_precision']):.3f} | "
            f"{float(test['accuracy']):.3f} | "
            f"{float(test['ece']):.3f} |"
        )
    lines.extend(
        [
            "",
            f"- selected learned model: {report['selected']}",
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
    path = out / "edge_recovery_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
