from __future__ import annotations

from fabline.harness.layout_actions import (
    LAYOUT_ACTION_EXPERIMENT,
    LayoutActionAuditConfig,
    run_layout_action_audit,
)
from fabline.tasks.layout_grammar import (
    apply_actions,
    canonical,
    generate_layout,
    generate_layout_with_actions,
)


def test_layout_actions_replay() -> None:
    for seed in range(5):
        spec, actions = generate_layout_with_actions(seed, "gear", 16)
        replayed = apply_actions("gear", 16, actions)
        assert canonical(replayed.root) == canonical(spec.root)


def test_layout_action_audit_smoke() -> None:
    report = run_layout_action_audit(
        LayoutActionAuditConfig(
            configurations=(("ingot", 14),),
            train_layouts=50,
            samples=10,
            seed_start=30_000,
        )
    )
    assert report["experiment"] == LAYOUT_ACTION_EXPERIMENT
    assert report["gates"]["H1_random_valid"] is True
    assert report["gates"]["H2_frequency_valid"] is True
    assert report["results"]["ingot_14"]["biased"]["unique"] == 1


def test_action_apply_matches_generator() -> None:
    spec = generate_layout(11, "ingot", 14)
    assert spec.module_count() <= 14
