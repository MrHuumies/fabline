from __future__ import annotations

import pytest

from fabline.harness.drone_bouncing_multispeed_bc import (
    DroneBouncingMultiSpeedBCConfig,
    run_drone_bouncing_multispeed_bc,
)


def test_drone_bouncing_multispeed_config_validation() -> None:
    with pytest.raises(ValueError, match="train_speeds"):
        DroneBouncingMultiSpeedBCConfig(train_speeds=())
    with pytest.raises(ValueError, match="positive"):
        DroneBouncingMultiSpeedBCConfig(train_speeds=(0.0, 0.6))
    with pytest.raises(ValueError, match="eval_speeds"):
        DroneBouncingMultiSpeedBCConfig(eval_speeds=())
    with pytest.raises(ValueError, match="episodes_per_speed"):
        DroneBouncingMultiSpeedBCConfig(episodes_per_speed=0)
    with pytest.raises(ValueError, match="dagger episodes"):
        DroneBouncingMultiSpeedBCConfig(dagger_episodes_per_speed=0)
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneBouncingMultiSpeedBCConfig(eval_seeds=())


def test_drone_bouncing_multispeed_smoke() -> None:
    report = run_drone_bouncing_multispeed_bc(
        DroneBouncingMultiSpeedBCConfig(
            episodes_per_speed=1,
            dagger_rounds=0,
            dagger_episodes_per_speed=1,
            hidden=8,
            max_iter=20,
            eval_seeds=(110150,),
        )
    )
    assert report["task"] == "world.drone.bouncing-report.v1"
    assert report["experiment"] == "0199"
    assert report["rows"]["teacher"] > 0
    assert report["rows"]["dagger"] == report["rows"]["teacher"]
    assert report["gates"]["H5_one_report"] is True
    assert report["gates"]["H6_replay_hash"] is True
    assert report["gates"]["H7_cost"] is True
    assert len(report["results"]) == 9
    assert report["replay"]["state_hash"]
