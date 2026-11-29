from __future__ import annotations

import numpy as np

from fabline.harness.latent_cluster import (
    LATENT_CLUSTER_TASK_ID,
    LatentClusterConfig,
    generate_latent_cluster_data,
    run_latent_cluster,
)


def test_latent_cluster_data_shapes() -> None:
    cfg = LatentClusterConfig(
        train_graphs_per_family=4,
        val_graphs=2,
        test_graphs=3,
        interventions=10,
    )
    data = generate_latent_cluster_data(cfg)
    graphs = 4 * len(cfg.train_families) + 2 + 3
    assert data["pair_features"].shape[0] == graphs
    assert data["labels"].shape == (graphs, 45)
    assert 0.0 < float(data["labels"].mean()) < 1.0
    assert data["correlation"].shape == (graphs, 45)


def test_latent_cluster_replays() -> None:
    cfg = LatentClusterConfig(
        train_graphs_per_family=3,
        val_graphs=2,
        test_graphs=2,
        interventions=10,
    )
    first = generate_latent_cluster_data(cfg)
    second = generate_latent_cluster_data(cfg)
    for key in ("pair_features", "labels", "split", "family", "correlation"):
        assert np.array_equal(first[key], second[key]), key
    assert first["groups"] == second["groups"]


def test_latent_cluster_harness_smoke() -> None:
    result = run_latent_cluster(
        LatentClusterConfig(
            train_graphs_per_family=8,
            val_graphs=4,
            test_graphs=8,
            interventions=10,
        )
    )
    assert result["task"] == LATENT_CLUSTER_TASK_ID
    assert result["gates"]["H7_replay"] is True
    assert result["gates"]["H8_frozen_hash"] is True
    assert result["selected"] in {
        "combined_logistic",
        "combined_gbdt",
        "combined_mlp",
    }
    assert 0.0 <= result["results"][result["selected"]]["test"]["ari"] <= 1.0
