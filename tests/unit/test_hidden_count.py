from __future__ import annotations

import pytest

from fabline.harness.hidden_count import (
    HIDDEN_COUNT_EXPERIMENT,
    HiddenCountConfig,
    run_hidden_count,
)
from fabline.harness.hidden_node import HiddenNodeConfig


def test_hidden_count_config_validation() -> None:
    with pytest.raises(ValueError, match="spectral k"):
        HiddenCountConfig(k_min=1)
    with pytest.raises(ValueError, match="spectral k"):
        HiddenCountConfig(k_min=4, k_max=3)


def test_hidden_count_smoke() -> None:
    report = run_hidden_count(
        HiddenCountConfig(
            data=HiddenNodeConfig(
                train_graphs_per_family=20,
                val_graphs=10,
                test_graphs=20,
            )
        )
    )
    assert report["experiment"] == HIDDEN_COUNT_EXPERIMENT
    assert report["selected"] in (
        "combined_logistic",
        "combined_gbdt",
        "combined_mlp",
    )
    assert report["gates"]["H9_replay_hash"] is True
    hybrid = report["results"][report["selected"]]["hybrid_test"]
    assert hybrid["count_accuracy"] > 0.0
    assert hybrid["ari"] > 0.0
