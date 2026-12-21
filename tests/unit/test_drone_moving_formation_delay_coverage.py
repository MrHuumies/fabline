from __future__ import annotations

import pytest

from fabline.harness.drone_moving_formation_delay_coverage import (
    DroneMovingFormationDelayCoverageConfig,
    run_drone_moving_formation_delay_coverage,
)


def test_moving_delay_coverage_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneMovingFormationDelayCoverageConfig(eval_seeds=())
    with pytest.raises(ValueError, match="delays must not"):
        DroneMovingFormationDelayCoverageConfig(delays=())
    with pytest.raises(ValueError, match="non-negative integers"):
        DroneMovingFormationDelayCoverageConfig(delays=(-1, 0))
    with pytest.raises(ValueError, match="sorted and unique"):
        DroneMovingFormationDelayCoverageConfig(delays=(0, 2, 1))
    with pytest.raises(ValueError, match="train_delays must not"):
        DroneMovingFormationDelayCoverageConfig(
            train_delays=()
        )
    with pytest.raises(ValueError, match="train_delays must be"):
        DroneMovingFormationDelayCoverageConfig(
            train_delays=(4,)
        )
    with pytest.raises(ValueError, match="max_steps must exceed"):
        DroneMovingFormationDelayCoverageConfig(
            delays=(0, 10),
            train_delays=(0,),
            max_steps=5,
        )
    with pytest.raises(ValueError, match="replay_delay"):
        DroneMovingFormationDelayCoverageConfig(
            replay_delay=-1
        )
    with pytest.raises(ValueError, match="max_steps must exceed"):
        DroneMovingFormationDelayCoverageConfig(
            delays=(0, 5),
            train_delays=(0,),
            max_steps=10,
            replay_delay=10,
        )
    with pytest.raises(ValueError, match="width and height"):
        DroneMovingFormationDelayCoverageConfig(width=0.0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationDelayCoverageConfig(
            control_episodes=0
        )
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationDelayCoverageConfig(
            delay_episodes=0
        )
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneMovingFormationDelayCoverageConfig(
            dagger_rounds=-1
        )
    with pytest.raises(ValueError, match="model budgets"):
        DroneMovingFormationDelayCoverageConfig(hidden=0)
    with pytest.raises(ValueError, match="sensor_range"):
        DroneMovingFormationDelayCoverageConfig(
            sensor_range=0.0
        )


def test_moving_delay_coverage_smoke() -> None:
    report = run_drone_moving_formation_delay_coverage(
        DroneMovingFormationDelayCoverageConfig(
            eval_seeds=(610150, 610151),
            delays=(0, 1, 5),
            train_delays=(0, 5),
            control_episodes=1,
            delay_episodes=2,
            dagger_rounds=0,
            hidden=8,
            max_iter=10,
            max_steps=600,
            rotation_steps=300,
            replay_delay=1,
        )
    )
    assert report["experiment"] == "0237"
    assert report["task"] == "world.drone.moving-formation.v1"
    assert len(report["levels"]) == 3
    assert report["config"]["heldout_delays"] == [1]
    assert set(report["levels"][0]["results"]) == {
        "teacher",
        "independent",
        "control_dagger",
        "delayed_bc",
        "delayed_dagger",
    }
    assert report["gates"]["H11_replay_hash"] is True
    assert report["gates"]["H12_cost"] is True
    assert report["replay"]["state_hash"]
