"""Full latent-graph feasibility audit.

Hidden nodes have disjoint observed child sets and a hidden tree. Factor
analysis recovers the child sets but not the hidden-hidden skeleton; this audit
measures that identifiability boundary with oracle residualization.
"""

from __future__ import annotations

import itertools
import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.decomposition import FactorAnalysis

from fabline.harness.edge_recovery import _data_digest, _frozen_world_hash
from fabline.harness.hidden_overlap import _match_metrics
from fabline.harness.root_cause import NODE_COUNT, _graph

HIDDEN_GRAPH_EXPERIMENT = "0140"
HIDDEN_GRAPH_TASK_ID = "factory.causal.hidden-graph.v1"


@dataclass(frozen=True)
class HiddenGraphConfig:
    train_families: tuple[int, ...] = (0, 1)
    val_family: int = 2
    test_family: int = 3
    train_graphs_per_family: int = 80
    val_graphs: int = 40
    test_graphs: int = 80
    train_seed_start: int = 180_000
    val_seed_start: int = 182_000
    test_seed_start: int = 183_000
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
        if self.interventions < NODE_COUNT:
            raise ValueError("each node must be intervened at least once")
        if self.noise < 0.0:
            raise ValueError("noise must be non-negative")


def _hidden_count(family: int) -> int:
    return {0: 2, 1: 2, 2: 3, 3: 4}[family]


def _child_sets(seed: int, family: int, adjacency: np.ndarray) -> list[list[int]]:
    rng = random.Random(seed * 7_919 + 411)
    count = _hidden_count(family)
    sizes = [rng.choice((2, 3)) for _ in range(count)]
    while sum(sizes) > NODE_COUNT - 1:
        sizes = [rng.choice((2, 3)) for _ in range(count)]
    for _ in range(500):
        nodes = sorted(rng.sample(range(NODE_COUNT), sum(sizes)))
        groups: list[list[int]] = []
        index = 0
        for size in sizes:
            groups.append(nodes[index : index + size])
            index += size
        if len({tuple(group) for group in groups}) < count:
            continue
        if any(
            adjacency[first, second]
            or adjacency[second, first]
            for group in groups
            for first, second in itertools.combinations(group, 2)
        ):
            continue
        return groups
    return groups


def _simulate(
    seed: int,
    family: int,
    sources: list[int],
    config: HiddenGraphConfig,
) -> dict[str, Any]:
    adjacency, weights = _graph(seed, family)
    groups = _child_sets(seed, family, adjacency)
    rng = random.Random(seed * 991 + 19)
    count = len(groups)
    parents = [-1] + [rng.randrange(index) for index in range(1, count)]
    hidden_weights = [0.0] + [rng.uniform(0.6, 1.0) for _ in range(1, count)]
    loadings = [
        {child: rng.uniform(0.6, 1.0) for child in group}
        for group in groups
    ]
    skeleton = np.zeros((count, count), dtype=np.int8)
    for child in range(1, count):
        parent = parents[child]
        skeleton[parent, child] = 1
        skeleton[child, parent] = 1
    responses = np.zeros((len(sources), NODE_COUNT), dtype=np.float32)
    hidden_states = np.zeros((len(sources), count), dtype=np.float32)
    residual = np.zeros((len(sources), NODE_COUNT), dtype=np.float32)
    for row, source in enumerate(sources):
        severity = np.zeros(NODE_COUNT, dtype=np.float32)
        severity[source] = 1.0
        for node in range(NODE_COUNT):
            for target in np.flatnonzero(adjacency[node]):
                target_id = int(target)
                propagated = severity[node] * weights[(node, target_id)]
                if propagated > severity[target_id]:
                    severity[target_id] = propagated
        hidden = np.zeros(count, dtype=np.float32)
        for index in range(count):
            hidden[index] = (
                hidden_weights[index] * hidden[parents[index]]
                if parents[index] >= 0
                else 0.0
            ) + rng.gauss(0.0, 1.0)
        observed = severity.copy()
        for index, group_loadings in enumerate(loadings):
            for child, loading in group_loadings.items():
                observed[child] += hidden[index] * loading
        raw = observed + np.asarray(
            [rng.gauss(0.0, config.noise) for _ in range(NODE_COUNT)],
            dtype=np.float32,
        )
        responses[row] = np.clip(raw, 0.0, 1.0)
        hidden_states[row] = hidden
        residual[row] = raw - severity
    return {
        "responses": responses,
        "residual": residual,
        "hidden": hidden_states,
        "groups": groups,
        "skeleton": skeleton,
    }


def _generate_data(config: HiddenGraphConfig) -> dict[str, Any]:
    residual: list[np.ndarray] = []
    hidden: list[np.ndarray] = []
    groups_all: list[list[list[int]]] = []
    skeletons: list[np.ndarray] = []
    splits: list[str] = []
    families: list[int] = []

    def append(seed: int, family: int, split: str) -> None:
        rng = random.Random(seed * 104_729 + 41)
        sources = list(range(NODE_COUNT))
        while len(sources) < config.interventions:
            sources.append(rng.randrange(NODE_COUNT))
        episode = _simulate(seed, family, sources, config)
        count = len(episode["groups"])
        hidden_padded = np.zeros((config.interventions, 4), dtype=np.float32)
        hidden_padded[:, :count] = episode["hidden"]
        skeleton_padded = np.zeros((4, 4), dtype=np.int8)
        skeleton_padded[:count, :count] = episode["skeleton"]
        residual.append(episode["residual"])
        hidden.append(hidden_padded)
        groups_all.append(episode["groups"])
        skeletons.append(skeleton_padded)
        splits.append(split)
        families.append(family)

    for family in config.train_families:
        for offset in range(config.train_graphs_per_family):
            append(
                config.train_seed_start + family * 1_000 + offset,
                family,
                "train",
            )
    for offset in range(config.val_graphs):
        append(
            config.val_seed_start + config.val_family * 1_000 + offset,
            config.val_family,
            "val",
        )
    for offset in range(config.test_graphs):
        append(
            config.test_seed_start + config.test_family * 1_000 + offset,
            config.test_family,
            "test",
        )
    return {
        "residual": np.stack(residual),
        "hidden": np.stack(hidden),
        "groups": groups_all,
        "skeleton": np.stack(skeletons),
        "split": np.asarray(splits),
        "family": np.asarray(families, dtype=np.int32),
    }


def _skeleton_f1(predicted: np.ndarray, truth: np.ndarray) -> float:
    tp = int(((predicted == 1) & (truth == 1)).sum())
    fp = int(((predicted == 1) & (truth == 0)).sum())
    fn = int(((predicted == 0) & (truth == 1)).sum())
    denominator = 2 * tp + fp + fn
    return 2.0 * tp / denominator if denominator else 0.0


def _oracle_skeleton(
    data: dict[str, Any],
    threshold: float,
) -> float:
    scores = []
    for hidden, groups, truth in zip(
        data["hidden"], data["groups"], data["skeleton"], strict=True
    ):
        count = len(groups)
        correlation = np.abs(np.corrcoef(hidden[:, :count].T))
        np.fill_diagonal(correlation, 0.0)
        predicted = (correlation >= threshold).astype(np.int8)
        scores.append(
            _skeleton_f1(predicted, truth[:count, :count])
        )
    return float(np.mean(scores))


def _select_oracle_threshold(
    data: dict[str, Any],
) -> tuple[float, float]:
    best = (0.3, -1.0)
    for threshold in np.linspace(0.1, 0.9, 33):
        value = _oracle_skeleton(data, float(threshold))
        if value > best[1]:
            best = (float(threshold), value)
    return best


def _mapping(
    predicted: list[list[int]],
    truth: list[list[int]],
) -> list[int | None]:
    used: set[int] = set()
    mapping: list[int | None] = []
    for true_group in truth:
        best: tuple[float, int | None] = (-1.0, None)
        for index, group in enumerate(predicted):
            if index in used:
                continue
            intersection = len(set(group) & set(true_group))
            union = len(set(group) | set(true_group))
            score = intersection / union if union else 0.0
            if score > best[0]:
                best = (score, index)
        mapping.append(best[1])
        if best[1] is not None:
            used.add(best[1])
    return mapping


def _factor_components(
    data: dict[str, Any],
) -> list[tuple[np.ndarray, np.ndarray, list[list[int]], np.ndarray]]:
    components = []
    for residual, groups, truth in zip(
        data["residual"], data["groups"], data["skeleton"], strict=True
    ):
        count = len(groups)
        model = FactorAnalysis(
            n_components=count, random_state=0
        )
        scores = model.fit_transform(residual - residual.mean(axis=0))
        correlation = np.abs(np.corrcoef(scores.T))
        np.fill_diagonal(correlation, 0.0)
        components.append(
            (model.components_, correlation, groups, truth)
        )
    return components


def _factor_result_from_components(
    components: list[
        tuple[np.ndarray, np.ndarray, list[list[int]], np.ndarray]
    ],
    threshold_loading: float,
    threshold_skeleton: float,
) -> dict[str, float]:
    hidden_obs: list[float] = []
    skeleton: list[float] = []
    exact: list[float] = []
    for loadings, correlation, groups, truth in components:
        count = len(groups)
        predicted_groups: list[list[int]] = []
        for row in loadings:
            group = [
                index
                for index, value in enumerate(np.abs(row))
                if value >= threshold_loading
            ]
            if len(group) >= 2:
                predicted_groups.append(sorted(group))
        hidden_f1, _, _ = _match_metrics(predicted_groups, groups)
        hidden_obs.append(hidden_f1)
        mapping = _mapping(predicted_groups, groups)
        predicted = (correlation >= threshold_skeleton).astype(np.int8)
        mapped = np.zeros_like(truth)
        for first, first_pred in enumerate(mapping):
            for second, second_pred in enumerate(mapping):
                if (
                    first_pred is not None
                    and second_pred is not None
                    and predicted[first_pred, second_pred]
                ):
                    mapped[first, second] = 1
        skeleton_score = _skeleton_f1(
            mapped[:count, :count], truth[:count, :count]
        )
        skeleton.append(skeleton_score)
        exact.append(
            1.0
            if hidden_f1 == 1.0 and skeleton_score == 1.0
            else 0.0
        )
    return {
        "hidden_obs_f1": float(np.mean(hidden_obs)),
        "skeleton_f1": float(np.mean(skeleton)),
        "exact": float(np.mean(exact)),
    }


def _select_factor_thresholds(
    components: list[
        tuple[np.ndarray, np.ndarray, list[list[int]], np.ndarray]
    ],
) -> tuple[float, float, dict[str, float]]:
    best = (0.3, 0.3, -1.0)
    for threshold_loading in np.linspace(0.1, 0.7, 13):
        for threshold_skeleton in np.linspace(0.1, 0.9, 17):
            metrics = _factor_result_from_components(
                components,
                float(threshold_loading),
                float(threshold_skeleton),
            )
            score = metrics["hidden_obs_f1"] + metrics["skeleton_f1"]
            if score > best[2]:
                best = (
                    float(threshold_loading),
                    float(threshold_skeleton),
                    score,
                )
    return (
        best[0],
        best[1],
        _factor_result_from_components(components, best[0], best[1]),
    )


def _digest(data: dict[str, Any]) -> str:
    return _data_digest(
        {
            "residual": data["residual"],
            "hidden": data["hidden"],
            "skeleton": data["skeleton"].reshape(len(data["split"]), -1),
            "split": data["split"],
        }
    )


def run_hidden_graph(
    config: HiddenGraphConfig | None = None,
) -> dict[str, Any]:
    config = config or HiddenGraphConfig()
    before = _frozen_world_hash()
    data = _generate_data(config)
    replay = _generate_data(config)
    after = _frozen_world_hash()
    val = {key: data[key][data["split"] == "val"] for key in ("residual", "hidden", "skeleton")}
    val["groups"] = [
        data["groups"][i]
        for i in np.flatnonzero(data["split"] == "val")
    ]
    test = {key: data[key][data["split"] == "test"] for key in ("residual", "hidden", "skeleton")}
    test["groups"] = [
        data["groups"][i]
        for i in np.flatnonzero(data["split"] == "test")
    ]
    oracle_threshold, oracle_val = _select_oracle_threshold(val)
    oracle_test = _oracle_skeleton(test, oracle_threshold)
    val_components = _factor_components(val)
    test_components = _factor_components(test)
    loading_threshold, skeleton_threshold, factor_val = (
        _select_factor_thresholds(val_components)
    )
    factor_test = _factor_result_from_components(
        test_components, loading_threshold, skeleton_threshold
    )
    expected_graphs = (
        len(config.train_families) * config.train_graphs_per_family
        + config.val_graphs
        + config.test_graphs
    )
    gates = {
        "H1_data_valid": len(data["split"]) == expected_graphs,
        "H2_oracle_skeleton": oracle_test >= 0.70,
        "H3_hidden_obs": factor_test["hidden_obs_f1"] >= 0.60,
        "H4_hidden_skeleton": factor_test["skeleton_f1"] >= 0.40,
        "H5_exact_graph": factor_test["exact"] >= 0.10,
        "H6_replay_hash": (
            _digest(data) == _digest(replay) and before == after
        ),
        "H7_reported": True,
    }
    return {
        "experiment": HIDDEN_GRAPH_EXPERIMENT,
        "task": HIDDEN_GRAPH_TASK_ID,
        "config": {
            "train_families": list(config.train_families),
            "val_family": config.val_family,
            "test_family": config.test_family,
            "train_graphs_per_family": config.train_graphs_per_family,
            "val_graphs": config.val_graphs,
            "test_graphs": config.test_graphs,
            "train_seed_start": config.train_seed_start,
            "val_seed_start": config.val_seed_start,
            "test_seed_start": config.test_seed_start,
            "interventions": config.interventions,
            "noise": config.noise,
        },
        "data": {
            "graphs": int(len(data["split"])),
            "train_graphs": int((data["split"] == "train").sum()),
            "val_graphs": int((data["split"] == "val").sum()),
            "test_graphs": int((data["split"] == "test").sum()),
        },
        "oracle": {
            "threshold": oracle_threshold,
            "val_skeleton_f1": oracle_val,
            "test_skeleton_f1": oracle_test,
        },
        "factor": {
            "loading_threshold": loading_threshold,
            "skeleton_threshold": skeleton_threshold,
            "val": factor_val,
            "test": factor_test,
        },
        "gates": gates,
        "standard": all(gates.values()),
        "challenge": bool(gates["H1_data_valid"] and not all(gates.values())),
    }


def write_hidden_graph_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "hidden_graph_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Full latent-graph feasibility audit",
        "",
        "The factor stage uses oracle residualization and oracle hidden count.",
        f"- graphs: {report['data']['graphs']}",
        f"- oracle skeleton F1: {report['oracle']['test_skeleton_f1']:.3f}",
        "",
        "| stage | hidden→obs F1 | hidden skeleton F1 | exact |",
        "|---|---:|---:|---:|",
        f"| factor analysis | {report['factor']['test']['hidden_obs_f1']:.3f} | "
        f"{report['factor']['test']['skeleton_f1']:.3f} | "
        f"{report['factor']['test']['exact']:.3f} |",
        "",
        "## Gates",
        "",
        "| Gate | Result |",
        "|---|---|",
    ]
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "hidden_graph_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
