from __future__ import annotations

from fabline.harness.drone_block import DroneBlockConfig
from fabline.harness.drone_block_bc import (
    DroneBlockBCConfig,
    run_drone_block_bc,
)


def test_drone_block_bc_config_validation() -> None:
    import pytest

    with pytest.raises(ValueError, match="episode budgets"):
        DroneBlockBCConfig(train_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneBlockBCConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneBlockBCConfig(eval_seeds=())


def test_drone_block_bc_smoke() -> None:
    report = run_drone_block_bc(
        DroneBlockBCConfig(
            train_episodes=1,
            train_seed_start=31_000,
            dagger_rounds=1,
            dagger_episodes=1,
            hidden=8,
            max_iter=10,
            eval_seeds=(110150,),
        ),
        DroneBlockConfig(seeds=(110150,), max_steps=300),
    )
    assert report["task"] == "world.drone.blocked-waypoint.v1"
    assert report["experiment"] == "0169"
    assert report["gates"]["H6_replay_hash"] is True
    assert report["gates"]["H7_cost"] is True
    assert report["rows"]["dagger"] > 0
