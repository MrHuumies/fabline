from __future__ import annotations

from fabline.harness.drone_random_search import DroneRandomSearchConfig
from fabline.harness.drone_random_search_bc import (
    DroneRandomSearchBCConfig,
    run_drone_random_search_bc,
)


def test_drone_random_search_bc_config_validation() -> None:
    import pytest

    with pytest.raises(ValueError, match="episode budgets"):
        DroneRandomSearchBCConfig(train_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneRandomSearchBCConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneRandomSearchBCConfig(eval_seeds=())


def test_drone_random_search_bc_smoke() -> None:
    report = run_drone_random_search_bc(
        DroneRandomSearchBCConfig(
            train_episodes=1,
            train_seed_start=31_000,
            dagger_rounds=1,
            dagger_episodes=1,
            hidden=8,
            max_iter=10,
            eval_seeds=(110150,),
        ),
        DroneRandomSearchConfig(seeds=(110150,), max_steps=300),
    )
    assert report["task"] == "world.drone.random-search.v1"
    assert report["experiment"] == "0174"
    assert report["gates"]["H6_replay_hash"] is True
    assert report["gates"]["H7_cost"] is True
    assert report["rows"]["dagger"] > 0
