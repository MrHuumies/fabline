from __future__ import annotations

import random

import pytest

from fabline.harness.layout_conditional_neural import (
    LAYOUT_CONDITIONAL_NEURAL_EXPERIMENT,
    ConditionalNeuralPolicy,
    LayoutConditionalNeuralConfig,
    run_layout_conditional_neural,
)
from fabline.tasks.layout_grammar import validate_layout

pytest.importorskip("torch")

def test_conditional_neural_policy_smoke() -> None:
    cfg = LayoutConditionalNeuralConfig(
        configurations=(("ingot", 14),),
        train_layouts=50,
        samples=5,
        epochs=2,
        hidden=8,
    )
    policy = ConditionalNeuralPolicy(cfg)
    info = policy.fit({("ingot", 14): list(range(70_000, 70_050))})
    assert info["rows"] > 0
    assert info["high_layouts"]["ingot_14"] > 0
    spec = policy.sample("ingot", 14, random.Random(0))
    assert not validate_layout(spec)


def test_conditional_neural_run_reports_gates() -> None:
    report = run_layout_conditional_neural(
        LayoutConditionalNeuralConfig(
            configurations=(("ingot", 14),),
            train_layouts=100,
            samples=5,
            epochs=1,
            hidden=8,
        )
    )
    assert report["experiment"] == LAYOUT_CONDITIONAL_NEURAL_EXPERIMENT
    assert report["gates"]["H1_neural_valid"] is True
    assert report["gates"]["H6_oracle_ceiling"] is True
    assert report["gates"]["H7_reported"] is True
    assert report["model"]["rows"] > 0
    assert report["mean_success"]["spine_oracle"] == 1.0
