from __future__ import annotations

import pytest

from fabline.harness.layout_action_neural import (
    LAYOUT_ACTION_NEURAL_EXPERIMENT,
    LayoutActionNeuralConfig,
    run_layout_action_neural,
)

pytest.importorskip("torch")

def test_layout_action_neural_smoke() -> None:
    report = run_layout_action_neural(
        LayoutActionNeuralConfig(
            configurations=(("ingot", 14),),
            train_layouts=20,
            samples=2,
            seed_start=40_000,
            epochs=1,
            hidden=8,
        )
    )
    assert report["experiment"] == LAYOUT_ACTION_NEURAL_EXPERIMENT
    assert report["gates"]["H1_random_valid"] is True
    assert report["gates"]["H2_neural_valid"] is True
    assert report["gates"]["H7_reported"] is True
