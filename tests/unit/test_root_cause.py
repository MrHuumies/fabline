from __future__ import annotations

import numpy as np

from fabline.harness.root_cause import (
    CANDIDATE_COUNT,
    ROOT_CAUSE_TASK_ID,
    RootCauseConfig,
    generate_root_cause_data,
    run_root_cause,
)


def test_root_cause_data_shapes_and_one_hot() -> None:
    cfg = RootCauseConfig(
        train_episodes_per_family=4,
        val_episodes=2,
        test_episodes=3,
    )
    data = generate_root_cause_data(cfg)
    episodes = 4 * len(cfg.train_families) + 2 + 3
    assert data["candidate_features"].shape[0] == episodes
    assert data["graph_features"].shape[0] == episodes
    assert data["labels"].shape == (episodes, CANDIDATE_COUNT)
    assert np.all(data["labels"].sum(axis=1) == 1.0)
    assert set(data["split"].tolist()) == {"train", "val", "test"}
    assert not set(cfg.train_families) & {cfg.val_family, cfg.test_family}


def test_root_cause_data_replays() -> None:
    cfg = RootCauseConfig(
        train_episodes_per_family=3,
        val_episodes=2,
        test_episodes=2,
    )
    first = generate_root_cause_data(cfg)
    second = generate_root_cause_data(cfg)
    for key in first:
        assert np.array_equal(first[key], second[key]), key


def test_root_cause_harness_smoke() -> None:
    result = run_root_cause(
        RootCauseConfig(
            train_episodes_per_family=8,
            val_episodes=4,
            test_episodes=8,
        )
    )
    assert result["task"] == ROOT_CAUSE_TASK_ID
    assert result["gates"]["H5_replay"] is True
    assert result["gates"]["H6_frozen_hash"] is True
    assert 0.0 <= result["results"]["graph_mlp"]["test"]["top1"] <= 1.0
    assert set(result["selected"]) == {"graph", "flat"}
