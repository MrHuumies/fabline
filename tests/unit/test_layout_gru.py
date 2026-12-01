from __future__ import annotations

import pytest

from fabline.harness.layout_gru import (
    LAYOUT_GRU_EXPERIMENT,
    LayoutGRUConfig,
    run_layout_gru,
)

pytest.importorskip("torch")

def test_layout_gru_smoke() -> None:
    report = run_layout_gru(
        LayoutGRUConfig(
            configurations=(("ingot", 14),),
            train_layouts=10,
            samples=2,
            seed_start=30_000,
            epochs=1,
            hidden=8,
            embedding=8,
            max_tokens=30,
        )
    )
    assert report["experiment"] == LAYOUT_GRU_EXPERIMENT
    assert report["gates"]["H1_random_valid"] is True
    assert report["gates"]["H7_reported"] is True
    assert report["results"]["ingot_14"]["random"]["validity_rate"] == 1.0
