"""Adaptive intervention selection for edge recovery.

A hidden DAG is intervened on sequentially under a fixed budget. The policy
chooses which node to intervene on next; a logistic edge model then recovers
direct edges from the selected response matrix. The question is whether an
adaptive selection rule beats a random subset at the same budget.

This is active selection on a known node set. Interventions are chosen from
observed responses, but the graph itself is hidden. Adaptive intervention
design with latent variables is a separate task.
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

ACTIVE_INTERVENTION_TASK_ID = "factory.causal.active-intervention.v1"
ACTIVE_INTERVENTION_TASK_VERSION = "0.1.0"

ACTIVE_POLICIES = ("active_low", "active_high", "active_var", "active_uncertainty")


@dataclass(frozen=True)
class ActiveInterventionConfig:
    train_families: tuple[int, ...] = (0, 1)
    val_family: int = 2
    test_family: int = 3
    train_graphs_per_family: int = 80
    val_graphs: int = 40
    test_graphs: int = 80
    train_seed_start: int = 85_000
    val_seed_start: int = 87_000
    test_seed_start: int = 89_000
    budget: int = 8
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
        if not 1 <= self.budget < NODE_COUNT:
            raise ValueError("budget must be in 1..node_count-1")
        if self.noise < 0.0:
            raise ValueError("noise must be non-negative")


def _simulate_sources(
    seed: int,
    family: int,
    sources: list[int],
    noise: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    adjacency, weights = _graph(seed, family)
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
        responses[index] = np.clip(
            severity
            + np.asarray(
                [rng.gauss(0.0, noise) for _ in range(NODE_COUNT)],
                dtype=np.float32,
            ),
            0.0,
            1.0,
        )
    return adjacency, np.asarray(sources, dtype=np.int32), responses


def _random_sources(rng: random.Random, budget: int) -> list[int]:
    return rng.sample(range(NODE_COUNT), budget)


def _pair_index() -> list[tuple[int, int]]:
    return [
        (source, target)
        for source in range(NODE_COUNT)
        for target in range(source + 1, NODE_COUNT)
    ]


def _active_sources(
    seed: int,
    family: int,
    budget: int,
    noise: float,
    rng: random.Random,
    mode: str,
    acquisition_model: Any | None,
) -> list[int]:
    sources = [rng.randrange(NODE_COUNT)]
    pairs = _pair_index()
    while len(sources) < budget:
        adjacency, _, responses = _simulate_sources(
            seed, family, sources, noise
        )
        candidates = [
            node for node in range(NODE_COUNT) if node not in sources
        ]
        if not candidates:
            candidates = list(range(NODE_COUNT))
        if mode == "low":
            means = responses.mean(axis=0)
            choice = min(candidates, key=lambda node: float(means[node]))
        elif mode == "high":
            means = responses.mean(axis=0)
            choice = max(candidates, key=lambda node: float(means[node]))
        elif mode == "var":
            variances = responses.var(axis=0)
            choice = max(
                candidates, key=lambda node: float(variances[node])
            )
        elif mode == "uncertainty":
            if acquisition_model is None:
                raise RuntimeError("uncertainty policy needs an acquisition model")
            features, _ = _pair_features(
                adjacency,
                np.asarray(sources, dtype=np.int32),
                responses,
            )
            probability = acquisition_model.predict_proba(features)[:, 1]
            clipped = np.clip(probability, 1e-9, 1.0 - 1e-9)
            entropy = -(
                clipped * np.log(clipped)
                + (1.0 - clipped) * np.log(1.0 - clipped)
            )
            scores = {node: 0.0 for node in candidates}
            for index, (source, target) in enumerate(pairs):
                if source in scores:
                    scores[source] += float(entropy[index])
                if target in scores:
                    scores[target] += float(entropy[index])
            choice = max(candidates, key=lambda node: scores[node])
        else:
            raise ValueError(f"unknown active policy {mode!r}")
        sources.append(choice)
    return sources


def _oracle_degree_sources(seed: int, family: int, budget: int) -> list[int]:
    adjacency, _ = _graph(seed, family)
    order = np.argsort(-adjacency.sum(axis=1))
    return [int(node) for node in order[:budget]]


def _train_acquisition(
    cfg: ActiveInterventionConfig,
) -> Any:
    rng = random.Random(424_242)
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    for family in cfg.train_families:
        for offset in range(cfg.train_graphs_per_family):
            seed = cfg.train_seed_start + family * 1_000 + offset
            sources = _random_sources(rng, cfg.budget)
            adjacency, _, responses = _simulate_sources(
                seed, family, sources, cfg.noise
            )
            pair_features, edge_labels = _pair_features(
                adjacency,
                np.asarray(sources, dtype=np.int32),
                responses,
            )
            features.append(pair_features)
            labels.append(edge_labels)
    return _fit_classifier(
        "logistic",
        np.concatenate(features),
        np.concatenate(labels),
    )


def _policy_sources(
    seed: int,
    family: int,
    policy: str,
    cfg: ActiveInterventionConfig,
    acquisition_model: Any | None,
) -> list[int]:
    rng = random.Random(seed * 104_729 + 31)
    if policy == "random":
        return _random_sources(rng, cfg.budget)
    if policy in ("active_low", "active_high", "active_var", "active_uncertainty"):
        return _active_sources(
            seed,
            family,
            cfg.budget,
            cfg.noise,
            rng,
            policy.removeprefix("active_"),
            acquisition_model,
        )
    if policy == "oracle_degree":
        return _oracle_degree_sources(seed, family, cfg.budget)
    raise ValueError(f"unknown policy {policy!r}")


def generate_active_data(
    cfg: ActiveInterventionConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or ActiveInterventionConfig()
    acquisition_model = _train_acquisition(cfg)
    policies = (
        "random",
        "active_low",
        "active_high",
        "active_var",
        "active_uncertainty",
        "oracle_degree",
    )
    per_policy: dict[str, dict[str, np.ndarray]] = {}
    for policy in policies:
        pair_features: list[np.ndarray] = []
        labels: list[np.ndarray] = []
        splits: list[str] = []
        families: list[int] = []
        sources_all: list[np.ndarray] = []
        responses_all: list[np.ndarray] = []
        for split, families_in_split, count, start in (
            ("train", cfg.train_families, cfg.train_graphs_per_family, cfg.train_seed_start),
            ("val", (cfg.val_family,), cfg.val_graphs, cfg.val_seed_start),
            ("test", (cfg.test_family,), cfg.test_graphs, cfg.test_seed_start),
        ):
            for family in families_in_split:
                for offset in range(count):
                    seed = start + family * 1_000 + offset
                    sources = _policy_sources(
                        seed, family, policy, cfg, acquisition_model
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
        per_policy[policy] = {
            "pair_features": np.stack(pair_features),
            "labels": np.stack(labels),
            "split": np.asarray(splits),
            "family": np.asarray(families, dtype=np.int32),
            "sources": np.stack(sources_all),
            "responses": np.stack(responses_all),
        }
    return {"policies": per_policy, "acquisition_model": acquisition_model}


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
        flat[np.repeat(train, PAIR_COUNT)],
        data["labels"][train].reshape(-1),
    )
    result: dict[str, Any] = {}
    for name, mask in (("val", val), ("test", test)):
        probabilities = model.predict_proba(
            flat[np.repeat(mask, PAIR_COUNT)]
        )[:, 1]
        result[name] = _score_metrics(
            data["labels"][mask].reshape(-1),
            probabilities,
        )
    return result


def _source_summary(data: dict[str, np.ndarray]) -> list[int]:
    counts = np.zeros(NODE_COUNT, dtype=np.int32)
    for sources in data["sources"]:
        for source in sources:
            counts[int(source)] += 1
    return counts.tolist()


def run_active_intervention(
    cfg: ActiveInterventionConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or ActiveInterventionConfig()
    before = _frozen_world_hash()
    data = generate_active_data(cfg)
    replay = generate_active_data(cfg)
    after = _frozen_world_hash()

    results: dict[str, Any] = {}
    for policy, policy_data in data["policies"].items():
        results[policy] = _evaluate_policy(policy_data)
        results[policy]["source_counts"] = _source_summary(policy_data)

    random_test = results["random"]["test"]
    oracle_test = results["oracle_degree"]["test"]
    best_active = max(
        ACTIVE_POLICIES,
        key=lambda name: float(results[name]["val"]["auroc"]),
    )
    active_test = results[best_active]["test"]
    gates = {
        "H1_task_validity": float(oracle_test["auroc"])
        >= float(random_test["auroc"]) + 0.05,
        "H2_active_gain": float(active_test["auroc"])
        >= float(random_test["auroc"]) + 0.03,
        "H3_edge_recovery": float(active_test["auroc"]) >= 0.75,
        "H4_precision": float(active_test["average_precision"]) >= 0.60,
        "H5_calibration": float(active_test["ece"]) <= 0.10,
        "H6_replay": all(
            _data_digest(data["policies"][policy])
            == _data_digest(replay["policies"][policy])
            for policy in data["policies"]
        ),
        "H7_frozen_hash": before == after,
    }
    return {
        "task": ACTIVE_INTERVENTION_TASK_ID,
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
            "budget": cfg.budget,
            "noise": cfg.noise,
            "node_count": NODE_COUNT,
            "pair_count": PAIR_COUNT,
        },
        "data": {
            "graphs": int(len(data["policies"]["random"]["split"])),
            "train_graphs": int(
                (data["policies"]["random"]["split"] == "train").sum()
            ),
            "val_graphs": int(
                (data["policies"]["random"]["split"] == "val").sum()
            ),
            "test_graphs": int(
                (data["policies"]["random"]["split"] == "test").sum()
            ),
            "candidate_pairs": int(data["policies"]["random"]["labels"].size),
            "positive_rate": float(data["policies"]["random"]["labels"].mean()),
        },
        "results": results,
        "selected": best_active,
        "gates": gates,
        "challenge": bool(
            gates["H1_task_validity"]
            and not (
                gates["H2_active_gain"]
                and gates["H3_edge_recovery"]
                and gates["H4_precision"]
                and gates["H5_calibration"]
            )
        ),
    }


def write_active_intervention_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "active_intervention_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Adaptive intervention selection for edge recovery",
        "",
        f"- task: `{report['task']}`",
        f"- budget: {report['config']['budget']} interventions; "
        f"nodes {report['config']['node_count']}; "
        f"pairs {report['config']['pair_count']}",
        f"- graphs: {report['data']['graphs']} "
        f"({report['data']['train_graphs']} train, "
        f"{report['data']['val_graphs']} val, "
        f"{report['data']['test_graphs']} test)",
        "",
        "| policy | val AUROC | test AUROC | test AP | test accuracy | test ECE |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        val = row["val"]
        test = row["test"]
        lines.append(
            f"| {name} | {float(val['auroc']):.3f} | "
            f"{float(test['auroc']):.3f} | "
            f"{float(test['average_precision']):.3f} | "
            f"{float(test['accuracy']):.3f} | "
            f"{float(test['ece']):.3f} |"
        )
    lines.extend(
        [
            "",
            f"- selected active policy: {report['selected']}",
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
    path = out / "active_intervention_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
