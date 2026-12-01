from __future__ import annotations

import pytest

from fabline.harness.hidden_node import (
    HIDDEN_NODE_TASK_ID,
    HiddenNodeConfig,
    run_hidden_node,
)


def test_hidden_node_config_validation() -> None:
    with pytest.raises(ValueError, match="train_families"):
        HiddenNodeConfig(train_families=())
    with pytest.raises(ValueError, match="intervened"):
        HiddenNodeConfig(interventions=8)


def test_hidden_node_smoke_is_challenge() -> None:
    report = run_hidden_node(
        HiddenNodeConfig(
            train_graphs_per_family=20,
            val_graphs=10,
            test_graphs=20,
        )
    )
    assert report["task"] == HIDDEN_NODE_TASK_ID
    assert report["data"]["graphs"] == 70
    assert report["gates"]["H1_task_validity"] is True
    assert report["gates"]["H8_replay"] is True
    assert report["gates"]["H9_frozen_hash"] is True
    assert report["challenge"] is True
    assert report["standard"] is False
    assert report["results"][report["selected"]]["test"]["ari"] > 0.50
