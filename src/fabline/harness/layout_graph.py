"""Graph/tree policy for maximum-throughput layouts.

A small message-passing encoder sees module/composite nodes and parent-child
edges. It scores belt nodes without hand-engineered ancestor or spine features;
the 0125 structural policy is the observable-feature baseline.
"""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.layout_conditional import (
    HighThroughputPolicy,
    SpineOraclePolicy,
    _is_max,
    _metrics,
)
from fabline.harness.layout_structural import (
    LayoutStructuralConfig,
    StructuralPolicy,
)
from fabline.tasks.layout_grammar import (
    LayoutExpr,
    LayoutSpec,
    Module,
    ModuleType,
    Series,
    _base,
    _belt_count,
    _diamond,
    _replace_belt,
    canonical,
    count_modules,
    generate_layout,
    generate_layout_with_actions,
)

LAYOUT_GRAPH_EXPERIMENT = "0126"
MAX_NODES = 48
MAX_BELTS = 32
NUM_TYPES = 9
NODE_FEATURES = NUM_TYPES + 3
GLOBAL_FEATURES = 7
TYPE_INDEX = {
    ModuleType.MINER: 0,
    ModuleType.BELT: 1,
    ModuleType.SPLITTER: 2,
    ModuleType.MERGER: 3,
    ModuleType.FURNACE: 4,
    ModuleType.ASSEMBLER: 5,
    ModuleType.DEPOT: 6,
}

GraphRow = tuple[LayoutExpr, list[float], int, int]


def _torch() -> Any:
    import torch  # type: ignore[import-not-found,unused-ignore]

    torch.set_num_threads(1)
    torch.manual_seed(0)
    return torch


@dataclass(frozen=True)
class LayoutGraphConfig:
    configurations: tuple[tuple[str, int], ...] = (
        ("ingot", 14),
        ("gear", 16),
        ("ingot", 20),
        ("gear", 22),
    )
    train_layouts: int = 2_000
    samples: int = 200
    seed_start: int = 70_000
    eval_start: int = 110_000
    epochs: int = 60
    hidden: int = 64
    layers: int = 3
    batch_size: int = 64
    learning_rate: float = 1e-3

    def __post_init__(self) -> None:
        if not self.configurations:
            raise ValueError("configurations must not be empty")
        if self.train_layouts <= 0 or self.samples <= 0:
            raise ValueError("counts must be positive")
        if self.layers <= 0:
            raise ValueError("layers must be positive")


def _count_kind(expr: LayoutExpr, kind: ModuleType) -> int:
    if isinstance(expr, Module):
        return 1 if expr.kind is kind else 0
    return sum(_count_kind(child, kind) for child in expr.children)


def _global_features(
    target: str,
    budget: int,
    step: int,
    belts: int,
    modules: int,
    diamonds: int,
) -> list[float]:
    return [
        1.0 if target == "ingot" else 0.0,
        1.0 if target == "gear" else 0.0,
        budget / 32.0,
        step / 20.0,
        belts / 32.0,
        modules / budget,
        diamonds / budget,
    ]


def _build_graph(
    expr: LayoutExpr,
) -> tuple[np.ndarray, np.ndarray, list[int]]:
    types: list[int] = []
    depths: list[int] = []
    child_indices: list[int] = []
    child_counts: list[int] = []
    parents: list[int] = []
    belt_nodes: list[int] = []

    def add(
        node: LayoutExpr,
        depth: int,
        child_index: int,
        child_count: int,
        parent: int,
    ) -> None:
        index = len(types)
        if isinstance(node, Module):
            types.append(TYPE_INDEX[node.kind])
            depths.append(depth)
            child_indices.append(child_index)
            child_counts.append(0)
            parents.append(parent)
            if node.kind is ModuleType.BELT:
                belt_nodes.append(index)
            return
        types.append(7 if isinstance(node, Series) else 8)
        depths.append(depth)
        child_indices.append(child_index)
        child_counts.append(len(node.children))
        parents.append(parent)
        for offset, child in enumerate(node.children):
            add(
                child,
                depth + 1,
                offset,
                len(node.children),
                index,
            )

    add(expr, 0, 0, 1, -1)
    count = len(types)
    features = np.zeros((count, NODE_FEATURES), dtype=np.float32)
    for index in range(count):
        features[index, types[index]] = 1.0
        features[index, NUM_TYPES] = depths[index] / 10.0
        features[index, NUM_TYPES + 1] = child_indices[index] / 10.0
        features[index, NUM_TYPES + 2] = child_counts[index] / 10.0
    adjacency = np.zeros((count, count), dtype=np.float32)
    for index, parent in enumerate(parents):
        if parent >= 0:
            adjacency[index, parent] = 1.0
            adjacency[parent, index] = 1.0
    np.fill_diagonal(adjacency, 1.0)
    return features, adjacency, belt_nodes


def _collect(
    target: str,
    budget: int,
    seeds: list[int],
) -> tuple[list[GraphRow], int]:
    rows: list[GraphRow] = []
    kept = 0
    for seed in seeds:
        spec, actions = generate_layout_with_actions(seed, target, budget)
        if not _is_max(target, spec.root):
            continue
        kept += 1
        current = _base(target)
        for step, (kind, index, belts) in enumerate(actions):
            global_row = _global_features(
                target,
                budget,
                step,
                belts,
                count_modules(current),
                _count_kind(current, ModuleType.SPLITTER),
            )
            rows.append(
                (
                    current,
                    global_row,
                    index,
                    0 if kind == "diamond" else 1,
                )
            )
            replacement = (
                _diamond()
                if kind == "diamond"
                else Series((Module(ModuleType.BELT), Module(ModuleType.BELT)))
            )
            current = _replace_belt(current, index, replacement, [0])
    return rows, kept


def _precompute(
    rows: list[GraphRow],
    torch: Any,
) -> tuple[Any, Any, Any, Any, Any, Any, Any, Any]:
    count = len(rows)
    node_features = np.zeros(
        (count, MAX_NODES, NODE_FEATURES), dtype=np.float32
    )
    adjacency = np.zeros(
        (count, MAX_NODES, MAX_NODES), dtype=np.float32
    )
    node_mask = np.zeros((count, MAX_NODES), dtype=np.float32)
    belt_index = np.zeros((count, MAX_BELTS), dtype=np.int64)
    belt_mask = np.zeros((count, MAX_BELTS), dtype=np.float32)
    globals_ = np.zeros((count, GLOBAL_FEATURES), dtype=np.float32)
    y_index = np.zeros(count, dtype=np.int64)
    y_kind = np.zeros(count, dtype=np.int64)
    for row, (expr, global_row, index, kind) in enumerate(rows):
        features, edges, belts = _build_graph(expr)
        nodes = min(len(features), MAX_NODES)
        node_features[row, :nodes] = features[:nodes]
        adjacency[row, :nodes, :nodes] = edges[:nodes, :nodes]
        node_mask[row, :nodes] = 1.0
        belts_kept = min(len(belts), MAX_BELTS)
        belt_index[row, :belts_kept] = belts[:belts_kept]
        belt_mask[row, :belts_kept] = 1.0
        globals_[row] = np.asarray(global_row, dtype=np.float32)
        y_index[row] = min(index, MAX_BELTS - 1)
        y_kind[row] = kind
    return (
        torch.as_tensor(node_features),
        torch.as_tensor(adjacency),
        torch.as_tensor(node_mask),
        torch.as_tensor(belt_index),
        torch.as_tensor(belt_mask),
        torch.as_tensor(globals_),
        torch.as_tensor(y_index),
        torch.as_tensor(y_kind),
    )


class GraphPolicy:
    def __init__(self, cfg: LayoutGraphConfig) -> None:
        self.cfg = cfg
        self.torch = _torch()
        self.model: Any | None = None

    def fit(
        self,
        train_seeds: dict[tuple[str, int], list[int]],
    ) -> dict[str, Any]:
        torch = self.torch
        from torch import nn

        rows: list[GraphRow] = []
        high_layouts: dict[str, int] = {}
        for (target, budget), seeds in train_seeds.items():
            collected, kept = _collect(target, budget, seeds)
            rows.extend(collected)
            high_layouts[f"{target}_{budget}"] = kept
        if not rows:
            raise RuntimeError("no maximum-throughput training layouts")
        data = _precompute(rows, torch)
        (
            node_features,
            adjacency,
            node_mask,
            belt_index,
            belt_mask,
            globals_,
            y_index,
            y_kind,
        ) = data
        hidden = self.cfg.hidden
        layers = self.cfg.layers
        torch.manual_seed(0)

        class Net(nn.Module):  # type: ignore[misc,unused-ignore]
            def __init__(self) -> None:
                super().__init__()
                self.node_in = nn.Linear(NODE_FEATURES, hidden)
                self.layers = nn.ModuleList(
                    [
                        nn.Sequential(
                            nn.Linear(2 * hidden, hidden),
                            nn.ReLU(),
                            nn.Linear(hidden, hidden),
                        )
                        for _ in range(layers)
                    ]
                )
                self.belt = nn.Sequential(
                    nn.Linear(hidden + GLOBAL_FEATURES, hidden),
                    nn.ReLU(),
                    nn.Linear(hidden, 1),
                )
                self.kind = nn.Sequential(
                    nn.Linear(hidden + GLOBAL_FEATURES, hidden),
                    nn.ReLU(),
                    nn.Linear(hidden, 2),
                )

            def forward(
                self,
                values: Any,
                edges: Any,
                mask: Any,
                belts: Any,
                belt_keep: Any,
                scalars: Any,
            ) -> tuple[Any, Any]:
                hidden_state = self.node_in(values)
                for layer in self.layers:
                    degree = edges.sum(-1, keepdim=True).clamp(min=1)
                    message = edges @ hidden_state / degree
                    hidden_state = hidden_state + layer(
                        torch.cat([hidden_state, message], dim=-1)
                    )
                    hidden_state = hidden_state * mask.unsqueeze(-1)
                denominator = mask.sum(1, keepdim=True).clamp(min=1)
                global_state = (
                    hidden_state * mask.unsqueeze(-1)
                ).sum(1) / denominator
                gather = belts.unsqueeze(-1).expand(
                    -1, -1, hidden_state.size(-1)
                )
                belt_state = torch.gather(hidden_state, 1, gather)
                scalar_state = scalars.unsqueeze(1).expand(
                    -1, belt_state.size(1), -1
                )
                scores = self.belt(
                    torch.cat([belt_state, scalar_state], dim=-1)
                ).squeeze(-1)
                scores = scores.masked_fill(belt_keep < 0.5, -1e9)
                kind = self.kind(
                    torch.cat([global_state, scalars], dim=-1)
                )
                return scores, kind

        model = Net()
        self.model = model
        optimizer = torch.optim.Adam(
            model.parameters(), lr=self.cfg.learning_rate
        )
        order = np.arange(len(rows))
        shuffle_rng = np.random.default_rng(0)
        for _ in range(self.cfg.epochs):
            shuffle_rng.shuffle(order)
            for start in range(0, len(order), self.cfg.batch_size):
                batch = torch.as_tensor(
                    order[start : start + self.cfg.batch_size]
                )
                scores, kind = model(
                    node_features[batch],
                    adjacency[batch],
                    node_mask[batch],
                    belt_index[batch],
                    belt_mask[batch],
                    globals_[batch],
                )
                loss = torch.nn.functional.cross_entropy(
                    scores, y_index[batch]
                ) + torch.nn.functional.cross_entropy(kind, y_kind[batch])
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
        return {
            "rows": len(rows),
            "parameters": int(sum(p.numel() for p in model.parameters())),
            "epochs": self.cfg.epochs,
            "layers": self.cfg.layers,
            "high_layouts": high_layouts,
        }

    def sample(
        self,
        target: str,
        budget: int,
        rng: random.Random,
    ) -> LayoutSpec:
        torch = self.torch
        if self.model is None:
            raise RuntimeError("graph policy is not fitted")
        current = _base(target)
        step = 0
        while True:
            count = count_modules(current)
            belts = _belt_count(current)
            options: list[int] = []
            if count + 3 <= budget:
                options.append(0)
            if count + 1 <= budget:
                options.append(1)
            if not options or belts == 0:
                break
            global_row = _global_features(
                target,
                budget,
                step,
                belts,
                count,
                _count_kind(current, ModuleType.SPLITTER),
            )
            features, edges, belt_nodes = _build_graph(current)
            nodes = len(features)
            belts_available = len(belt_nodes)
            values = torch.zeros((1, MAX_NODES, NODE_FEATURES))
            adjacency = torch.zeros((1, MAX_NODES, MAX_NODES))
            mask = torch.zeros((1, MAX_NODES))
            belt_tensor = torch.zeros((1, MAX_BELTS), dtype=torch.int64)
            belt_keep = torch.zeros((1, MAX_BELTS))
            values[0, :nodes] = torch.as_tensor(features)
            adjacency[0, :nodes, :nodes] = torch.as_tensor(edges)
            mask[0, :nodes] = 1.0
            belt_tensor[0, :belts_available] = torch.as_tensor(belt_nodes)
            belt_keep[0, :belts_available] = 1.0
            scalars = torch.as_tensor(
                np.asarray([global_row], dtype=np.float32)
            )
            with torch.no_grad():
                scores, kind = self.model(
                    values,
                    adjacency,
                    mask,
                    belt_tensor,
                    belt_keep,
                    scalars,
                )
            kind_probs = torch.softmax(kind[0], dim=-1).numpy()
            weights = np.asarray(
                [kind_probs[code] for code in options], dtype=np.float64
            )
            weights /= weights.sum()
            kind_code = int(
                rng.choices(options, weights=weights.tolist())[0]
            )
            belt_probs = torch.softmax(
                scores[0, :belts_available], dim=-1
            ).numpy()
            index = int(
                rng.choices(
                    range(belts_available),
                    weights=belt_probs.tolist(),
                )[0]
            )
            replacement = (
                _diamond()
                if kind_code == 0
                else Series((Module(ModuleType.BELT), Module(ModuleType.BELT)))
            )
            current = _replace_belt(current, index, replacement, [0])
            step += 1
        return LayoutSpec(target, budget, current)


def _mean_success(results: dict[str, Any], policy: str) -> float:
    return float(
        sum(
            float(row[policy]["success_rate"])
            for row in results.values()
        )
        / len(results)
    )


def run_layout_graph(
    cfg: LayoutGraphConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or LayoutGraphConfig()
    train_seeds = {
        (target, budget): [
            cfg.seed_start + offset for offset in range(cfg.train_layouts)
        ]
        for target, budget in cfg.configurations
    }
    graph = GraphPolicy(cfg)
    graph_model = graph.fit(train_seeds)
    structural_cfg = LayoutStructuralConfig(
        configurations=cfg.configurations,
        train_layouts=cfg.train_layouts,
        samples=cfg.samples,
        seed_start=cfg.seed_start,
        eval_start=cfg.eval_start,
        epochs=cfg.epochs,
        hidden=cfg.hidden,
        batch_size=cfg.batch_size,
        learning_rate=cfg.learning_rate,
    )
    structural = StructuralPolicy(structural_cfg, include_spine=False)
    structural.fit(train_seeds)
    results: dict[str, Any] = {}
    for target, budget in cfg.configurations:
        train_signatures = {
            canonical(generate_layout(seed, target, budget).root)
            for seed in train_seeds[(target, budget)]
        }
        eval_seeds = [
            cfg.eval_start + offset for offset in range(cfg.samples)
        ]
        random_specs = [
            generate_layout(seed, target, budget) for seed in eval_seeds
        ]
        frequency = HighThroughputPolicy()
        frequency.fit(target, budget, train_seeds[(target, budget)])
        frequency_rng = random.Random(cfg.eval_start + 7_919)
        frequency_specs = [
            frequency.sample(target, budget, frequency_rng)
            for _ in eval_seeds
        ]
        structural_rng = random.Random(cfg.eval_start + 1_119)
        structural_specs = [
            structural.sample(target, budget, structural_rng)
            for _ in eval_seeds
        ]
        graph_rng = random.Random(cfg.eval_start + 2_119)
        graph_specs = [
            graph.sample(target, budget, graph_rng) for _ in eval_seeds
        ]
        oracle_specs = [
            SpineOraclePolicy().sample(target, budget, random.Random(0))
            for _ in eval_seeds
        ]
        results[f"{target}_{budget}"] = {
            "target": target,
            "budget": budget,
            "random": _metrics(
                random_specs,
                target=target,
                train_signatures=train_signatures,
            ),
            "high_frequency": _metrics(
                frequency_specs,
                target=target,
                train_signatures=train_signatures,
            ),
            "structural": _metrics(
                structural_specs,
                target=target,
                train_signatures=train_signatures,
            ),
            "graph": _metrics(
                graph_specs,
                target=target,
                train_signatures=train_signatures,
            ),
            "spine_oracle": _metrics(
                oracle_specs,
                target=target,
                train_signatures=train_signatures,
            ),
        }
    mean_success = {
        policy: _mean_success(results, policy)
        for policy in (
            "random",
            "high_frequency",
            "structural",
            "graph",
            "spine_oracle",
        )
    }
    gates = {
        "H1_graph_valid": all(
            row["graph"]["validity_rate"] >= 0.99
            for row in results.values()
        ),
        "H2_material_success_gain": (
            mean_success["graph"]
            >= mean_success["high_frequency"] + 0.15
        ),
        "H3_no_material_regression": all(
            row["graph"]["success_rate"]
            >= row["high_frequency"]["success_rate"] - 0.05
            for row in results.values()
        ),
        "H4_diversity_count": all(
            row["graph"]["unique"]
            >= 0.80 * row["high_frequency"]["unique"]
            for row in results.values()
        ),
        "H5_novelty": all(
            row["graph"]["novelty"]
            >= 0.80 * row["high_frequency"]["novelty"]
            for row in results.values()
        ),
        "H6_matches_structural": (
            mean_success["graph"]
            >= mean_success["structural"] - 0.05
        ),
        "H7_oracle_ceiling": all(
            row["spine_oracle"]["success_rate"] >= 0.99
            for row in results.values()
        ),
        "H8_reported": True,
    }
    return {
        "experiment": LAYOUT_GRAPH_EXPERIMENT,
        "task": "factory.layout.conditional.v1",
        "config": {
            "configurations": [
                {"target": target, "budget": budget}
                for target, budget in cfg.configurations
            ],
            "train_layouts": cfg.train_layouts,
            "samples": cfg.samples,
            "seed_start": cfg.seed_start,
            "eval_start": cfg.eval_start,
            "epochs": cfg.epochs,
            "hidden": cfg.hidden,
            "layers": cfg.layers,
        },
        "models": {"graph": graph_model},
        "results": results,
        "mean_success": mean_success,
        "gates": gates,
        "positive": all(gates.values()),
        "benchmark": "none; graph/tree conditional policy audit",
    }


def write_layout_graph_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "layout_graph_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Graph/tree conditional layout policy",
        "",
        f"- train layouts: {report['config']['train_layouts']}",
        f"- samples: {report['config']['samples']}",
        f"- epochs: {report['config']['epochs']}",
        f"- layers: {report['config']['layers']}",
        f"- model rows: {report['models']['graph']['rows']}",
        "",
        "| configuration | policy | valid | max success | unique | unique ratio | novelty |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        for policy in (
            "random",
            "high_frequency",
            "structural",
            "graph",
            "spine_oracle",
        ):
            item = row[policy]
            lines.append(
                f"| {name} | {policy} | {item['validity_rate']:.3f} | "
                f"{item['success_rate']:.3f} | {item['unique']} | "
                f"{item['unique_ratio']:.3f} | {item['novelty']:.3f} |"
            )
    lines.extend(["", "## Gates", "", "| Gate | Result |", "|---|---|"])
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "layout_graph_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
