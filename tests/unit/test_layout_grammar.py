from __future__ import annotations

from fabline.harness.layout_grammar import (
    LayoutGrammarAuditConfig,
    run_layout_grammar_audit,
)
from fabline.tasks.layout_grammar import (
    TASK_ID,
    canonical,
    generate_layout,
    module_counts,
    validate_layout,
)


def test_layout_grammar_generates_valid_layouts() -> None:
    for target, budget in (("ingot", 14), ("gear", 16), ("ingot", 20)):
        for seed in range(10):
            spec = generate_layout(seed, target, budget)
            assert validate_layout(spec) == []
            assert spec.target == target
            assert spec.module_count() <= budget
            counts = module_counts(spec)
            assert counts["splitter"] == counts["merger"]
            assert counts["splitter"] >= 1


def test_layout_grammar_is_deterministic_and_canonical() -> None:
    first = generate_layout(7, "gear", 16)
    second = generate_layout(7, "gear", 16)
    assert canonical(first.root) == canonical(second.root)
    assert first == second


def test_layout_grammar_audit_smoke() -> None:
    report = run_layout_grammar_audit(
        LayoutGrammarAuditConfig(
            configurations=(("ingot", 14),),
            seeds_per_configuration=20,
        )
    )
    assert report["task"] == TASK_ID
    assert report["results"]["ingot_14"]["invalid"] == 0
    assert report["gates"]["H2_validity"] is True
    assert report["gates"]["H3_split_coverage"] is True
    assert report["gates"]["H5_determinism"] is True
