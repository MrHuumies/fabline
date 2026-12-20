from __future__ import annotations

import pytest

from fabline.harness.drone_moving_formation_local_bc import (
    DroneMovingFormationLocalBCConfig,
    run_drone_moving_formation_local_bc,
)


def test_moving_formation_local_bc_config_validation() -> None:
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationLocalBCConfig(train_episodes=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationLocalBCConfig(dagger_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneMovingFormationLocalBCConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneMovingFormationLocalBCConfig(hidden=0)
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneMovingFormationLocalBCConfig(eval_seeds=())
    with pytest.raises(ValueError, match="sensor_range"):
        DroneMovingFormationLocalBCConfig(sensor_range=0.0)
    with pytest.raises(ValueError, match="target_velocity"):
        DroneMovingFormationLocalBCConfig(
            target_velocity=(0.0, 0.0)
        )
    with pytest.raises(ValueError, match="formation_radius_max"):
        DroneMovingFormationLocalBCConfig(
            formation_radius_max=8.0
        )


def test_moving_formation_local_bc_smoke() -> None:
    report = run_drone_moving_formation_local_bc(
        DroneMovingFormationLocalBCConfig(
            eval_seeds=(510150, 510151),
            train_episodes=1,
            dagger_rounds=0,
            dagger_episodes=1,
            hidden=8,
            max_iter=10,
            max_steps=600,
            rotation_steps=300,
        )
    )
    assert report["experiment"] == "0232"
    assert report["task"] == "world.drone.moving-formation.v1"
    assert report["features"] == {"local": 17, "phase": 20}
    assert set(report["results"]) == {
        "independent",
        "teacher",
        "hover",
        "random",
        "local_bc",
        "local_dagger",
        "phase_bc",
        "phase_dagger",
    }
    assert report["gates"]["H11_replay_hash"] is True
    assert report["gates"]["H12_cost"] is True
    assert report["replay"]["state_hash"]
