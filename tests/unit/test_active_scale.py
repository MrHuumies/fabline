from __future__ import annotations

import pytest

from fabline.harness.active_scale import (
    ActiveScaleConfig,
    run_active_scale,
)


def test_active_scale_config_validation() -> None:
    with pytest.raises(ValueError, match="train_families"):
        ActiveScaleConfig(train_families=())
    with pytest.raises(ValueError, match="budget"):
        ActiveScaleConfig(budget=16)
    with pytest.raises(ValueError, match="validation and test"):
        ActiveScaleConfig(val_family=3, test_family=3)


def test_active_scale_smoke() -> None:
    report = run_active_scale(
        ActiveScaleConfig(
            train_families=(0,),
            train_graphs_per_family=5,
            val_graphs=2,
            test_graphs=2,
            budget=4,
        )
    )
    assert report["task"] == "factory.causal.active-intervention-16.v1"
    assert report["experiment"] == "0146"
    assert report["gates"]["H6_replay"] is True
    assert report["gates"]["H7_frozen_hash"] is True
    assert report["gates"]["H8_cost_reported"] is True
    assert "random" in report["results"]
    assert "oracle_degree" in report["results"]
