from __future__ import annotations

import pytest

from fabline.harness.hidden_factor import (
    HIDDEN_FACTOR_EXPERIMENT,
    HiddenFactorConfig,
    run_hidden_factor,
)
from fabline.harness.hidden_overlap import HiddenOverlapConfig


def test_hidden_factor_config_validation() -> None:
    with pytest.raises(ValueError, match="factor k"):
        HiddenFactorConfig(k_min=1)
    with pytest.raises(ValueError, match="factor k"):
        HiddenFactorConfig(k_min=4, k_max=3)


def test_hidden_factor_smoke_is_challenge() -> None:
    report = run_hidden_factor(
        HiddenFactorConfig(
            data=HiddenOverlapConfig(
                train_graphs_per_family=20,
                val_graphs=10,
                test_graphs=20,
            )
        )
    )
    assert report["experiment"] == HIDDEN_FACTOR_EXPERIMENT
    assert report["data"]["graphs"] == 70
    assert report["gates"]["H1_data_valid"] is True
    assert report["gates"]["H6_replay_hash"] is True
    assert report["challenge"] is True
    assert report["standard"] is False
    assert report["clique"]["edge_f1"] > report["results"]["pca"]["oracle_k"]["test"]["edge_f1"]
