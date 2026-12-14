from __future__ import annotations

import pytest

from fabline.harness.drone_moving_delay_bc import (
    DroneMovingDelayBCConfig,
    run_drone_moving_delay_bc,
)


def test_drone_moving_delay_bc_config_validation() -> None:
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingDelayBCConfig(train_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneMovingDelayBCConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneMovingDelayBCConfig(hidden=0)
    with pytest.raises(ValueError, match="eval_delays"):
        DroneMovingDelayBCConfig(eval_delays=())
    with pytest.raises(ValueError, match="max_steps"):
        DroneMovingDelayBCConfig(max_steps=90, eval_delays=(60, 90))
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneMovingDelayBCConfig(eval_seeds=())


def test_drone_moving_delay_bc_smoke() -> None:
    report = run_drone_moving_delay_bc(
        DroneMovingDelayBCConfig(
            train_episodes=1,
            dagger_rounds=0,
            dagger_episodes=1,
            hidden=8,
            max_iter=20,
            eval_seeds=(110150,),
        )
    )
    assert report["task"] == "world.drone.moving-report.v1"
    assert report["experiment"] == "0194"
    assert report["rows"]["teacher"] > 0
    assert report["rows"]["dagger"] == report["rows"]["teacher"]
    assert report["gates"]["H7_replay_hash"] is True
    assert report["gates"]["H8_cost"] is True
    assert set(report["results"]) == {"60", "90"}
    for delay in ("60", "90"):
        assert set(report["results"][delay]) == {
            "teacher",
            "receiver_bc",
            "receiver_dagger",
            "naive",
        }
    assert report["replay"]["state_hash"]
