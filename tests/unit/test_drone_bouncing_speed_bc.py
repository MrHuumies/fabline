from __future__ import annotations

import pytest

from fabline.harness.drone_bouncing_speed_bc import (
    DroneBouncingSpeedBCConfig,
    run_drone_bouncing_speed_bc,
)


def test_drone_bouncing_speed_bc_config_validation() -> None:
    with pytest.raises(ValueError, match="train_speed"):
        DroneBouncingSpeedBCConfig(train_speed=0.0)
    with pytest.raises(ValueError, match="eval_speeds"):
        DroneBouncingSpeedBCConfig(eval_speeds=())
    with pytest.raises(ValueError, match="positive"):
        DroneBouncingSpeedBCConfig(eval_speeds=(-0.2, 0.6))
    with pytest.raises(ValueError, match="episode budgets"):
        DroneBouncingSpeedBCConfig(train_episodes=0)
    with pytest.raises(ValueError, match="model budgets"):
        DroneBouncingSpeedBCConfig(hidden=0)
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneBouncingSpeedBCConfig(eval_seeds=())


def test_drone_bouncing_speed_bc_smoke() -> None:
    report = run_drone_bouncing_speed_bc(
        DroneBouncingSpeedBCConfig(
            train_episodes=1,
            dagger_rounds=0,
            dagger_episodes=1,
            hidden=8,
            max_iter=20,
            eval_seeds=(110150,),
        )
    )
    assert report["task"] == "world.drone.bouncing-report.v1"
    assert report["experiment"] == "0198"
    assert report["rows"]["teacher"] > 0
    assert report["rows"]["dagger"] == report["rows"]["teacher"]
    assert report["gates"]["H5_one_report"] is True
    assert report["gates"]["H6_replay_hash"] is True
    assert report["gates"]["H7_cost"] is True
    assert len(report["results"]) == 6
    assert report["replay"]["state_hash"]
