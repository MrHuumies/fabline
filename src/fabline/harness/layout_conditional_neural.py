"""Neural conditional policy for maximum-throughput layouts.

The policy reuses the 0122 action features and sampler, but trains only on
layouts whose flow throughput equals the maximum. It tests whether the
task-distribution action policy transfers to the functional target without
explicit layout-structure features.
"""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.layout_action_neural import (
    MAX_INDEX,
    LayoutActionNeuralConfig,
    NeuralActionPolicy,
    _features,
)
from fabline.harness.layout_conditional import (
    HighThroughputPolicy,
    SpineOraclePolicy,
    _is_max,
    _metrics,
)
from fabline.tasks.layout_grammar import (
    canonical,
    generate_layout,
    generate_layout_with_actions,
)

LAYOUT_CONDITIONAL_NEURAL_EXPERIMENT = "0124"


def _torch() -> Any:
    import torch  # type: ignore[import-not-found,unused-ignore]

    torch.set_num_threads(1)
    torch.manual_seed(0)
    return torch


@dataclass(frozen=True)
class LayoutConditionalNeuralConfig:
    configurations: tuple[tuple[str, int], ...] = (
        ("ingot", 14),
        ("gear", 16),
        ("ingot", 20),
        ("gear", 22),
    )
    train_layouts: int = 2_000
    samples: int = 200
    seed_start: int = 70_000
    eval_start: int = 90_000
    epochs: int = 60
    hidden: int = 64
    batch_size: int = 64
    learning_rate: float = 1e-3

    def __post_init__(self) -> None:
        if not self.configurations:
            raise ValueError("configurations must not be empty")
        if self.train_layouts <= 0 or self.samples <= 0:
            raise ValueError("counts must be positive")


def _collect_high_actions(
    target: str,
    budget: int,
    seeds: list[int],
) -> tuple[list[list[float]], list[int], list[int], int]:
    features: list[list[float]] = []
    kinds: list[int] = []
    indices: list[int] = []
    kept = 0
    for seed in seeds:
        spec, actions = generate_layout_with_actions(seed, target, budget)
        if not _is_max(target, spec.root):
            continue
        kept += 1
        previous_kind = -1
        previous_index = 0
        for step, (kind, index, belts) in enumerate(actions):
            features.append(
                _features(
                    target,
                    budget,
                    step,
                    belts,
                    previous_kind,
                    previous_index,
                )
            )
            kind_code = 0 if kind == "diamond" else 1
            kinds.append(kind_code)
            indices.append(min(index, MAX_INDEX - 1))
            previous_kind = kind_code
            previous_index = index
    return features, kinds, indices, kept


class ConditionalNeuralPolicy(NeuralActionPolicy):
    name = "neural_conditional"

    def __init__(self, cfg: LayoutConditionalNeuralConfig) -> None:
        base = LayoutActionNeuralConfig(
            configurations=cfg.configurations,
            train_layouts=cfg.train_layouts,
            samples=cfg.samples,
            seed_start=cfg.seed_start,
            epochs=cfg.epochs,
            hidden=cfg.hidden,
            batch_size=cfg.batch_size,
            learning_rate=cfg.learning_rate,
        )
        super().__init__(base)

    def fit(self, train_seeds: dict[tuple[str, int], list[int]]) -> dict[str, Any]:
        torch = self.torch
        from torch import nn

        features: list[list[float]] = []
        kinds: list[int] = []
        indices: list[int] = []
        high_layouts: dict[str, int] = {}
        for (target, budget), seeds in train_seeds.items():
            f, k, i, kept = _collect_high_actions(target, budget, seeds)
            features.extend(f)
            kinds.extend(k)
            indices.extend(i)
            high_layouts[f"{target}_{budget}"] = kept
        if not features:
            raise RuntimeError("no maximum-throughput training layouts")
        x = torch.as_tensor(np.asarray(features, dtype=np.float32))
        y_kind = torch.as_tensor(np.asarray(kinds, dtype=np.int64))
        y_index = torch.as_tensor(np.asarray(indices, dtype=np.int64))
        hidden = self.cfg.hidden

        class Net(nn.Module):  # type: ignore[misc,unused-ignore]
            def __init__(self) -> None:
                super().__init__()
                self.body = nn.Sequential(
                    nn.Linear(8, hidden),
                    nn.ReLU(),
                    nn.Linear(hidden, hidden),
                    nn.ReLU(),
                )
                self.kind = nn.Linear(hidden, 2)
                self.index = nn.Linear(hidden, MAX_INDEX)

            def forward(self, value: Any) -> tuple[Any, Any]:
                body = self.body(value)
                return self.kind(body), self.index(body)

        model = Net()
        self.model = model
        optimizer = torch.optim.Adam(model.parameters(), lr=self.cfg.learning_rate)
        order = np.arange(len(features))
        shuffle_rng = np.random.default_rng(0)
        for _ in range(self.cfg.epochs):
            shuffle_rng.shuffle(order)
            for start in range(0, len(order), self.cfg.batch_size):
                batch = order[start : start + self.cfg.batch_size]
                kind_logits, index_logits = model(x[batch])
                loss = torch.nn.functional.cross_entropy(
                    kind_logits, y_kind[batch]
                ) + torch.nn.functional.cross_entropy(
                    index_logits, y_index[batch]
                )
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
        return {
            "rows": len(features),
            "parameters": int(sum(p.numel() for p in model.parameters())),
            "epochs": self.cfg.epochs,
            "high_layouts": high_layouts,
        }


def _mean_success(results: dict[str, Any], policy: str) -> float:
    return float(
        sum(
            float(row[policy]["success_rate"])
            for row in results.values()
        )
        / len(results)
    )


def run_layout_conditional_neural(
    cfg: LayoutConditionalNeuralConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or LayoutConditionalNeuralConfig()
    train_seeds = {
        (target, budget): [
            cfg.seed_start + offset for offset in range(cfg.train_layouts)
        ]
        for target, budget in cfg.configurations
    }
    policy = ConditionalNeuralPolicy(cfg)
    model = policy.fit(train_seeds)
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
        oracle_specs = [
            SpineOraclePolicy().sample(target, budget, random.Random(0))
            for _ in eval_seeds
        ]
        neural_rng = random.Random(cfg.eval_start + 9_919)
        neural_specs = [
            policy.sample(target, budget, neural_rng) for _ in eval_seeds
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
            "neural_conditional": _metrics(
                neural_specs,
                target=target,
                train_signatures=train_signatures,
            ),
            "spine_oracle": _metrics(
                oracle_specs,
                target=target,
                train_signatures=train_signatures,
            ),
        }
    gates = {
        "H1_neural_valid": all(
            row["neural_conditional"]["validity_rate"] >= 0.99
            for row in results.values()
        ),
        "H2_material_success_gain": (
            _mean_success(results, "neural_conditional")
            >= _mean_success(results, "high_frequency") + 0.05
        ),
        "H3_no_material_regression": all(
            row["neural_conditional"]["success_rate"]
            >= row["high_frequency"]["success_rate"] - 0.05
            for row in results.values()
        ),
        "H4_diversity": all(
            row["neural_conditional"]["unique_ratio"]
            >= 0.80 * row["high_frequency"]["unique_ratio"]
            for row in results.values()
        ),
        "H5_novelty": all(
            row["neural_conditional"]["novelty"]
            >= 0.80 * row["high_frequency"]["novelty"]
            for row in results.values()
        ),
        "H6_oracle_ceiling": all(
            row["spine_oracle"]["success_rate"] >= 0.99
            for row in results.values()
        ),
        "H7_reported": True,
    }
    return {
        "experiment": LAYOUT_CONDITIONAL_NEURAL_EXPERIMENT,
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
        "model": model,
        "results": results,
        "mean_success": {
            "random": _mean_success(results, "random"),
            "high_frequency": _mean_success(results, "high_frequency"),
            "neural_conditional": _mean_success(
                results, "neural_conditional"
            ),
            "spine_oracle": _mean_success(results, "spine_oracle"),
        },
        "gates": gates,
        "positive": all(gates.values()),
        "benchmark": "none; neural conditional policy audit",
    }


def write_layout_conditional_neural_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "layout_conditional_neural_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Neural conditional layout policy",
        "",
        f"- train layouts: {report['config']['train_layouts']}",
        f"- samples: {report['config']['samples']}",
        f"- epochs: {report['config']['epochs']}",
        f"- model rows: {report['model']['rows']}",
        "",
        "| configuration | policy | valid | max success | unique ratio | novelty |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        for policy in (
            "random",
            "high_frequency",
            "neural_conditional",
            "spine_oracle",
        ):
            item = row[policy]
            lines.append(
                f"| {name} | {policy} | {item['validity_rate']:.3f} | "
                f"{item['success_rate']:.3f} | {item['unique_ratio']:.3f} | "
                f"{item['novelty']:.3f} |"
            )
    lines.extend(["", "## Gates", "", "| Gate | Result |", "|---|---|"])
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "layout_conditional_neural_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
