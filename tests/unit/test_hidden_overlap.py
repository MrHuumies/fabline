from __future__ import annotations

import pytest

from fabline.harness.hidden_overlap import (
    HIDDEN_OVERLAP_TASK_ID,
    HiddenOverlapConfig,
    run_hidden_overlap,
)


def test_hidden_overlap_config_validation() -> None:
    with pytest.raises(ValueError, match="train_families"):
        HiddenOverlapConfig(train_families=())
    with pytest.raises(ValueError, match="intervened"):
        HiddenOverlapConfig(interventions=8)


def test_hidden_overlap_smoke_is_challenge() -> None:
    report = run_hidden_overlap(
        HiddenOverlapConfig(
            train_graphs_per_family=20,
            val_graphs=10,
            test_graphs=20,
        )
    )
    assert report["task"] == HIDDEN_OVERLAP_TASK_ID
    assert report["data"]["graphs"] == 70
    assert report["gates"]["H1_data_valid"] is True
    assert report["gates"]["H6_replay_hash"] is True
    assert report["data"]["overlap_rate"] > 0.0
    assert report["challenge"] is True
    assert report["standard"] is False
