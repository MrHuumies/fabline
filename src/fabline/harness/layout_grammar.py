"""Audit the splitter/merger layout grammar.

This checks content richness, validity, split/merge coverage, budget respect,
and determinism. It does not train a generative model or freeze a benchmark.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from fabline.tasks.layout_grammar import (
    TASK_ID,
    canonical,
    generate_layout,
    module_counts,
    validate_layout,
)

LAYOUT_GRAMMAR_EXPERIMENT = "0118"


@dataclass(frozen=True)
class LayoutGrammarAuditConfig:
    configurations: tuple[tuple[str, int], ...] = (
        ("ingot", 14),
        ("gear", 16),
        ("ingot", 20),
        ("gear", 22),
    )
    seeds_per_configuration: int = 2_000
    seed_start: int = 0

    def __post_init__(self) -> None:
        if not self.configurations:
            raise ValueError("configurations must not be empty")
        if self.seeds_per_configuration <= 0:
            raise ValueError("seeds must be positive")
        for target, budget in self.configurations:
            if target not in ("ingot", "gear"):
                raise ValueError(f"unknown target {target!r}")
            if budget <= 0:
                raise ValueError("budget must be positive")


def run_layout_grammar_audit(
    cfg: LayoutGrammarAuditConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or LayoutGrammarAuditConfig()
    rows: dict[str, Any] = {}
    for target, budget in cfg.configurations:
        signatures: set[str] = set()
        invalid = 0
        with_split = 0
        total_split = 0
        total_merge = 0
        module_total = 0
        max_modules = 0
        deterministic = True
        for offset in range(cfg.seeds_per_configuration):
            seed = cfg.seed_start + offset
            spec = generate_layout(seed, target, budget)
            errors = validate_layout(spec)
            invalid += 1 if errors else 0
            signature = canonical(spec.root)
            signatures.add(signature)
            counts = module_counts(spec)
            total_split += counts["splitter"]
            total_merge += counts["merger"]
            with_split += 1 if counts["splitter"] > 0 else 0
            module_total += spec.module_count()
            max_modules = max(max_modules, spec.module_count())
            if canonical(generate_layout(seed, target, budget).root) != signature:
                deterministic = False
        rows[f"{target}_{budget}"] = {
            "target": target,
            "budget": budget,
            "generated": cfg.seeds_per_configuration,
            "unique": len(signatures),
            "unique_ratio": len(signatures) / cfg.seeds_per_configuration,
            "invalid": invalid,
            "split_coverage": with_split / cfg.seeds_per_configuration,
            "mean_splitters": total_split / cfg.seeds_per_configuration,
            "mean_mergers": total_merge / cfg.seeds_per_configuration,
            "mean_modules": module_total / cfg.seeds_per_configuration,
            "max_modules": max_modules,
            "deterministic": deterministic,
        }
    gates = {
        "H1_grammar_richness": all(
            row["unique"] >= 100 for row in rows.values()
        ),
        "H2_validity": all(row["invalid"] == 0 for row in rows.values()),
        "H3_split_coverage": all(
            row["split_coverage"] >= 0.50 for row in rows.values()
        ),
        "H4_budget_respect": all(
            row["max_modules"] <= row["budget"] for row in rows.values()
        ),
        "H5_determinism": all(
            row["deterministic"] for row in rows.values()
        ),
        "H6_reported": True,
    }
    return {
        "experiment": LAYOUT_GRAMMAR_EXPERIMENT,
        "task": TASK_ID,
        "config": {
            "seeds_per_configuration": cfg.seeds_per_configuration,
            "seed_start": cfg.seed_start,
            "configurations": [
                {"target": target, "budget": budget}
                for target, budget in cfg.configurations
            ],
        },
        "results": rows,
        "gates": gates,
        "positive": all(gates.values()),
        "benchmark": "none; grammar feasibility only",
    }


def write_layout_grammar_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "layout_grammar_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Splitter/merger layout grammar audit",
        "",
        f"- task: `{report['task']}`",
        f"- seeds per configuration: {report['config']['seeds_per_configuration']}",
        "",
        "| configuration | unique | ratio | invalid | split coverage | mean modules |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['unique']} | {row['unique_ratio']:.3f} | "
            f"{row['invalid']} | {row['split_coverage']:.3f} | "
            f"{row['mean_modules']:.1f} |"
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
    path = out / "layout_grammar_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
