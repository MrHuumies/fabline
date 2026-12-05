from __future__ import annotations

import pytest

pytest.importorskip("torch")

from fabline.harness.drone_wind_search import (
    DroneWindSearchConfig,
    run_drone_wind_search,
)


def test_drone_wind_search_config_validation() -> None:
    with pytest.raises(ValueError, match="episode budgets"):
        DroneWindSearchConfig(train_episodes=0)
    with pytest.raises(ValueError, match="wind"):
        DroneWindSearchConfig(wind=(float("nan"), 0.0))
    with pytest.raises(ValueError, match="seeds"):
        DroneWindSearchConfig(seeds=())


def test_drone_wind_search_smoke() -> None:
    report = run_drone_wind_search(
        DroneWindSearchConfig(
            seeds=(110150,),
            train_episodes=1,
            dagger_rounds=1,
            dagger_episodes=1,
            window=4,
            hidden=8,
            epochs=1,
            batch_size=8,
            max_steps=300,
        )
    )
    assert report["task"] == "world.drone.random-search.v1"
    assert report["experiment"] == "0177"
    assert report["condition"]["target_hidden_at_reset"] == 1.0
    assert report["gates"]["H6_replay_hash"] is True
    assert report["gates"]["H7_cost"] is True
    assert report["rows"]["dagger"] > 0
