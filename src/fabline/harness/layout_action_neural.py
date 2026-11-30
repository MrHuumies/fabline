"""Neural rewrite-action policy for the splitter/merger grammar.

A small MLP predicts the next rewrite kind and belt index from target, budget,
step, belt count, and the previous action. Sampling actions preserves validity
by construction; the audit compares diversity/novelty with random and frequency
policies.
"""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.layout_actions import (
    BiasedActionPolicy,
    FrequencyActionPolicy,
    RandomActionPolicy,
    _metrics,
)
from fabline.tasks.layout_grammar import (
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

LAYOUT_ACTION_NEURAL_EXPERIMENT = "0122"
MAX_INDEX = 32


def _torch() -> Any:
    import torch  # type: ignore[import-not-found,unused-ignore]

    torch.set_num_threads(1)
    torch.manual_seed(0)
    return torch


@dataclass(frozen=True)
class LayoutActionNeuralConfig:
    configurations: tuple[tuple[str, int], ...] = (
        ("ingot", 14),
        ("gear", 16),
    )
    train_layouts: int = 2_000
    samples: int = 200
    seed_start: int = 30_000
    epochs: int = 60
    hidden: int = 64
    batch_size: int = 64
    learning_rate: float = 1e-3


def _features(
    target: str,
    budget: int,
    step: int,
    belts: int,
    previous_kind: int,
    previous_index: int,
) -> list[float]:
    return [
        1.0 if target == "ingot" else 0.0,
        1.0 if target == "gear" else 0.0,
        budget / 32.0,
        step / 20.0,
        belts / 32.0,
        1.0 if previous_kind == 0 else 0.0,
        1.0 if previous_kind == 1 else 0.0,
        previous_index / MAX_INDEX,
    ]


def _collect_actions(
    target: str,
    budget: int,
    seeds: list[int],
) -> tuple[list[list[float]], list[int], list[int]]:
    features: list[list[float]] = []
    kinds: list[int] = []
    indices: list[int] = []
    for seed in seeds:
        _, actions = generate_layout_with_actions(seed, target, budget)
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
    return features, kinds, indices


class NeuralActionPolicy:
    name = "neural_action"

    def __init__(self, cfg: LayoutActionNeuralConfig) -> None:
        torch = _torch()
        self.torch = torch
        self.cfg = cfg
        self.model: Any | None = None

    def fit(
        self,
        train_seeds: dict[tuple[str, int], list[int]],
    ) -> dict[str, Any]:
        torch = self.torch
        from torch import nn

        features: list[list[float]] = []
        kinds: list[int] = []
        indices: list[int] = []
        for (target, budget), seeds in train_seeds.items():
            f, k, i = _collect_actions(target, budget, seeds)
            features.extend(f)
            kinds.extend(k)
            indices.extend(i)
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
        }

    def sample(
        self,
        target: str,
        budget: int,
        rng: random.Random,
    ) -> LayoutSpec:
        torch = self.torch
        if self.model is None:
            raise RuntimeError("neural policy is not fitted")
        current = _base(target)
        previous_kind = -1
        previous_index = 0
        step = 0
        while True:
            count = count_modules(current)
            belts = _belt_count(current)
            kinds_allowed = []
            if count + 3 <= budget:
                kinds_allowed.append(0)
            if count + 1 <= budget:
                kinds_allowed.append(1)
            if not kinds_allowed:
                break
            x = torch.as_tensor(
                [
                    _features(
                        target,
                        budget,
                        step,
                        belts,
                        previous_kind,
                        previous_index,
                    )
                ],
                dtype=torch.float32,
            )
            kind_logits, index_logits = self.model(x)
            kind_probs = torch.softmax(kind_logits[0], dim=-1).detach().numpy()
            allowed_probs = np.asarray(
                [kind_probs[code] for code in kinds_allowed], dtype=np.float64
            )
            allowed_probs /= allowed_probs.sum()
            kind_code = int(
                rng.choices(kinds_allowed, weights=allowed_probs.tolist())[0]
            )
            index_probs = torch.softmax(index_logits[0], dim=-1).detach().numpy()
            valid_indices = np.arange(min(belts, MAX_INDEX))
            weights = index_probs[valid_indices]
            weights /= weights.sum()
            index = int(
                rng.choices(valid_indices.tolist(), weights=weights.tolist())[0]
            )
            replacement = (
                _diamond()
                if kind_code == 0
                else Series((Module(ModuleType.BELT), Module(ModuleType.BELT)))
            )
            current = _replace_belt(current, index, replacement, [0])
            previous_kind = kind_code
            previous_index = index
            step += 1
        return LayoutSpec(target, budget, current)


def run_layout_action_neural(
    cfg: LayoutActionNeuralConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or LayoutActionNeuralConfig()
    train_seeds = {
        (target, budget): [
            cfg.seed_start + offset for offset in range(cfg.train_layouts)
        ]
        for target, budget in cfg.configurations
    }
    neural = NeuralActionPolicy(cfg)
    model = neural.fit(train_seeds)
    results: dict[str, Any] = {}
    for target, budget in cfg.configurations:
        train_signatures = {
            canonical(generate_layout(seed, target, budget).root)
            for seed in train_seeds[(target, budget)]
        }
        seeds = [
            cfg.seed_start + 50_000 + offset for offset in range(cfg.samples)
        ]
        random_policy = RandomActionPolicy(cfg.seed_start + 50_000)
        random_specs = [random_policy.sample(target, budget) for _ in seeds]
        frequency = FrequencyActionPolicy()
        frequency.fit(target, budget, train_seeds[(target, budget)])
        rng = random.Random(cfg.seed_start + 7_919)
        frequency_specs = [frequency.sample(target, budget, rng) for _ in seeds]
        biased_specs = [
            BiasedActionPolicy().sample(target, budget) for _ in seeds
        ]
        neural_rng = random.Random(cfg.seed_start + 9_919)
        neural_specs = [
            neural.sample(target, budget, neural_rng) for _ in seeds
        ]
        results[f"{target}_{budget}"] = {
            "target": target,
            "budget": budget,
            "model": model,
            "random": _metrics(random_specs, train_signatures=train_signatures),
            "frequency": _metrics(
                frequency_specs, train_signatures=train_signatures
            ),
            "neural": _metrics(neural_specs, train_signatures=train_signatures),
            "biased": _metrics(biased_specs, train_signatures=train_signatures),
        }
    gates = {
        "H1_random_valid": all(
            row["random"]["validity_rate"] >= 0.99 for row in results.values()
        ),
        "H2_neural_valid": all(
            row["neural"]["validity_rate"] >= 0.99 for row in results.values()
        ),
        "H3_neural_diversity": all(
            row["neural"]["unique_ratio"]
            >= 0.80 * row["random"]["unique_ratio"]
            for row in results.values()
        ),
        "H4_neural_novelty": all(
            row["neural"]["novelty"]
            >= 0.80 * row["random"]["novelty"]
            for row in results.values()
        ),
        "H5_frequency_match": all(
            row["neural"]["unique_ratio"]
            >= 0.80 * row["frequency"]["unique_ratio"]
            for row in results.values()
        ),
        "H6_biased_collapse": all(
            row["biased"]["unique_ratio"]
            <= 0.25 * row["random"]["unique_ratio"]
            for row in results.values()
        ),
        "H7_reported": True,
    }
    return {
        "experiment": LAYOUT_ACTION_NEURAL_EXPERIMENT,
        "task": "factory.layout.grammar.v1",
        "config": {
            "configurations": [
                {"target": target, "budget": budget}
                for target, budget in cfg.configurations
            ],
            "train_layouts": cfg.train_layouts,
            "samples": cfg.samples,
            "seed_start": cfg.seed_start,
            "epochs": cfg.epochs,
            "hidden": cfg.hidden,
        },
        "results": results,
        "gates": gates,
        "positive": all(gates.values()),
        "benchmark": "none; neural action-policy audit",
    }


def write_layout_action_neural_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "layout_action_neural_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Neural rewrite-action layout policy",
        "",
        f"- train layouts: {report['config']['train_layouts']}",
        f"- samples: {report['config']['samples']}",
        f"- epochs: {report['config']['epochs']}",
        "",
        "| configuration | policy | valid | unique ratio | novelty |",
        "|---|---|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        for policy in ("random", "frequency", "neural", "biased"):
            item = row[policy]
            lines.append(
                f"| {name} | {policy} | {item['validity_rate']:.3f} | "
                f"{item['unique_ratio']:.3f} | {item['novelty']:.3f} |"
            )
    lines.extend(["", "## Gates", "", "| Gate | Result |", "|---|---|"])
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "layout_action_neural_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
