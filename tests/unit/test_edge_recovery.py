from __future__ import annotations

import numpy as np

from fabline.harness.edge_recovery import (
    EDGE_RECOVERY_TASK_ID,
    PAIR_COUNT,
    EdgeRecoveryConfig,
    generate_edge_data,
    run_edge_recovery,
)


def test_edge_data_shapes_and_labels() -> None:
    cfg = EdgeRecoveryConfig(
        train_graphs_per_family=4,
        val_graphs=2,
        test_graphs=3,
        interventions=10,
    )
    data = generate_edge_data(cfg)
    graphs = 4 * len(cfg.train_families) + 2 + 3
    assert data["pair_features"].shape[0] == graphs
    assert data["pair_features"].shape[1] == PAIR_COUNT
    assert data["labels"].shape == (graphs, PAIR_COUNT)
    assert set(data["split"].tolist()) == {"train", "val", "test"}
    assert 0.0 < float(data["labels"].mean()) < 1.0
    assert data["responses"].shape[1] == cfg.interventions


def test_edge_data_replays() -> None:
    cfg = EdgeRecoveryConfig(
        train_graphs_per_family=3,
        val_graphs=2,
        test_graphs=2,
        interventions=10,
    )
    first = generate_edge_data(cfg)
    second = generate_edge_data(cfg)
    for key in first:
        assert np.array_equal(first[key], second[key]), key


def test_edge_recovery_harness_smoke() -> None:
    result = run_edge_recovery(
        EdgeRecoveryConfig(
            train_graphs_per_family=8,
            val_graphs=4,
            test_graphs=8,
            interventions=10,
        )
    )
    assert result["task"] == EDGE_RECOVERY_TASK_ID
    assert result["gates"]["H5_replay"] is True
    assert result["gates"]["H6_frozen_hash"] is True
    assert result["selected"] in {"logistic", "gbdt", "mlp"}
    assert 0.0 <= result["results"][result["selected"]]["test"]["auroc"] <= 1.0
