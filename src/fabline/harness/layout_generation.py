"""Token-level generation audit for the splitter/merger grammar.

The random grammar is a valid ceiling. This audit asks whether an unconstrained
n-gram token model can reproduce valid layouts; if not, a grammar-aware decoder
or graph model is required.
"""

from __future__ import annotations

import json
import random
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from fabline.tasks.layout_grammar import (
    LayoutSpec,
    canonical,
    generate_layout,
    validate_layout,
)
from fabline.tasks.layout_tokens import EOS, parse_tokens, to_tokens

LAYOUT_GENERATION_EXPERIMENT = "0119"


@dataclass(frozen=True)
class LayoutGenerationConfig:
    configurations: tuple[tuple[str, int], ...] = (
        ("ingot", 14),
        ("gear", 16),
    )
    train_layouts: int = 2_000
    samples: int = 200
    seed_start: int = 10_000
    order: int = 3

    def __post_init__(self) -> None:
        if not self.configurations:
            raise ValueError("configurations must not be empty")
        if self.train_layouts <= 0 or self.samples <= 0:
            raise ValueError("layout and sample counts must be positive")
        if self.order < 2:
            raise ValueError("order must be at least 2")


class NgramLayoutModel:
    def __init__(self, order: int) -> None:
        self.order = order
        self.counts: dict[tuple[str, ...], dict[str, int]] = defaultdict(
            lambda: defaultdict(int)
        )

    def fit(self, sequences: list[list[str]]) -> None:
        for sequence in sequences:
            tokens = ["<bos>"] * (self.order - 1) + sequence + [EOS]
            for index in range(self.order - 1, len(tokens)):
                key = tuple(tokens[index - self.order + 1 : index])
                self.counts[key][tokens[index]] += 1

    def sample(
        self,
        rng: random.Random,
        *,
        max_tokens: int = 100,
    ) -> list[str]:
        tokens = ["("]
        history = ["<bos>"] * (self.order - 1) + tokens
        while len(tokens) < max_tokens:
            key = tuple(history[-(self.order - 1) :])
            row = self.counts.get(key)
            if not row:
                break
            total = sum(row.values())
            choice = rng.random() * total
            cumulative = 0
            token = EOS
            for candidate, count in row.items():
                cumulative += count
                if choice <= cumulative:
                    token = candidate
                    break
            if token == EOS:
                break
            tokens.append(token)
            history.append(token)
        return tokens


def _sample_metrics(
    specs: Sequence[LayoutSpec | None],
    *,
    target: str,
    budget: int,
    train_signatures: set[str],
) -> dict[str, Any]:
    parsed = [spec for spec in specs if spec is not None]
    valid = [spec for spec in parsed if not validate_layout(spec)]
    signatures = {canonical(spec.root) for spec in valid}
    novel = signatures - train_signatures
    return {
        "samples": len(specs),
        "parse_rate": len(parsed) / max(1, len(specs)),
        "validity_rate": len(valid) / max(1, len(specs)),
        "target_rate": sum(1 for spec in valid if spec.target == target)
        / max(1, len(specs)),
        "budget_rate": sum(1 for spec in valid if spec.module_count() <= budget)
        / max(1, len(specs)),
        "unique": len(signatures),
        "unique_ratio": len(signatures) / max(1, len(valid)),
        "novelty": len(novel) / max(1, len(signatures)),
    }


def run_layout_generation_audit(
    cfg: LayoutGenerationConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or LayoutGenerationConfig()
    results: dict[str, Any] = {}
    for target, budget in cfg.configurations:
        train_specs = [
            generate_layout(cfg.seed_start + offset, target, budget)
            for offset in range(cfg.train_layouts)
        ]
        train_signatures = {canonical(spec.root) for spec in train_specs}
        sequences = [
            to_tokens(spec.root) + [EOS] for spec in train_specs
        ]
        model = NgramLayoutModel(cfg.order)
        model.fit(sequences)
        rng = random.Random(cfg.seed_start + 7_919)
        sampled: list[LayoutSpec | None] = []
        for _ in range(cfg.samples):
            tokens = model.sample(rng)
            try:
                root = parse_tokens(tokens)
            except (ValueError, IndexError):
                sampled.append(None)
                continue
            sampled.append(LayoutSpec(target, budget, root))
        random_specs = [
            generate_layout(cfg.seed_start + 50_000 + offset, target, budget)
            for offset in range(cfg.samples)
        ]
        results[f"{target}_{budget}"] = {
            "target": target,
            "budget": budget,
            "train_layouts": cfg.train_layouts,
            "order": cfg.order,
            "random_grammar": _sample_metrics(
                random_specs,
                target=target,
                budget=budget,
                train_signatures=train_signatures,
            ),
            "ngram": _sample_metrics(
                sampled,
                target=target,
                budget=budget,
                train_signatures=train_signatures,
            ),
        }
    gates = {
        "H1_random_grammar": all(
            row["random_grammar"]["validity_rate"] >= 0.99
            for row in results.values()
        ),
        "H2_ngram_parse": all(
            row["ngram"]["parse_rate"] >= 0.80 for row in results.values()
        ),
        "H3_ngram_validity": all(
            row["ngram"]["validity_rate"] >= 0.80 for row in results.values()
        ),
        "H4_ngram_diversity": all(
            row["ngram"]["unique_ratio"] >= 0.50
            for row in results.values()
            if row["ngram"]["validity_rate"] > 0
        )
        if all(row["ngram"]["validity_rate"] > 0 for row in results.values())
        else False,
        "H5_novelty": all(
            row["ngram"]["novelty"] >= 0.20 for row in results.values()
        )
        if all(row["ngram"]["validity_rate"] > 0 for row in results.values())
        else False,
        "H6_reported": True,
    }
    return {
        "experiment": LAYOUT_GENERATION_EXPERIMENT,
        "task": "factory.layout.grammar.v1",
        "config": {
            "train_layouts": cfg.train_layouts,
            "samples": cfg.samples,
            "seed_start": cfg.seed_start,
            "order": cfg.order,
            "configurations": [
                {"target": target, "budget": budget}
                for target, budget in cfg.configurations
            ],
        },
        "results": results,
        "gates": gates,
        "positive": all(gates.values()),
        "benchmark": "none; token-generation boundary",
    }


def write_layout_generation_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "layout_generation_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Token-level layout generation audit",
        "",
        f"- order: {report['config']['order']}-gram",
        f"- train layouts: {report['config']['train_layouts']}",
        f"- samples: {report['config']['samples']}",
        "",
        "| configuration | model | parse | valid | unique ratio | novelty |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        for model_name in ("random_grammar", "ngram"):
            model = row[model_name]
            lines.append(
                f"| {name} | {model_name} | {model['parse_rate']:.3f} | "
                f"{model['validity_rate']:.3f} | {model['unique_ratio']:.3f} | "
                f"{model['novelty']:.3f} |"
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
    path = out / "layout_generation_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
