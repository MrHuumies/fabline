"""Latent-confounder robustness for edge recovery.

Two hidden confounders each influence three observed nodes. The confounder state
is resampled per intervention, so its children share a strong response
correlation without a direct observed edge. The model must recover the observed
direct edges and not mistake confounded pairs for edges.

This is confounder-robust edge recovery on a known observed node set. It is not
full latent-structure recovery: the hidden confounders are not labeled or
recovered as nodes.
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

LATENT_CONFOUNDER_TASK_ID = "factory.causal.latent-confounder.v1"
LATENT_CONFOUNDER_TASK_VERSION = "0.1.0"

PAIRS = [
    (source, target)
    for source in range(NODE_COUNT)
    for target in range(source + 1, NODE_COUNT)
]


@dataclass(frozen=True)
class LatentConfounderConfig:
    train_families: tuple[int, ...] = (0, 1)
    val_family: int = 2
    test_family: int = 3
    train_graphs_per_family: int = 80
    val_graphs: int = 40
    test_graphs: int = 80
    train_seed_start: int = 105_000
    val_seed_start: int = 107_000
    test_seed_start: int = 109_000
    interventions: int = 24
    noise: float = 0.05
    confounders: int = 2
    children_per_confounder: int = 3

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
        if self.confounders <= 0 or self.children_per_confounder < 2:
            raise ValueError("confounders need at least two children")
        if self.confounders * self.children_per_confounder > NODE_COUNT:
            raise ValueError("too many confounder children")


def _confounders(
    seed: int,
    family: int,
    cfg: LatentConfounderConfig,
) -> tuple[np.ndarray, dict[tuple[int, int], float], list[dict[int, float]]]:
    adjacency, weights = _graph(seed, family)
    rng = random.Random(seed * 7_919 + 101)
    confounders: list[dict[int, float]] = []
    for _ in range(cfg.confounders):
        for _ in range(100):
            children = sorted(
                rng.sample(range(NODE_COUNT), cfg.children_per_confounder)
            )
            if all(
                adjacency[first, second] == 0
                and adjacency[second, first] == 0
                for index, first in enumerate(children)
                for second in children[index + 1 :]
            ):
                break
        confounders.append(
            {
                child: rng.uniform(0.6, 1.0)
                for child in children
            }
        )
    return adjacency, weights, confounders


def _simulate(
    seed: int,
    family: int,
    sources: list[int],
    cfg: LatentConfounderConfig,
) -> dict[str, Any]:
    adjacency, weights, confounders = _confounders(seed, family, cfg)
    rng = random.Random(seed * 991 + 11)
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
        # The confounder state is independent of the intervention and is
        # resampled each step; its children share that offset.
        for loadings in confounders:
            state = rng.gauss(0.0, 1.0)
            for child, loading in loadings.items():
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
    confounded = np.zeros(PAIR_COUNT, dtype=bool)
    for loadings in confounders:
        children = sorted(loadings)
        for index, first in enumerate(children):
            for second in children[index + 1 :]:
                confounded[PAIRS.index((first, second))] = True
    return {
        "adjacency": adjacency,
        "sources": np.asarray(sources, dtype=np.int32),
        "responses": responses,
        "confounded": confounded,
    }


def _correlation_scores(responses: np.ndarray) -> np.ndarray:
    with np.errstate(invalid="ignore", divide="ignore"):
        correlation = np.corrcoef(responses.T)
    correlation = np.nan_to_num(correlation, nan=0.0)
    return np.asarray(
        [abs(correlation[source, target]) for source, target in PAIRS],
        dtype=np.float32,
    )


def generate_latent_data(
    cfg: LatentConfounderConfig | None = None,
) -> dict[str, np.ndarray]:
    cfg = cfg or LatentConfounderConfig()
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    splits: list[str] = []
    families: list[int] = []
    sources_all: list[np.ndarray] = []
    responses_all: list[np.ndarray] = []
    confounded_all: list[np.ndarray] = []
    correlation_all: list[np.ndarray] = []

    def append(seed: int, family: int, split: str) -> None:
        rng = random.Random(seed * 104_729 + 31)
        sources = list(range(NODE_COUNT))
        while len(sources) < cfg.interventions:
            sources.append(rng.randrange(NODE_COUNT))
        episode = _simulate(seed, family, sources, cfg)
        pair_features, edge_labels = _pair_features(
            episode["adjacency"],
            episode["sources"],
            episode["responses"],
        )
        features.append(pair_features)
        labels.append(edge_labels)
        splits.append(split)
        families.append(family)
        sources_all.append(episode["sources"])
        responses_all.append(episode["responses"])
        confounded_all.append(episode["confounded"])
        correlation_all.append(_correlation_scores(episode["responses"]))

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
        "sources": np.stack(sources_all),
        "responses": np.stack(responses_all),
        "confounded": np.stack(confounded_all),
        "correlation": np.stack(correlation_all),
    }


def _evaluate_learned(
    data: dict[str, np.ndarray],
    kind: str,
) -> dict[str, Any]:
    splits = data["split"]
    train = splits == "train"
    val = splits == "val"
    test = splits == "test"
    flat = data["pair_features"].reshape(
        -1, data["pair_features"].shape[-1]
    )
    model = _fit_classifier(
        kind,
        flat[np.repeat(train, PAIR_COUNT)],
        data["labels"][train].reshape(-1),
    )
    result: dict[str, Any] = {"kind": kind}
    for name, mask in (("val", val), ("test", test)):
        probabilities = model.predict_proba(
            flat[np.repeat(mask, PAIR_COUNT)]
        )[:, 1]
        result[name] = _score_metrics(
            data["labels"][mask].reshape(-1),
            probabilities,
        )
    return result


def _evaluate_correlation(data: dict[str, np.ndarray]) -> dict[str, Any]:
    test = data["split"] == "test"
    return {
        "test": _score_metrics(
            data["labels"][test].reshape(-1),
            data["correlation"][test].reshape(-1),
        )
    }


def _prior_scores(data: dict[str, np.ndarray]) -> dict[str, Any]:
    train = data["split"] == "train"
    test = data["split"] == "test"
    rate = float(data["labels"][train].mean())
    scores = np.full(
        int(test.sum()) * PAIR_COUNT, rate, dtype=np.float64
    )
    return {
        "test": _score_metrics(
            data["labels"][test].reshape(-1),
            scores,
        )
    }


def _confounder_signal(
    data: dict[str, np.ndarray],
) -> float:
    test = data["split"] == "test"
    correlation = data["correlation"][test].reshape(-1)
    labels = data["labels"][test].reshape(-1)
    confounded = data["confounded"][test].reshape(-1)
    confounded_scores = correlation[confounded & (labels == 0)]
    ordinary_scores = correlation[(~confounded) & (labels == 0)]
    if not len(confounded_scores) or not len(ordinary_scores):
        return float("nan")
    return float(confounded_scores.mean() - ordinary_scores.mean())


def run_latent_confounder(
    cfg: LatentConfounderConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or LatentConfounderConfig()
    before = _frozen_world_hash()
    data = generate_latent_data(cfg)
    replay = generate_latent_data(cfg)
    after = _frozen_world_hash()

    results: dict[str, Any] = {
        "prior": _prior_scores(data),
        "correlation": _evaluate_correlation(data),
    }
    for name, kind in (("logistic", "logistic"), ("gbdt", "gbdt"), ("mlp", "mlp")):
        results[name] = _evaluate_learned(data, kind)
    learned = ("logistic", "gbdt", "mlp")
    best_learned = max(
        learned, key=lambda name: float(results[name]["val"]["auroc"])
    )
    learned_test = results[best_learned]["test"]
    signal = _confounder_signal(data)
    gates = {
        "H1_confounder_signal": signal >= 0.20,
        "H2_latent_robust": float(learned_test["auroc"]) >= 0.75,
        "H3_precision": float(learned_test["average_precision"]) >= 0.60,
        "H4_calibration": float(learned_test["ece"]) <= 0.10,
        "H5_replay": _data_digest(data) == _data_digest(replay),
        "H6_frozen_hash": before == after,
    }
    return {
        "task": LATENT_CONFOUNDER_TASK_ID,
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
            "confounders": cfg.confounders,
            "children_per_confounder": cfg.children_per_confounder,
            "node_count": NODE_COUNT,
            "pair_count": PAIR_COUNT,
        },
        "data": {
            "graphs": int(len(data["split"])),
            "train_graphs": int((data["split"] == "train").sum()),
            "val_graphs": int((data["split"] == "val").sum()),
            "test_graphs": int((data["split"] == "test").sum()),
            "candidate_pairs": int(data["labels"].size),
            "positive_rate": float(data["labels"].mean()),
            "confounded_nonedge_rate": float(
                (data["confounded"] & (data["labels"] == 0)).sum()
                / max(1, (data["labels"] == 0).sum())
            ),
            "confounder_signal": signal,
        },
        "results": results,
        "selected": best_learned,
        "gates": gates,
        "challenge": bool(
            gates["H1_confounder_signal"]
            and not (
                gates["H2_latent_robust"]
                and gates["H3_precision"]
                and gates["H4_calibration"]
            )
        ),
    }


def write_latent_confounder_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "latent_confounder_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Latent-confounder robustness for edge recovery",
        "",
        f"- task: `{report['task']}`",
        f"- interventions: {report['config']['interventions']}; "
        f"confounders: {report['config']['confounders']} "
        f"x {report['config']['children_per_confounder']} children",
        f"- graphs: {report['data']['graphs']} "
        f"({report['data']['train_graphs']} train, "
        f"{report['data']['val_graphs']} val, "
        f"{report['data']['test_graphs']} test)",
        f"- confounder signal: {report['data']['confounder_signal']:.3f}",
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
    path = out / "latent_confounder_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
