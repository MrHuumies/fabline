from __future__ import annotations

import random

from fabline.harness.layout_conditional import (
    LAYOUT_CONDITIONAL_EXPERIMENT,
    HighThroughputPolicy,
    LayoutConditionalConfig,
    SpineOraclePolicy,
    _spine_belt_index,
    run_layout_conditional,
)
from fabline.tasks.layout_flow import max_throughput, throughput
from fabline.tasks.layout_grammar import (
    _base,
    _diamond,
    _replace_belt,
    canonical,
    validate_layout,
)


def test_spine_index_skips_branch_belts() -> None:
    base = _base("ingot")
    assert _spine_belt_index(base) == 0
    once = _replace_belt(base, 0, _diamond(), [0])
    # Two branch belts now come first; the next spine belt is index 2.
    assert _spine_belt_index(once) == 2


def test_spine_oracle_reaches_maximum() -> None:
    for target, budget in (("ingot", 14), ("gear", 16)):
        spec = SpineOraclePolicy().sample(target, budget, random.Random(0))
        assert not validate_layout(spec)
        assert throughput(target, spec.root) == max_throughput(target)


def test_high_frequency_policy_is_valid_and_deterministic() -> None:
    first = HighThroughputPolicy()
    second = HighThroughputPolicy()
    seeds = list(range(100))
    first.fit("ingot", 14, seeds)
    second.fit("ingot", 14, seeds)
    first_spec = first.sample("ingot", 14, random.Random(7))
    second_spec = second.sample("ingot", 14, random.Random(7))
    assert canonical(first_spec.root) == canonical(second_spec.root)
    assert not validate_layout(first_spec)


def test_conditional_run_reports_ceiling_and_baseline() -> None:
    report = run_layout_conditional(
        LayoutConditionalConfig(
            configurations=(("ingot", 14),),
            train_layouts=100,
            samples=10,
            seed_start=70_000,
            eval_start=80_000,
        )
    )
    assert report["experiment"] == LAYOUT_CONDITIONAL_EXPERIMENT
    assert report["gates"]["H1_random_not_solved"] is True
    assert report["gates"]["H2_oracle_ceiling"] is True
    assert report["gates"]["H5_validity"] is True
    assert report["gates"]["H6_reported"] is True
    row = report["results"]["ingot_14"]
    assert row["max_throughput"] == max_throughput("ingot")
    assert row["spine_oracle"]["success_rate"] == 1.0
    assert row["high_frequency"]["validity_rate"] == 1.0
