"""Grammar-aware rewrite-action policies for layout generation.

Validity is guaranteed by construction: every policy selects rewrite actions,
then `apply_actions` builds the layout. The audit compares a learned frequency
policy with the random grammar and a biased collapse control.
"""

from __future__ import annotations

import json
import random
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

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
    validate_layout,
)

LAYOUT_ACTION_EXPERIMENT = "0120"


@dataclass(frozen=True)
class LayoutActionAuditConfig:
    configurations: tuple[tuple[str, int], ...] = (
        ("ingot", 14),
        ("gear", 16),
    )
    train_layouts: int = 2_000
    samples: int = 200
    seed_start: int = 10_000

    def __post_init__(self) -> None:
        if not self.configurations:
            raise ValueError("configurations must not be empty")
        if self.train_layouts <= 0 or self.samples <= 0:
            raise ValueError("counts must be positive")


class RandomActionPolicy:
    name = "random_action"

    def __init__(self, seed: int) -> None:
        self.seed = seed
        self.calls = 0

    def sample(self, target: str, budget: int) -> LayoutSpec:
        spec = generate_layout(self.seed + self.calls, target, budget)
        self.calls += 1
        return spec


class BiasedActionPolicy:
    name = "biased_action"

    def sample(self, target: str, budget: int) -> LayoutSpec:
        current = _base(target)
        while True:
            count = count_modules(current)
            if count + 3 <= budget:
                kind = "diamond"
            elif count + 1 <= budget:
                kind = "belt"
            else:
                break
            replacement = (
                _diamond()
                if kind == "diamond"
                else Series((Module(ModuleType.BELT), Module(ModuleType.BELT)))
            )
            current = _replace_belt(current, 0, replacement, [0])
        return LayoutSpec(target, budget, current)


class FrequencyActionPolicy:
    name = "frequency_action"

    def __init__(self) -> None:
        self.counts: dict[
            tuple[int, int], dict[tuple[str, int], int]
        ] = defaultdict(lambda: defaultdict(int))

    def fit(self, target: str, budget: int, seeds: list[int]) -> None:
        for seed in seeds:
            _, actions = generate_layout_with_actions(seed, target, budget)
            for step, (kind, index, belts) in enumerate(actions):
                self.counts[(step, belts)][(kind, index)] += 1

    def sample(
        self,
        target: str,
        budget: int,
        rng: random.Random,
    ) -> LayoutSpec:
        actions: list[tuple[str, int, int]] = []
        # Replay using current belt counts from a fresh base.
        current = _base(target)
        step = 0
        while True:
            count = count_modules(current)
            options: list[str] = []
            if count + 3 <= budget:
                options.append("diamond")
            if count + 1 <= budget:
                options.append("belt")
            if not options:
                break
            belts = _belt_count(current)
            row = self.counts.get((step, belts))
            if row:
                candidates = [
                    action
                    for action, weight in row.items()
                    if (action[0] == "diamond" and "diamond" in options)
                    or (action[0] == "belt" and "belt" in options)
                ]
                weights = [row[action] for action in candidates]
                total = sum(weights)
                peel = rng.random() * total
                cumulative = 0
                chosen = candidates[-1]
                for action, weight in zip(candidates, weights, strict=False):
                    cumulative += weight
                    if peel <= cumulative:
                        chosen = action
                        break
                kind, index = chosen
            else:
                kind = (
                    "diamond"
                    if "diamond" in options and rng.random() < 0.75
                    else "belt"
                )
                index = rng.randrange(max(1, belts))
            index = min(index, belts - 1)
            actions.append((kind, index, belts))
            from fabline.tasks.layout_grammar import (
                Module,
                ModuleType,
                Series,
                _diamond,
                _replace_belt,
            )

            replacement = (
                _diamond()
                if kind == "diamond"
                else Series((Module(ModuleType.BELT), Module(ModuleType.BELT)))
            )
            current = _replace_belt(current, index, replacement, [0])
            step += 1
        return LayoutSpec(target, budget, current)


def _metrics(
    specs: list[LayoutSpec],
    *,
    train_signatures: set[str],
) -> dict[str, Any]:
    valid = [spec for spec in specs if not validate_layout(spec)]
    signatures = {canonical(spec.root) for spec in valid}
    novel = signatures - train_signatures
    return {
        "samples": len(specs),
        "validity_rate": len(valid) / max(1, len(specs)),
        "unique": len(signatures),
        "unique_ratio": len(signatures) / max(1, len(valid)),
        "novelty": len(novel) / max(1, len(signatures)),
    }


def run_layout_action_audit(
    cfg: LayoutActionAuditConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or LayoutActionAuditConfig()
    results: dict[str, Any] = {}
    for target, budget in cfg.configurations:
        train_seeds = [
            cfg.seed_start + offset for offset in range(cfg.train_layouts)
        ]
        train_signatures = {
            canonical(generate_layout(seed, target, budget).root)
            for seed in train_seeds
        }
        frequency = FrequencyActionPolicy()
        frequency.fit(target, budget, train_seeds)
        rng = random.Random(cfg.seed_start + 7_919)
        random_policy = RandomActionPolicy(cfg.seed_start + 50_000)
        random_specs = [
            random_policy.sample(target, budget)
            for _ in range(cfg.samples)
        ]
        frequency_specs = [
            frequency.sample(target, budget, rng)
            for _ in range(cfg.samples)
        ]
        biased_specs = [
            BiasedActionPolicy().sample(target, budget)
            for _ in range(cfg.samples)
        ]
        results[f"{target}_{budget}"] = {
            "target": target,
            "budget": budget,
            "random": _metrics(random_specs, train_signatures=train_signatures),
            "frequency": _metrics(
                frequency_specs, train_signatures=train_signatures
            ),
            "biased": _metrics(biased_specs, train_signatures=train_signatures),
        }
    gates = {
        "H1_random_valid": all(
            row["random"]["validity_rate"] >= 0.99 for row in results.values()
        ),
        "H2_frequency_valid": all(
            row["frequency"]["validity_rate"] >= 0.99
            for row in results.values()
        ),
        "H3_frequency_diversity": all(
            row["frequency"]["unique_ratio"]
            >= 0.80 * row["random"]["unique_ratio"]
            for row in results.values()
        ),
        "H4_frequency_novelty": all(
            row["frequency"]["novelty"]
            >= 0.80 * row["random"]["novelty"]
            for row in results.values()
        ),
        "H5_biased_collapse": all(
            row["biased"]["unique_ratio"]
            <= 0.25 * row["random"]["unique_ratio"]
            for row in results.values()
        ),
        "H6_reported": True,
    }
    return {
        "experiment": LAYOUT_ACTION_EXPERIMENT,
        "task": "factory.layout.grammar.v1",
        "config": {
            "train_layouts": cfg.train_layouts,
            "samples": cfg.samples,
            "seed_start": cfg.seed_start,
            "configurations": [
                {"target": target, "budget": budget}
                for target, budget in cfg.configurations
            ],
        },
        "results": results,
        "gates": gates,
        "positive": all(gates.values()),
        "benchmark": "none; grammar-aware action audit",
    }


def write_layout_action_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "layout_action_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Grammar-aware layout action audit",
        "",
        f"- train layouts: {report['config']['train_layouts']}",
        f"- samples: {report['config']['samples']}",
        "",
        "| configuration | policy | valid | unique ratio | novelty |",
        "|---|---|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        for policy in ("random", "frequency", "biased"):
            item = row[policy]
            lines.append(
                f"| {name} | {policy} | {item['validity_rate']:.3f} | "
                f"{item['unique_ratio']:.3f} | {item['novelty']:.3f} |"
            )
    lines.extend(
        [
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
    path = out / "layout_action_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
