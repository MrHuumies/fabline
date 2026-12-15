from __future__ import annotations

import pytest

from fabline.harness.drone_collision_swap_radius_sweep import (
    DroneCollisionSwapRadiusSweepConfig,
    run_drone_collision_swap_radius_sweep,
)


def test_collision_radius_sweep_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneCollisionSwapRadiusSweepConfig(eval_seeds=())
    with pytest.raises(ValueError, match="radii must not"):
        DroneCollisionSwapRadiusSweepConfig(radii=())
    with pytest.raises(ValueError, match="radii must be positive"):
        DroneCollisionSwapRadiusSweepConfig(radii=(0.0,))
    with pytest.raises(ValueError, match="sorted and unique"):
        DroneCollisionSwapRadiusSweepConfig(radii=(2.0, 1.0))
    with pytest.raises(ValueError, match="base_collision_radius"):
        DroneCollisionSwapRadiusSweepConfig(
            base_collision_radius=7.0
        )
    with pytest.raises(ValueError, match="safety_margin_high"):
        DroneCollisionSwapRadiusSweepConfig(
            safety_margin_high=15.0
        )
    with pytest.raises(ValueError, match="width and height"):
        DroneCollisionSwapRadiusSweepConfig(width=0.0)
    with pytest.raises(ValueError, match="max_steps"):
        DroneCollisionSwapRadiusSweepConfig(max_steps=0)
    with pytest.raises(ValueError, match="target_radius"):
        DroneCollisionSwapRadiusSweepConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCollisionSwapRadiusSweepConfig(train_episodes=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCollisionSwapRadiusSweepConfig(dagger_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneCollisionSwapRadiusSweepConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneCollisionSwapRadiusSweepConfig(hidden=0)
    with pytest.raises(ValueError, match="sensor_range"):
        DroneCollisionSwapRadiusSweepConfig(sensor_range=0.0)


def test_collision_radius_sweep_smoke() -> None:
    report = run_drone_collision_swap_radius_sweep(
        DroneCollisionSwapRadiusSweepConfig(
            eval_seeds=(170150, 170151),
            radii=(0.5, 1.0, 12.0),
            base_collision_radius=1.0,
            safety_margin_high=12.0,
            train_episodes=2,
            dagger_rounds=1,
            dagger_episodes=2,
            hidden=8,
            max_iter=20,
        )
    )
    assert report["experiment"] == "0217"
    assert report["task"] == "world.drone.collision-swap.v1"
    assert len(report["sweep"]) == 3
    assert set(report["policy_margins"]) == {
        "independent",
        "teacher",
        "local_bc",
        "local_dagger",
    }
    assert report["gates"]["H8_replay_hash"] is True
    assert report["gates"]["H9_cost"] is True
    assert report["replay"]["state_hash"]
