"""Layout-aware structural policy for maximum-throughput layouts.

The policy scores each belt from structural features: depth, parent type,
ancestor counts, and belt position. The main policy has no explicit spine flag;
a control adds one. Both are trained only on maximum-throughput layouts.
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

LAYOUT_STRUCTURAL_EXPERIMENT = "0125"
MAX_BELTS = 32
GLOBAL_FEATURES = 7

ActionRow = tuple[list[list[float]], list[float], int, int]


def _torch() -> Any:
    import torch  # type: ignore[import-not-found,unused-ignore]

    torch.set_num_threads(1)
    torch.manual_seed(0)
    return torch


@dataclass(frozen=True)
class LayoutStructuralConfig:
    configurations: tuple[tuple[str, int], ...] = (
        ("ingot", 14),
        ("gear", 16),
        ("ingot", 20),
        ("gear", 22),
    )
    train_layouts: int = 2_000
    samples: int = 200
    seed_start: int = 70_000
    eval_start: int = 100_000
    epochs: int = 60
    hidden: int = 64
    batch_size: int = 64
    learning_rate: float = 1e-3

    def __post_init__(self) -> None:
        if not self.configurations:
            raise ValueError("configurations must not be empty")
        if self.train_layouts <= 0 or self.samples <= 0:
            raise ValueError("counts must be positive")


def _count_kind(expr: LayoutExpr, kind: ModuleType) -> int:
    if isinstance(expr, Module):
        return 1 if expr.kind is kind else 0
    return sum(_count_kind(child, kind) for child in expr.children)


def _belt_features(
    expr: LayoutExpr,
    *,
    include_spine: bool,
) -> list[list[float]]:
    rows: list[list[float]] = []

    def walk(
        node: LayoutExpr,
        depth: int,
        parent: str,
        parallel: int,
        series: int,
        child_index: int,
        siblings: int,
    ) -> None:
        if isinstance(node, Module):
            if node.kind is not ModuleType.BELT:
                return
            row = [
                depth / 10.0,
                child_index / 10.0,
                siblings / 10.0,
                1.0 if parent == "series" else 0.0,
                1.0 if parent == "parallel" else 0.0,
                parallel / 5.0,
                series / 10.0,
            ]
            if include_spine:
                row.append(1.0 if parallel == 0 else 0.0)
            row.append(len(rows) / MAX_BELTS)
            rows.append(row)
            return
        kind = "series" if isinstance(node, Series) else "parallel"
        for index, child in enumerate(node.children):
            walk(
                child,
                depth + 1,
                kind,
                parallel + (1 if kind == "parallel" else 0),
                series + (1 if kind == "series" else 0),
                index,
                len(node.children),
            )

    walk(expr, 0, "root", 0, 0, 0, 1)
    return rows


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


def _collect(
    target: str,
    budget: int,
    seeds: list[int],
    *,
    include_spine: bool,
) -> tuple[list[ActionRow], int]:
    rows: list[ActionRow] = []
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
            features = [
                row + global_row
                for row in _belt_features(
                    current, include_spine=include_spine
                )
            ]
            rows.append(
                (
                    features,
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


def _pad_batch(
    rows: list[ActionRow],
    input_dim: int,
    torch: Any,
) -> tuple[Any, Any, Any, Any, Any]:
    batch = len(rows)
    x = np.zeros((batch, MAX_BELTS, input_dim), dtype=np.float32)
    mask = np.zeros((batch, MAX_BELTS), dtype=np.float32)
    globals_ = np.zeros((batch, GLOBAL_FEATURES), dtype=np.float32)
    y_index = np.zeros(batch, dtype=np.int64)
    y_kind = np.zeros(batch, dtype=np.int64)
    for i, (features, global_row, index, kind) in enumerate(rows):
        count = min(len(features), MAX_BELTS)
        x[i, :count] = np.asarray(features[:count], dtype=np.float32)
        mask[i, :count] = 1.0
        globals_[i] = np.asarray(global_row, dtype=np.float32)
        y_index[i] = min(index, MAX_BELTS - 1)
        y_kind[i] = kind
    return (
        torch.as_tensor(x),
        torch.as_tensor(mask),
        torch.as_tensor(globals_),
        torch.as_tensor(y_index),
        torch.as_tensor(y_kind),
    )


class StructuralPolicy:
    def __init__(
        self,
        cfg: LayoutStructuralConfig,
        *,
        include_spine: bool,
    ) -> None:
        self.cfg = cfg
        self.include_spine = include_spine
        self.torch = _torch()
        self.model: Any | None = None

    def fit(
        self,
        train_seeds: dict[tuple[str, int], list[int]],
    ) -> dict[str, Any]:
        torch = self.torch
        from torch import nn

        rows: list[ActionRow] = []
        high_layouts: dict[str, int] = {}
        for (target, budget), seeds in train_seeds.items():
            collected, kept = _collect(
                target,
                budget,
                seeds,
                include_spine=self.include_spine,
            )
            rows.extend(collected)
            high_layouts[f"{target}_{budget}"] = kept
        if not rows:
            raise RuntimeError("no maximum-throughput training layouts")
        belt_features = 9 if self.include_spine else 8
        input_dim = belt_features + GLOBAL_FEATURES
        hidden = self.cfg.hidden

        class Net(nn.Module):  # type: ignore[misc,unused-ignore]
            def __init__(self) -> None:
                super().__init__()
                self.belt = nn.Sequential(
                    nn.Linear(input_dim, hidden),
                    nn.ReLU(),
                    nn.Linear(hidden, hidden),
                    nn.ReLU(),
                    nn.Linear(hidden, 1),
                )
                self.kind = nn.Sequential(
                    nn.Linear(GLOBAL_FEATURES, hidden),
                    nn.ReLU(),
                    nn.Linear(hidden, hidden),
                    nn.ReLU(),
                    nn.Linear(hidden, 2),
                )

            def forward(
                self, value: Any, mask: Any, globals_: Any
            ) -> tuple[Any, Any]:
                scores = self.belt(value).squeeze(-1)
                scores = scores.masked_fill(mask < 0.5, -1e9)
                return scores, self.kind(globals_)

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
                batch = [
                    rows[int(i)]
                    for i in order[start : start + self.cfg.batch_size]
                ]
                x, mask, globals_, y_index, y_kind = _pad_batch(
                    batch, input_dim, torch
                )
                scores, kind = model(x, mask, globals_)
                loss = torch.nn.functional.cross_entropy(
                    scores, y_index
                ) + torch.nn.functional.cross_entropy(kind, y_kind)
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
        return {
            "rows": len(rows),
            "parameters": int(sum(p.numel() for p in model.parameters())),
            "epochs": self.cfg.epochs,
            "high_layouts": high_layouts,
            "include_spine": self.include_spine,
        }

    def sample(
        self,
        target: str,
        budget: int,
        rng: random.Random,
    ) -> LayoutSpec:
        torch = self.torch
        if self.model is None:
            raise RuntimeError("structural policy is not fitted")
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
            features = [
                row + global_row
                for row in _belt_features(
                    current, include_spine=self.include_spine
                )
            ]
            x = torch.as_tensor(np.asarray([features], dtype=np.float32))
            mask = torch.ones((1, len(features)), dtype=torch.float32)
            globals_ = torch.as_tensor(
                np.asarray([global_row], dtype=np.float32)
            )
            with torch.no_grad():
                scores, kind = self.model(x, mask, globals_)
            kind_probs = torch.softmax(kind[0], dim=-1).numpy()
            weights = np.asarray(
                [kind_probs[code] for code in options], dtype=np.float64
            )
            weights /= weights.sum()
            kind_code = int(
                rng.choices(options, weights=weights.tolist())[0]
            )
            belt_probs = torch.softmax(scores[0], dim=-1).numpy()
            index = int(
                rng.choices(
                    range(len(features)),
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


def run_layout_structural(
    cfg: LayoutStructuralConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or LayoutStructuralConfig()
    train_seeds = {
        (target, budget): [
            cfg.seed_start + offset for offset in range(cfg.train_layouts)
        ]
        for target, budget in cfg.configurations
    }
    structural = StructuralPolicy(cfg, include_spine=False)
    structural_model = structural.fit(train_seeds)
    control = StructuralPolicy(cfg, include_spine=True)
    control_model = control.fit(train_seeds)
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
        control_rng = random.Random(cfg.eval_start + 1_219)
        control_specs = [
            control.sample(target, budget, control_rng)
            for _ in eval_seeds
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
            "structural_spine": _metrics(
                control_specs,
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
            "structural_spine",
            "spine_oracle",
        )
    }
    gates = {
        "H1_structural_valid": all(
            row["structural"]["validity_rate"] >= 0.99
            for row in results.values()
        ),
        "H2_material_success_gain": (
            mean_success["structural"]
            >= mean_success["high_frequency"] + 0.15
        ),
        "H3_no_material_regression": all(
            row["structural"]["success_rate"]
            >= row["high_frequency"]["success_rate"] - 0.05
            for row in results.values()
        ),
        "H4_diversity_count": all(
            row["structural"]["unique"]
            >= 0.80 * row["high_frequency"]["unique"]
            for row in results.values()
        ),
        "H5_novelty": all(
            row["structural"]["novelty"]
            >= 0.80 * row["high_frequency"]["novelty"]
            for row in results.values()
        ),
        "H6_spine_control": (
            abs(
                mean_success["structural_spine"]
                - mean_success["structural"]
            )
            <= 0.10
        ),
        "H7_oracle_ceiling": all(
            row["spine_oracle"]["success_rate"] >= 0.99
            for row in results.values()
        ),
        "H8_reported": True,
    }
    return {
        "experiment": LAYOUT_STRUCTURAL_EXPERIMENT,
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
        },
        "models": {
            "structural": structural_model,
            "structural_spine": control_model,
        },
        "results": results,
        "mean_success": mean_success,
        "gates": gates,
        "positive": all(gates.values()),
        "benchmark": "none; layout-aware structural policy audit",
    }


def write_layout_structural_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "layout_structural_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Layout-aware structural layout policy",
        "",
        f"- train layouts: {report['config']['train_layouts']}",
        f"- samples: {report['config']['samples']}",
        f"- epochs: {report['config']['epochs']}",
        f"- model rows: {report['models']['structural']['rows']}",
        "",
        "| configuration | policy | valid | max success | unique | unique ratio | novelty |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        for policy in (
            "random",
            "high_frequency",
            "structural",
            "structural_spine",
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
    path = out / "layout_structural_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
