from __future__ import annotations

import numpy as np

from fabline.harness.latent_edge import (
    LATENT_EDGE_TASK_ID,
    LatentEdgeConfig,
    generate_latent_edge_data,
    run_latent_edge,
)


def test_latent_edge_data_shapes() -> None:
    cfg = LatentEdgeConfig(
        train_graphs_per_family=4,
        val_graphs=2,
        test_graphs=3,
        interventions=10,
        confounders=1,
        children_per_confounder=2,
    )
    data = generate_latent_edge_data(cfg)
    graphs = 4 * len(cfg.train_families) + 2 + 3
    assert data["pair_features"].shape[0] == graphs
    assert data["latent_labels"].shape == (graphs, 45)
    assert 0.0 < float(data["latent_labels"].mean()) < 1.0
    assert data["correlation"].shape == (graphs, 45)


def test_latent_edge_replays() -> None:
    cfg = LatentEdgeConfig(
        train_graphs_per_family=3,
        val_graphs=2,
        test_graphs=2,
        interventions=10,
        confounders=1,
        children_per_confounder=2,
    )
    first = generate_latent_edge_data(cfg)
    second = generate_latent_edge_data(cfg)
    for key in first:
        assert np.array_equal(first[key], second[key]), key


def test_latent_edge_harness_smoke() -> None:
    result = run_latent_edge(
        LatentEdgeConfig(
            train_graphs_per_family=8,
            val_graphs=4,
            test_graphs=8,
            interventions=10,
            confounders=1,
            children_per_confounder=2,
        )
    )
    assert result["task"] == LATENT_EDGE_TASK_ID
    assert result["gates"]["H6_replay"] is True
    assert result["gates"]["H7_frozen_hash"] is True
    assert result["selected"] in {
        "combined_logistic",
        "combined_gbdt",
        "combined_mlp",
    }
    assert 0.0 <= result["results"][result["selected"]]["test"]["auroc"] <= 1.0
