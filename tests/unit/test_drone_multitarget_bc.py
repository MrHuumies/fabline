from __future__ import annotations

from fabline.harness.drone_multitarget import DroneMultiTargetConfig
from fabline.harness.drone_multitarget_bc import (
    DroneMultiTargetBCConfig,
    run_drone_multitarget_bc,
)


def test_drone_multitarget_bc_config_validation() -> None:
    import pytest

    with pytest.raises(ValueError, match="episode budgets"):
        DroneMultiTargetBCConfig(train_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneMultiTargetBCConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneMultiTargetBCConfig(eval_seeds=())


def test_drone_multitarget_bc_smoke() -> None:
    report = run_drone_multitarget_bc(
        DroneMultiTargetBCConfig(
            train_episodes=1,
            train_seed_start=31_000,
            dagger_rounds=1,
            dagger_episodes=1,
            hidden=8,
            max_iter=10,
            eval_seeds=(110150,),
        ),
        DroneMultiTargetConfig(seeds=(110150,), max_steps=300),
    )
    assert report["task"] == "world.drone.multitarget-search.v1"
    assert report["experiment"] == "0182"
    assert report["gates"]["H5_replay_hash"] is True
    assert report["gates"]["H6_cost"] is True
    assert report["rows"]["dagger"] > 0
