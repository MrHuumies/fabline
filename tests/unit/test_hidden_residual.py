from __future__ import annotations

import pytest

from fabline.harness.hidden_overlap import HiddenOverlapConfig
from fabline.harness.hidden_residual import (
    HIDDEN_RESIDUAL_EXPERIMENT,
    HiddenResidualConfig,
    run_hidden_residual,
)


def test_hidden_residual_config_validation() -> None:
    with pytest.raises(ValueError, match="factor k"):
        HiddenResidualConfig(k_min=1)
    with pytest.raises(ValueError, match="factor k"):
        HiddenResidualConfig(k_min=4, k_max=3)


def test_hidden_residual_smoke_is_challenge() -> None:
    report = run_hidden_residual(
        HiddenResidualConfig(
            data=HiddenOverlapConfig(
                train_graphs_per_family=20,
                val_graphs=10,
                test_graphs=20,
            )
        )
    )
    assert report["experiment"] == HIDDEN_RESIDUAL_EXPERIMENT
    assert report["data"]["graphs"] == 70
    assert report["gates"]["H1_data_valid"] is True
    assert report["gates"]["H7_replay_hash"] is True
    assert report["challenge"] is True
    assert report["standard"] is False
    assert report["results"]["nmf"]["oracle_k"]["test"]["edge_f1"] > 0.0
