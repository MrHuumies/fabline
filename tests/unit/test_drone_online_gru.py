from __future__ import annotations

import pytest

pytest.importorskip("torch")

from fabline.harness.drone_online_gru import (
    DroneOnlineGRUConfig,
    run_drone_online_gru,
)
from fabline.harness.drone_random_search import DroneRandomSearchConfig


def test_drone_online_gru_config_validation() -> None:
    with pytest.raises(ValueError, match="episode budgets"):
        DroneOnlineGRUConfig(train_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneOnlineGRUConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneOnlineGRUConfig(eval_seeds=())


def test_drone_online_gru_smoke() -> None:
    report = run_drone_online_gru(
        DroneOnlineGRUConfig(
            train_episodes=1,
            train_seed_start=31_000,
            dagger_rounds=1,
            dagger_episodes=1,
            hidden=8,
            epochs=1,
            batch_size=1,
            eval_seeds=(110150,),
        ),
        DroneRandomSearchConfig(seeds=(110150,), max_steps=300),
    )
    assert report["task"] == "world.drone.random-search.v1"
    assert report["experiment"] == "0180"
    assert report["gates"]["H5_replay_hash"] is True
    assert report["gates"]["H6_cost"] is True
    assert report["rows"]["dagger"] > 0
