from __future__ import annotations

import random

import pytest

from fabline.harness.layout_structural import (
    LAYOUT_STRUCTURAL_EXPERIMENT,
    LayoutStructuralConfig,
    StructuralPolicy,
    _belt_features,
    run_layout_structural,
)
from fabline.tasks.layout_grammar import (
    _base,
    _diamond,
    _replace_belt,
    validate_layout,
)

pytest.importorskip("torch")

def test_belt_features_include_structure() -> None:
    base = _base("ingot")
    plain = _belt_features(base, include_spine=False)
    flagged = _belt_features(base, include_spine=True)
    assert len(plain) == 2
    assert all(len(row) == 8 for row in plain)
    assert all(len(row) == 9 for row in flagged)
    assert all(row[7] == 1.0 for row in flagged)


def test_branch_belts_are_not_spine() -> None:
    once = _replace_belt(_base("ingot"), 0, _diamond(), [0])
    rows = _belt_features(once, include_spine=True)
    assert sum(1 for row in rows if row[7] == 1.0) == 1
    assert sum(1 for row in rows if row[7] == 0.0) == 2


def test_structural_policy_is_valid_and_deterministic() -> None:
    cfg = LayoutStructuralConfig(
        configurations=(("ingot", 14),),
        train_layouts=50,
        samples=5,
        epochs=1,
        hidden=8,
    )
    policy = StructuralPolicy(cfg, include_spine=False)
    info = policy.fit({("ingot", 14): list(range(70_000, 70_050))})
    assert info["rows"] > 0
    first = policy.sample("ingot", 14, random.Random(0))
    second = policy.sample("ingot", 14, random.Random(0))
    assert first.root == second.root
    assert not validate_layout(first)


def test_structural_run_reports_gates() -> None:
    report = run_layout_structural(
        LayoutStructuralConfig(
            configurations=(("ingot", 14),),
            train_layouts=100,
            samples=5,
            epochs=1,
            hidden=8,
        )
    )
    assert report["experiment"] == LAYOUT_STRUCTURAL_EXPERIMENT
    assert report["gates"]["H1_structural_valid"] is True
    assert report["gates"]["H7_oracle_ceiling"] is True
    assert report["gates"]["H8_reported"] is True
    assert report["models"]["structural"]["rows"] > 0
    assert report["mean_success"]["spine_oracle"] == 1.0
