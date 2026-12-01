from __future__ import annotations

import pytest

from fabline.harness.active_intervention import ActiveInterventionConfig
from fabline.harness.active_learned import (
    ActiveLearnedConfig,
    run_active_learned,
)


def test_active_learned_config_validation() -> None:
    with pytest.raises(ValueError, match="source_sets"):
        ActiveLearnedConfig(source_sets=0)
    with pytest.raises(ValueError, match="max_iter"):
        ActiveLearnedConfig(max_iter=0)


def test_active_learned_smoke() -> None:
    report = run_active_learned(
        ActiveLearnedConfig(
            data=ActiveInterventionConfig(
                train_families=(0,),
                val_family=2,
                test_family=3,
                train_graphs_per_family=5,
                val_graphs=2,
                test_graphs=2,
                budget=4,
            ),
            source_sets=3,
            max_iter=10,
        )
    )
    assert report["task"] == "factory.causal.active-intervention.v1"
    assert report["experiment"] == "0144"
    assert report["gates"]["H7_replay_hash"] is True
    assert report["gates"]["H8_cost_reported"] is True
    assert report["node_model"]["rows"] > 0
    assert "learned" in report["results"]
