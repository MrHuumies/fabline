from __future__ import annotations

import numpy as np

from fabline.harness.latent_confounder import (
    LATENT_CONFOUNDER_TASK_ID,
    LatentConfounderConfig,
    generate_latent_data,
    run_latent_confounder,
)


def test_latent_data_shapes_and_confounders() -> None:
    cfg = LatentConfounderConfig(
        train_graphs_per_family=4,
        val_graphs=2,
        test_graphs=3,
        interventions=10,
        confounders=1,
        children_per_confounder=2,
    )
    data = generate_latent_data(cfg)
    graphs = 4 * len(cfg.train_families) + 2 + 3
    assert data["pair_features"].shape[0] == graphs
    assert data["pair_features"].shape[1] == 45
    assert data["confounded"].shape == (graphs, 45)
    assert data["confounded"].any()
    assert set(data["split"].tolist()) == {"train", "val", "test"}


def test_latent_data_replays() -> None:
    cfg = LatentConfounderConfig(
        train_graphs_per_family=3,
        val_graphs=2,
        test_graphs=2,
        interventions=10,
        confounders=1,
        children_per_confounder=2,
    )
    first = generate_latent_data(cfg)
    second = generate_latent_data(cfg)
    for key in first:
        assert np.array_equal(first[key], second[key]), key


def test_latent_harness_smoke() -> None:
    result = run_latent_confounder(
        LatentConfounderConfig(
            train_graphs_per_family=8,
            val_graphs=4,
            test_graphs=8,
            interventions=10,
            confounders=1,
            children_per_confounder=2,
        )
    )
    assert result["task"] == LATENT_CONFOUNDER_TASK_ID
    assert result["gates"]["H5_replay"] is True
    assert result["gates"]["H6_frozen_hash"] is True
    assert result["selected"] in {"logistic", "gbdt", "mlp"}
    assert np.isfinite(result["data"]["confounder_signal"])
