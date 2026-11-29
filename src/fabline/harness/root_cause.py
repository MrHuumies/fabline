"""Root-cause diagnosis on a seeded fault-propagation graph.

This is an offline task layer. A hidden root node fails; the fault propagates
forward through a directed acyclic graph; four leaf sensors report noisy
severity. The model must rank the candidate root nodes. Train and test use
different topology families, so the task tests whether graph structure is used
rather than whether a fixed topology is memorized.

This is root-cause diagnosis, not full edge recovery. The graph is observed;
the causal direction is known. Edge recovery from interventions is a separate
pre-registration.
"""

from __future__ import annotations

import hashlib
import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.metrics import calibration_metrics
from fabline.worlds.factory.config import FactoryConfig
from fabline.worlds.factory.world import FactoryWorld

ROOT_CAUSE_TASK_ID = "factory.fault.root-cause.v1"
ROOT_CAUSE_TASK_VERSION = "0.1.0"

NODE_COUNT = 10
CANDIDATE_COUNT = 6
SENSOR_COUNT = 4
LAYERS = ((0, 1, 2), (3, 4, 5), (6, 7, 8, 9))


@dataclass(frozen=True)
class RootCauseConfig:
    train_families: tuple[int, ...] = (0, 1)
    val_family: int = 2
    test_family: int = 3
    train_episodes_per_family: int = 160
    val_episodes: int = 80
    test_episodes: int = 160
    train_seed_start: int = 95_000
    val_seed_start: int = 97_000
    test_seed_start: int = 99_000
    noise: float = 0.05
    graph_seed_offset: int = 104_729
    propagation_seed_offset: int = 7_919

    def __post_init__(self) -> None:
        if not self.train_families:
            raise ValueError("train_families must not be empty")
        if set(self.train_families) & {self.val_family, self.test_family}:
            raise ValueError("train, validation, and test families must differ")
        if self.val_family == self.test_family:
            raise ValueError("validation and test families must differ")
        if self.train_episodes_per_family <= 0:
            raise ValueError("train episodes must be positive")
        if self.val_episodes <= 0 or self.test_episodes <= 0:
            raise ValueError("validation and test episodes must be positive")
        if self.train_seed_start < 0 or self.val_seed_start < 0:
            raise ValueError("seed starts must be non-negative")
        if self.test_seed_start < 0:
            raise ValueError("seed starts must be non-negative")
        if self.noise < 0.0:
            raise ValueError("noise must be non-negative")


def _graph(seed: int, family: int) -> tuple[np.ndarray, dict[tuple[int, int], float]]:
    rng = random.Random(seed * 104_729 + 17)
    edges: set[tuple[int, int]] = set()
    if family == 0:
        for lower, upper in zip(LAYERS, LAYERS[1:], strict=False):
            for source in lower:
                for target in upper:
                    if rng.random() < 0.60:
                        edges.add((source, target))
            for source in lower:
                if not any(left == source for left, _ in edges):
                    edges.add((source, rng.choice(upper)))
            for target in upper:
                if not any(right == target for _, right in edges):
                    edges.add((rng.choice(lower), target))
    elif family == 1:
        for index in range(NODE_COUNT - 1):
            edges.add((index, index + 1))
        for index in range(NODE_COUNT - 2):
            if rng.random() < 0.50:
                edges.add((index, index + 2))
        for _ in range(5):
            source = rng.randrange(0, NODE_COUNT - 2)
            target = rng.randrange(source + 1, min(NODE_COUNT, source + 4))
            edges.add((source, target))
    elif family == 2:
        edges.add((0, 1))
        edges.add((0, 2))
        for hub in (1, 2):
            for target in rng.sample(range(3, 6), 2):
                edges.add((hub, target))
        for source in range(3, 6):
            for target in rng.sample(range(6, 10), 2):
                edges.add((source, target))
        for sensor in range(6, 10):
            if not any(right == sensor for _, right in edges):
                edges.add((rng.randrange(3, 6), sensor))
    else:
        for source in range(NODE_COUNT):
            for target in range(source + 1, NODE_COUNT):
                if rng.random() < 0.20:
                    edges.add((source, target))
        for source in range(NODE_COUNT - 1):
            if not any(left == source for left, _ in edges):
                edges.add((source, rng.randrange(source + 1, NODE_COUNT)))
        for target in range(1, NODE_COUNT):
            if not any(right == target for _, right in edges):
                edges.add((rng.randrange(0, target), target))

    adjacency = np.zeros((NODE_COUNT, NODE_COUNT), dtype=np.float32)
    for source, target in edges:
        adjacency[source, target] = 1.0
    _ensure_candidate_paths(adjacency, rng)
    weights = {
        (source, int(target)): rng.uniform(0.65, 0.98)
        for source in range(NODE_COUNT)
        for target in np.flatnonzero(adjacency[source])
    }
    return adjacency, weights


def _reachable(adjacency: np.ndarray, source: int, targets: range) -> bool:
    seen = {source}
    stack = [source]
    while stack:
        current = stack.pop()
        for raw_target in np.flatnonzero(adjacency[current]):
            target = int(raw_target)
            if target in seen:
                continue
            seen.add(target)
            stack.append(target)
    return any(target in seen for target in targets)


def _ensure_candidate_paths(
    adjacency: np.ndarray,
    rng: random.Random,
) -> None:
    """Every candidate root must have a path to at least one sensor."""

    sensors = range(NODE_COUNT - SENSOR_COUNT, NODE_COUNT)
    for candidate in range(CANDIDATE_COUNT):
        if _reachable(adjacency, candidate, sensors):
            continue
        later = list(range(candidate + 1, NODE_COUNT))
        rng.shuffle(later)
        for target in later:
            adjacency[candidate, target] = 1.0
            if _reachable(adjacency, candidate, sensors):
                break


def _shortest_paths(adjacency: np.ndarray) -> np.ndarray:
    distance = np.full(
        (NODE_COUNT, NODE_COUNT), NODE_COUNT + 1, dtype=np.int32
    )
    for node in range(NODE_COUNT):
        distance[node, node] = 0
    for source in range(NODE_COUNT):
        for target in np.flatnonzero(adjacency[source]):
            distance[source, int(target)] = 1
    for middle in range(NODE_COUNT):
        for source in range(NODE_COUNT):
            for target_index in range(NODE_COUNT):
                through = (
                    distance[source, middle]
                    + distance[middle, target_index]
                )
                if through < distance[source, target_index]:
                    distance[source, target_index] = through
    return distance


def _episode(
    seed: int,
    family: int,
    noise: float,
) -> dict[str, Any]:
    adjacency, weights = _graph(seed, family)
    rng = random.Random(seed * 7_919 + 3)
    root = rng.randrange(CANDIDATE_COUNT)
    severity = np.zeros(NODE_COUNT, dtype=np.float32)
    severity[root] = 1.0
    # Edges only point forward, so index order is topological.
    for source in range(NODE_COUNT):
        for target in np.flatnonzero(adjacency[source]):
            target_id = int(target)
            propagated = severity[source] * weights[(source, target_id)]
            if propagated > severity[target_id]:
                severity[target_id] = propagated

    sensors = np.arange(NODE_COUNT - SENSOR_COUNT, NODE_COUNT)
    sensor_values = np.clip(
        severity[sensors]
        + np.asarray(
            [rng.gauss(0.0, noise) for _ in sensors],
            dtype=np.float32,
        ),
        0.0,
        1.0,
    ).astype(np.float32)
    distance = _shortest_paths(adjacency)

    flat_rows: list[np.ndarray] = []
    graph_rows: list[np.ndarray] = []
    labels = np.zeros(CANDIDATE_COUNT, dtype=np.float32)
    labels[root] = 1.0
    for candidate in range(CANDIDATE_COUNT):
        layer = 0 if candidate < 3 else 1 if candidate < 6 else 2
        flat = np.asarray(
            [
                layer / 2.0,
                float(adjacency[candidate].sum()) / NODE_COUNT,
                float(adjacency[:, candidate].sum()) / NODE_COUNT,
                1.0 if candidate < 3 else 0.0,
                *sensor_values.tolist(),
            ],
            dtype=np.float32,
        )
        reach = []
        inverse_distance = []
        active = []
        weighted = []
        upstream = []
        for index, sensor in enumerate(sensors):
            sensor_distance = int(distance[candidate, sensor])
            reachable = sensor_distance <= NODE_COUNT
            reach.append(1.0 if reachable else 0.0)
            inverse_distance.append(
                min(3, sensor_distance) / 3.0 if reachable else 1.0
            )
            active.append(1.0 if sensor_values[index] > 0.35 else 0.0)
            weighted.append(
                float(sensor_values[index]) / (1.0 + sensor_distance)
                if reachable
                else 0.0
            )
            upstream.append(
                1.0 if distance[sensor, candidate] <= NODE_COUNT else 0.0
            )
        graph = np.concatenate(
            [
                flat,
                np.asarray(reach, dtype=np.float32),
                np.asarray(inverse_distance, dtype=np.float32),
                np.asarray(active, dtype=np.float32),
                np.asarray(weighted, dtype=np.float32),
                np.asarray(upstream, dtype=np.float32),
            ]
        ).astype(np.float32)
        flat_rows.append(flat)
        graph_rows.append(graph)

    return {
        "candidate_features": np.stack(flat_rows).astype(np.float32),
        "graph_features": np.stack(graph_rows).astype(np.float32),
        "labels": labels,
        "root": root,
        "sensor_values": sensor_values,
        "adjacency": adjacency,
        "family": family,
    }


def generate_root_cause_data(
    cfg: RootCauseConfig | None = None,
) -> dict[str, np.ndarray]:
    cfg = cfg or RootCauseConfig()
    candidate_features: list[np.ndarray] = []
    graph_features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    roots: list[int] = []
    splits: list[str] = []
    families: list[int] = []
    sensor_values: list[np.ndarray] = []
    adjacency: list[np.ndarray] = []

    def append(
        seed: int,
        family: int,
        split: str,
    ) -> None:
        episode = _episode(seed, family, cfg.noise)
        candidate_features.append(episode["candidate_features"])
        graph_features.append(episode["graph_features"])
        labels.append(episode["labels"])
        roots.append(int(episode["root"]))
        splits.append(split)
        families.append(family)
        sensor_values.append(episode["sensor_values"])
        adjacency.append(episode["adjacency"])

    for family in cfg.train_families:
        for offset in range(cfg.train_episodes_per_family):
            append(
                cfg.train_seed_start + family * 1_000 + offset,
                family,
                "train",
            )
    for offset in range(cfg.val_episodes):
        append(
            cfg.val_seed_start + cfg.val_family * 1_000 + offset,
            cfg.val_family,
            "val",
        )
    for offset in range(cfg.test_episodes):
        append(
            cfg.test_seed_start + cfg.test_family * 1_000 + offset,
            cfg.test_family,
            "test",
        )

    return {
        "candidate_features": np.stack(candidate_features),
        "graph_features": np.stack(graph_features),
        "labels": np.stack(labels),
        "root": np.asarray(roots, dtype=np.int32),
        "split": np.asarray(splits),
        "family": np.asarray(families, dtype=np.int32),
        "sensor_values": np.stack(sensor_values),
        "adjacency": np.stack(adjacency),
    }


def _data_digest(data: dict[str, np.ndarray]) -> str:
    digest = hashlib.sha256()
    for key in sorted(data):
        digest.update(key.encode("utf-8"))
        digest.update(np.asarray(data[key]).tobytes())
    return digest.hexdigest()


def _episode_scores(
    probabilities: np.ndarray,
    roots: np.ndarray,
) -> dict[str, float]:
    order = np.argsort(-probabilities, axis=1)
    top1 = float(np.mean(order[:, 0] == roots))
    top3 = float(np.mean(np.any(order[:, :3] == roots[:, None], axis=1)))
    matches = np.argmax(order == roots[:, None], axis=1)
    reciprocal = float(np.mean(1.0 / (1.0 + matches)))
    return {"top1": top1, "top3": top3, "mrr": reciprocal}


def _fit_classifier(
    kind: str,
    features: np.ndarray,
    labels: np.ndarray,
) -> Any:
    if kind == "gbdt":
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
    features: np.ndarray,
    kind: str,
) -> dict[str, Any]:
    splits = data["split"]
    train = splits == "train"
    val = splits == "val"
    test = splits == "test"
    roots = data["root"]
    model = _fit_classifier(
        kind,
        features[train].reshape(-1, features.shape[-1]),
        data["labels"][train].reshape(-1),
    )
    result: dict[str, Any] = {"kind": kind}
    for name, mask in (("val", val), ("test", test)):
        probabilities = model.predict_proba(
            features[mask].reshape(-1, features.shape[-1])
        )[:, 1]
        per_episode = probabilities.reshape(int(mask.sum()), CANDIDATE_COUNT)
        scores = _episode_scores(per_episode, roots[mask])
        calibration = calibration_metrics(
            data["labels"][mask].reshape(-1),
            probabilities,
        )
        result[name] = {
            **scores,
            "ece": float(calibration["ece"]),
            "brier": float(calibration["brier"]),
            "candidate_accuracy": float(calibration["accuracy"]),
        }
    return result


def _prior_scores(data: dict[str, np.ndarray]) -> dict[str, float]:
    train = data["split"] == "train"
    counts = np.bincount(
        data["root"][train], minlength=CANDIDATE_COUNT
    ).astype(np.float64)
    prior = counts / max(1.0, counts.sum())
    probabilities = np.tile(prior, (int((data["split"] == "test").sum()), 1))
    return _episode_scores(probabilities, data["root"][data["split"] == "test"])


def _downstream_scores(data: dict[str, np.ndarray]) -> dict[str, float]:
    test = data["split"] == "test"
    roots = data["root"][test]
    sensors = data["sensor_values"][test]
    adjacency = data["adjacency"][test]
    scores = np.zeros((int(test.sum()), CANDIDATE_COUNT), dtype=np.float64)
    for episode in range(scores.shape[0]):
        distance = _shortest_paths(adjacency[episode])
        for candidate in range(CANDIDATE_COUNT):
            total = 0.0
            for index in range(SENSOR_COUNT):
                sensor = NODE_COUNT - SENSOR_COUNT + index
                if distance[candidate, sensor] <= NODE_COUNT:
                    total += float(sensors[episode, index]) / (
                        1.0 + float(distance[candidate, sensor])
                    )
            scores[episode, candidate] = total
    return _episode_scores(scores, roots)


def _frozen_world_hash() -> str:
    world = FactoryWorld(FactoryConfig())
    return world.state_hash()


def run_root_cause(
    cfg: RootCauseConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or RootCauseConfig()
    before = _frozen_world_hash()
    data = generate_root_cause_data(cfg)
    replay_data = generate_root_cause_data(cfg)
    after = _frozen_world_hash()

    flat = data["candidate_features"]
    graph = data["graph_features"]
    results: dict[str, Any] = {
        "prior": {"test": _prior_scores(data)},
        "downstream": {"test": _downstream_scores(data)},
    }
    for name, kind in (("flat_gbdt", "gbdt"), ("flat_mlp", "mlp")):
        results[name] = _evaluate_learned(data, flat, kind)
    for name, kind in (("graph_gbdt", "gbdt"), ("graph_mlp", "mlp")):
        results[name] = _evaluate_learned(data, graph, kind)

    flat_names = ("flat_gbdt", "flat_mlp")
    graph_names = ("graph_gbdt", "graph_mlp")
    best_flat = max(
        flat_names, key=lambda name: float(results[name]["val"]["top1"])
    )
    best_graph = max(
        graph_names, key=lambda name: float(results[name]["val"]["top1"])
    )
    graph_test = results[best_graph]["test"]
    flat_test = results[best_flat]["test"]
    prior = results["prior"]["test"]
    downstream = results["downstream"]["test"]
    gates = {
        "H1_task_validity": float(downstream["top1"])
        >= float(prior["top1"]) + 0.10,
        "H2_graph_gain": float(graph_test["top1"])
        >= float(flat_test["top1"]) + 0.10,
        "H3_root_cause": float(graph_test["top1"]) >= 0.60,
        "H4_calibration": float(graph_test["ece"]) <= 0.10,
        "H5_replay": _data_digest(data) == _data_digest(replay_data),
        "H6_frozen_hash": before == after,
    }
    return {
        "task": ROOT_CAUSE_TASK_ID,
        "config": {
            "train_families": list(cfg.train_families),
            "val_family": cfg.val_family,
            "test_family": cfg.test_family,
            "train_episodes_per_family": cfg.train_episodes_per_family,
            "val_episodes": cfg.val_episodes,
            "test_episodes": cfg.test_episodes,
            "train_seed_start": cfg.train_seed_start,
            "val_seed_start": cfg.val_seed_start,
            "test_seed_start": cfg.test_seed_start,
            "noise": cfg.noise,
            "node_count": NODE_COUNT,
            "candidate_count": CANDIDATE_COUNT,
            "sensor_count": SENSOR_COUNT,
        },
        "data": {
            "episodes": int(len(data["root"])),
            "train_episodes": int((data["split"] == "train").sum()),
            "val_episodes": int((data["split"] == "val").sum()),
            "test_episodes": int((data["split"] == "test").sum()),
            "candidate_rows": int(data["labels"].size),
            "positive_rate": float(np.mean(data["labels"])),
            "train_topologies": list(cfg.train_families),
            "val_topology": cfg.val_family,
            "test_topology": cfg.test_family,
            "data_digest": _data_digest(data),
        },
        "results": results,
        "selected": {"graph": best_graph, "flat": best_flat},
        "gates": gates,
        "challenge": bool(
            gates["H1_task_validity"]
            and not (
                gates["H2_graph_gain"]
                and gates["H3_root_cause"]
                and gates["H4_calibration"]
            )
        ),
    }


def write_root_cause_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "root_cause_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Root-cause diagnosis on a fault-propagation graph",
        "",
        f"- task: `{report['task']}`",
        f"- train topologies: {report['data']['train_topologies']}; "
        f"val {report['data']['val_topology']}; "
        f"test {report['data']['test_topology']}",
        f"- episodes: {report['data']['episodes']} "
        f"({report['data']['train_episodes']} train, "
        f"{report['data']['val_episodes']} val, "
        f"{report['data']['test_episodes']} test)",
        f"- candidate rows: {report['data']['candidate_rows']}; "
        f"positive rate {report['data']['positive_rate']:.3f}",
        "",
        "| model | val top-1 | test top-1 | test top-3 | test MRR | test ECE |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        val = row.get("val", {})
        test = row["test"]
        lines.append(
            f"| {name} | "
            f"{float(val.get('top1', float('nan'))):.3f} | "
            f"{float(test['top1']):.3f} | "
            f"{float(test['top3']):.3f} | "
            f"{float(test['mrr']):.3f} | "
            f"{float(test.get('ece', float('nan'))):.3f} |"
        )
    lines.extend(
        [
            "",
            f"- selected graph model: {report['selected']['graph']}",
            f"- selected flat model: {report['selected']['flat']}",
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
    path = out / "root_cause_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
