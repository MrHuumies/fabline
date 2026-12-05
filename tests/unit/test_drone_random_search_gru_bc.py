from __future__ import annotations

import pytest

pytest.importorskip("torch")

from fabline.harness.drone_random_search import DroneRandomSearchConfig
from fabline.harness.drone_random_search_gru_bc import (
    DroneRandomSearchGRUConfig,
    run_drone_random_search_gru_bc,
)


def test_drone_random_search_gru_config_validation() -> None:
    with pytest.raises(ValueError, match="window"):
        DroneRandomSearchGRUConfig(window=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneRandomSearchGRUConfig(train_episodes=0)
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneRandomSearchGRUConfig(eval_seeds=())


def test_drone_random_search_gru_smoke() -> None:
    report = run_drone_random_search_gru_bc(
        DroneRandomSearchGRUConfig(
            train_episodes=1,
            train_seed_start=31_000,
            dagger_rounds=1,
            dagger_episodes=1,
            window=4,
            hidden=8,
            epochs=1,
            batch_size=8,
            eval_seeds=(110150,),
        ),
        DroneRandomSearchConfig(seeds=(110150,), max_steps=300),
    )
    assert report["task"] == "world.drone.random-search.v1"
    assert report["experiment"] == "0176"
    assert report["gates"]["H5_replay_hash"] is True
    assert report["gates"]["H6_cost"] is True
    assert report["rows"]["dagger"] > 0
