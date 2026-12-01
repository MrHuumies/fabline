from __future__ import annotations

import pytest

from fabline.harness.hidden_graph import (
    HIDDEN_GRAPH_TASK_ID,
    HiddenGraphConfig,
    run_hidden_graph,
)


def test_hidden_graph_config_validation() -> None:
    with pytest.raises(ValueError, match="train_families"):
        HiddenGraphConfig(train_families=())
    with pytest.raises(ValueError, match="intervened"):
        HiddenGraphConfig(interventions=8)


def test_hidden_graph_smoke_is_challenge() -> None:
    report = run_hidden_graph(
        HiddenGraphConfig(
            train_graphs_per_family=20,
            val_graphs=10,
            test_graphs=20,
        )
    )
    assert report["task"] == HIDDEN_GRAPH_TASK_ID
    assert report["data"]["graphs"] == 70
    assert report["gates"]["H1_data_valid"] is True
    assert report["gates"]["H6_replay_hash"] is True
    assert report["challenge"] is True
    assert report["standard"] is False
    assert report["oracle"]["test_skeleton_f1"] >= report["factor"]["test"]["skeleton_f1"]
