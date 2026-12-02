from __future__ import annotations

import pytest

from fabline.harness.active_scale import ActiveScaleConfig
from fabline.harness.active_scale_voi import (
    ActiveScaleVOIConfig,
    run_active_scale_voi,
)


def test_active_scale_voi_config_validation() -> None:
    with pytest.raises(ValueError, match="states_per_graph"):
        ActiveScaleVOIConfig(states_per_graph=0)
    with pytest.raises(ValueError, match="max_iter"):
        ActiveScaleVOIConfig(max_iter=0)


def test_active_scale_voi_smoke() -> None:
    report = run_active_scale_voi(
        ActiveScaleVOIConfig(
            data=ActiveScaleConfig(
                train_families=(0,),
                train_graphs_per_family=5,
                val_graphs=2,
                test_graphs=2,
                budget=4,
            ),
            states_per_graph=3,
            max_iter=10,
        )
    )
    assert report["task"] == "factory.causal.active-intervention-16.v1"
    assert report["experiment"] == "0147"
    assert report["gates"]["H7_replay_hash"] is True
    assert report["gates"]["H8_cost_reported"] is True
    assert report["voi_model"]["rows"] > 0
    assert "voi" in report["results"]
