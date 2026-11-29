"""Latent-edge recovery: identify observed pairs that share a hidden confounder.

The 0111 task asks whether a model can ignore a confounder when recovering
observed direct edges. This task asks the complementary question: can a model
recover which observed pairs are confounded? A pair sharing a hidden confounder
is a latent edge/path; it is not a direct observed edge.

The response model is the 0111 model: two hidden confounders, per-intervention
state, 24 interventions. The target is the confounded-pair mask.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.edge_recovery import (
    PAIR_COUNT,
    _data_digest,
    _fit_classifier,
    _frozen_world_hash,
    _score_metrics,
)
from fabline.harness.latent_confounder import (
    LatentConfounderConfig,
    generate_latent_data,
)

LATENT_EDGE_TASK_ID = "factory.causal.latent-edge.v1"
LATENT_EDGE_TASK_VERSION = "0.1.0"


@dataclass(frozen=True)
class LatentEdgeConfig:
    train_families: tuple[int, ...] = (0, 1)
    val_family: int = 2
    test_family: int = 3
    train_graphs_per_family: int = 80
    val_graphs: int = 40
    test_graphs: int = 80
    train_seed_start: int = 110_000
    val_seed_start: int = 112_000
    test_seed_start: int = 113_000
    interventions: int = 24
    noise: float = 0.05
    confounders: int = 2
    children_per_confounder: int = 3

    def to_base(self) -> LatentConfounderConfig:
        return LatentConfounderConfig(
            train_families=self.train_families,
            val_family=self.val_family,
            test_family=self.test_family,
            train_graphs_per_family=self.train_graphs_per_family,
            val_graphs=self.val_graphs,
            test_graphs=self.test_graphs,
            train_seed_start=self.train_seed_start,
            val_seed_start=self.val_seed_start,
            test_seed_start=self.test_seed_start,
            interventions=self.interventions,
            noise=self.noise,
            confounders=self.confounders,
            children_per_confounder=self.children_per_confounder,
        )


def generate_latent_edge_data(
    cfg: LatentEdgeConfig | None = None,
) -> dict[str, np.ndarray]:
    cfg = cfg or LatentEdgeConfig()
    data = generate_latent_data(cfg.to_base())
    data["latent_labels"] = data["confounded"].astype(np.float32)
    return data


def _model_features(
    data: dict[str, np.ndarray],
    *,
    use_correlation: bool,
) -> np.ndarray:
    features = data["pair_features"].reshape(
        -1, data["pair_features"].shape[-1]
    )
    if not use_correlation:
        return features
    correlation = data["correlation"].reshape(-1, 1)
    return np.concatenate([features, correlation], axis=1)


def _prior_scores(data: dict[str, np.ndarray]) -> dict[str, Any]:
    train = data["split"] == "train"
    test = data["split"] == "test"
    rate = float(data["latent_labels"][train].mean())
    scores = np.full(int(test.sum()) * PAIR_COUNT, rate, dtype=np.float64)
    return {
        "test": _score_metrics(
            data["latent_labels"][test].reshape(-1), scores
        )
    }


def _correlation_scores(data: dict[str, np.ndarray]) -> dict[str, Any]:
    test = data["split"] == "test"
    return {
        "test": _score_metrics(
            data["latent_labels"][test].reshape(-1),
            data["correlation"][test].reshape(-1),
        )
    }


def _evaluate_model(
    data: dict[str, np.ndarray],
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
        data["latent_labels"][train].reshape(-1),
    )
    result: dict[str, Any] = {"kind": kind}
    for name, mask in (("val", val), ("test", test)):
        probabilities = model.predict_proba(
            features[np.repeat(mask, PAIR_COUNT)]
        )[:, 1]
        result[name] = _score_metrics(
            data["latent_labels"][mask].reshape(-1),
            probabilities,
        )
    return result


def run_latent_edge(
    cfg: LatentEdgeConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or LatentEdgeConfig()
    before = _frozen_world_hash()
    data = generate_latent_edge_data(cfg)
    replay = generate_latent_edge_data(cfg)
    after = _frozen_world_hash()

    results: dict[str, Any] = {
        "prior": _prior_scores(data),
        "correlation": _correlation_scores(data),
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
        key=lambda name: float(results[name]["val"]["auroc"]),
    )
    selected = results[best_combined]["test"]
    correlation = results["correlation"]["test"]
    gates = {
        "H1_task_validity": float(correlation["auroc"]) >= 0.75,
        "H2_combined_gain": float(selected["auroc"])
        >= float(correlation["auroc"]) + 0.03,
        "H3_latent_recovery": float(selected["auroc"]) >= 0.90,
        "H4_precision": float(selected["average_precision"]) >= 0.75,
        "H5_calibration": float(selected["ece"]) <= 0.10,
        "H6_replay": _data_digest(data) == _data_digest(replay),
        "H7_frozen_hash": before == after,
    }
    return {
        "task": LATENT_EDGE_TASK_ID,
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
            "pair_count": PAIR_COUNT,
        },
        "data": {
            "graphs": int(len(data["split"])),
            "train_graphs": int((data["split"] == "train").sum()),
            "val_graphs": int((data["split"] == "val").sum()),
            "test_graphs": int((data["split"] == "test").sum()),
            "candidate_pairs": int(data["latent_labels"].size),
            "positive_rate": float(data["latent_labels"].mean()),
        },
        "results": results,
        "selected": best_combined,
        "gates": gates,
        "challenge": bool(
            gates["H1_task_validity"]
            and not (
                gates["H2_combined_gain"]
                and gates["H3_latent_recovery"]
                and gates["H4_precision"]
                and gates["H5_calibration"]
            )
        ),
    }


def write_latent_edge_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "latent_edge_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Latent-edge recovery",
        "",
        f"- task: `{report['task']}`",
        f"- interventions: {report['config']['interventions']}; "
        f"confounders: {report['config']['confounders']} "
        f"x {report['config']['children_per_confounder']} children",
        f"- graphs: {report['data']['graphs']} "
        f"({report['data']['train_graphs']} train, "
        f"{report['data']['val_graphs']} val, "
        f"{report['data']['test_graphs']} test)",
        f"- positive rate: {report['data']['positive_rate']:.3f}",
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
    path = out / "latent_edge_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
