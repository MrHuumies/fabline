"""Functional conditional layout generation.

Target: generate a maximum-throughput layout for a fixed item/budget. The flow
model is a task-layer proxy, not FactoryWorld physics. Policies:

- random grammar: one-sample baseline;
- high frequency: action counts from max-throughput training layouts;
- spine oracle: replace main-line belts with diamonds, a constructive ceiling.

The oracle is a reference, not a learned method. A later neural conditional
policy can be compared against the same ceiling.
"""

from __future__ import annotations

import json
import random
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from fabline.tasks.layout_flow import max_throughput, throughput
from fabline.tasks.layout_grammar import (
    LayoutExpr,
    LayoutSpec,
    Module,
    ModuleType,
    Parallel,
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

LAYOUT_CONDITIONAL_EXPERIMENT = "0123"


@dataclass(frozen=True)
class LayoutConditionalConfig:
    configurations: tuple[tuple[str, int], ...] = (
        ("ingot", 14),
        ("gear", 16),
        ("ingot", 20),
        ("gear", 22),
    )
    train_layouts: int = 2_000
    samples: int = 200
    seed_start: int = 70_000
    eval_start: int = 80_000

    def __post_init__(self) -> None:
        if not self.configurations:
            raise ValueError("configurations must not be empty")
        if self.train_layouts <= 0 or self.samples <= 0:
            raise ValueError("counts must be positive")


def _is_max(target: str, expr: LayoutExpr) -> bool:
    return abs(throughput(target, expr) - max_throughput(target)) <= 1e-9


def _spine_belt_index(expr: LayoutExpr) -> int | None:
    """First belt on the series spine, using the same order as _replace_belt.

    Belts inside a Parallel are branch belts, not spine belts, so they are
    skipped. A diamond's own branches therefore never become oracle targets.
    """
    counter = [0]

    def walk(node: LayoutExpr, on_spine: bool) -> int | None:
        if isinstance(node, Module):
            if node.kind is not ModuleType.BELT:
                return None
            index = counter[0]
            counter[0] += 1
            if on_spine:
                return index
            return None
        if isinstance(node, Parallel):
            for child in node.children:
                walk(child, False)
            return None
        if isinstance(node, Series):
            for child in node.children:
                found = walk(child, on_spine)
                if found is not None:
                    return found
            return None
        return None

    return walk(expr, True)


def _apply(
    current: LayoutExpr,
    kind: str,
    index: int,
) -> LayoutExpr:
    replacement = (
        _diamond()
        if kind == "diamond"
        else Series((Module(ModuleType.BELT), Module(ModuleType.BELT)))
    )
    return _replace_belt(current, index, replacement, [0])


class HighThroughputPolicy:
    name = "high_frequency"

    def __init__(self) -> None:
        self.counts: dict[
            tuple[int, int], dict[tuple[str, int], int]
        ] = defaultdict(lambda: defaultdict(int))
        self.high_examples = 0

    def fit(self, target: str, budget: int, seeds: list[int]) -> None:
        self.counts = defaultdict(lambda: defaultdict(int))
        self.high_examples = 0
        for seed in seeds:
            spec, actions = generate_layout_with_actions(seed, target, budget)
            if not _is_max(target, spec.root):
                continue
            self.high_examples += 1
            for step, (kind, index, belts) in enumerate(actions):
                self.counts[(step, belts)][(kind, index)] += 1

    def sample(
        self,
        target: str,
        budget: int,
        rng: random.Random,
    ) -> LayoutSpec:
        current = _base(target)
        step = 0
        while True:
            count = count_modules(current)
            options: list[str] = []
            if count + 3 <= budget:
                options.append("diamond")
            if count + 1 <= budget:
                options.append("belt")
            belts = _belt_count(current)
            if not options or belts == 0:
                break
            row: dict[tuple[str, int], int] = self.counts.get(
                (step, belts), {}
            )
            candidates = [
                action
                for action in row
                if (action[0] == "diamond" and "diamond" in options)
                or (action[0] == "belt" and "belt" in options)
            ]
            kind: str
            index: int
            if candidates:
                total = sum(row[action] for action in candidates)
                pick = rng.random() * total
                cumulative = 0
                chosen = candidates[-1]
                for action in candidates:
                    cumulative += row[action]
                    if pick <= cumulative:
                        chosen = action
                        break
                kind, index = chosen
            else:
                kind = (
                    "diamond"
                    if "diamond" in options and rng.random() < 0.75
                    else "belt"
                )
                index = rng.randrange(belts)
            index = min(index, belts - 1)
            current = _apply(current, kind, index)
            step += 1
        return LayoutSpec(target, budget, current)


class SpineOraclePolicy:
    name = "spine_oracle"

    def sample(
        self,
        target: str,
        budget: int,
        rng: random.Random,
    ) -> LayoutSpec:
        del rng
        current = _base(target)
        while True:
            count = count_modules(current)
            if count + 3 > budget:
                break
            index = _spine_belt_index(current)
            if index is None:
                break
            current = _apply(current, "diamond", index)
        return LayoutSpec(target, budget, current)


def _metrics(
    specs: list[LayoutSpec],
    *,
    target: str,
    train_signatures: set[str],
) -> dict[str, Any]:
    valid = [spec for spec in specs if not validate_layout(spec)]
    hits = [spec for spec in valid if _is_max(target, spec.root)]
    signatures = {canonical(spec.root) for spec in hits}
    return {
        "samples": len(specs),
        "validity_rate": len(valid) / max(1, len(specs)),
        "success_rate": len(hits) / max(1, len(specs)),
        "unique": len(signatures),
        "unique_ratio": len(signatures) / max(1, len(hits)),
        "novelty": len(signatures - train_signatures) / max(1, len(signatures)),
    }


def run_layout_conditional(
    cfg: LayoutConditionalConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or LayoutConditionalConfig()
    results: dict[str, Any] = {}
    for target, budget in cfg.configurations:
        train_seeds = [
            cfg.seed_start + offset for offset in range(cfg.train_layouts)
        ]
        train_signatures = {
            canonical(generate_layout(seed, target, budget).root)
            for seed in train_seeds
        }
        frequency = HighThroughputPolicy()
        frequency.fit(target, budget, train_seeds)
        rng = random.Random(cfg.eval_start + 7_919)
        frequency_specs = [
            frequency.sample(target, budget, rng) for _ in range(cfg.samples)
        ]
        oracle_specs = [
            SpineOraclePolicy().sample(target, budget, random.Random(0))
            for _ in range(cfg.samples)
        ]
        random_specs = [
            generate_layout(cfg.eval_start + offset, target, budget)
            for offset in range(cfg.samples)
        ]
        results[f"{target}_{budget}"] = {
            "target": target,
            "budget": budget,
            "max_throughput": max_throughput(target),
            "high_examples": frequency.high_examples,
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
            "spine_oracle": _metrics(
                oracle_specs,
                target=target,
                train_signatures=train_signatures,
            ),
        }
    gates = {
        "H1_random_not_solved": all(
            row["random"]["success_rate"] <= 0.50 for row in results.values()
        ),
        "H2_oracle_ceiling": all(
            row["spine_oracle"]["success_rate"] >= 0.99
            for row in results.values()
        ),
        "H3_frequency_gain": all(
            row["high_frequency"]["success_rate"]
            >= row["random"]["success_rate"] + 0.10
            for row in results.values()
        ),
        "H4_frequency_success": all(
            row["high_frequency"]["success_rate"] >= 0.45
            for row in results.values()
        ),
        "H5_validity": all(
            row[name]["validity_rate"] >= 0.99
            for row in results.values()
            for name in ("random", "high_frequency", "spine_oracle")
        ),
        "H6_reported": True,
    }
    return {
        "experiment": LAYOUT_CONDITIONAL_EXPERIMENT,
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
        },
        "results": results,
        "gates": gates,
        "positive": all(gates.values()),
        "benchmark": "none; functional conditional audit",
    }


def write_layout_conditional_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "layout_conditional_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Maximum-throughput conditional layout generation",
        "",
        f"- train layouts: {report['config']['train_layouts']}",
        f"- samples: {report['config']['samples']}",
        "",
        "| configuration | policy | valid | max success | unique ratio | novelty |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        for policy in ("random", "high_frequency", "spine_oracle"):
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
    path = out / "layout_conditional_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
