from __future__ import annotations

from fabline.harness.drone_random_search import DroneRandomSearchConfig
from fabline.harness.drone_random_search_frame_bc import (
    DroneRandomSearchFrameBCConfig,
    run_drone_random_search_frame_bc,
)


def test_drone_random_search_frame_bc_config_validation() -> None:
    import pytest

    with pytest.raises(ValueError, match="window"):
        DroneRandomSearchFrameBCConfig(window=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneRandomSearchFrameBCConfig(train_episodes=0)
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneRandomSearchFrameBCConfig(eval_seeds=())


def test_drone_random_search_frame_bc_smoke() -> None:
    report = run_drone_random_search_frame_bc(
        DroneRandomSearchFrameBCConfig(
            train_episodes=1,
            train_seed_start=31_000,
            dagger_rounds=1,
            dagger_episodes=1,
            hidden=8,
            max_iter=10,
            window=3,
            eval_seeds=(110150,),
        ),
        DroneRandomSearchConfig(seeds=(110150,), max_steps=300),
    )
    assert report["task"] == "world.drone.random-search.v1"
    assert report["experiment"] == "0175"
    assert report["gates"]["H5_replay_hash"] is True
    assert report["gates"]["H6_cost"] is True
    assert report["rows"]["dagger"] > 0
