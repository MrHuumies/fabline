from __future__ import annotations

import pytest

from fabline.harness.drone_moving_formation_robustness import (
    DEFAULT_VARIANTS,
    DroneMovingFormationRobustnessConfig,
    MovingFormationVariant,
    run_drone_moving_formation_robustness,
)


def test_moving_formation_robustness_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneMovingFormationRobustnessConfig(eval_seeds=())
    with pytest.raises(ValueError, match="width and height"):
        DroneMovingFormationRobustnessConfig(width=0.0)
    with pytest.raises(ValueError, match="max_steps"):
        DroneMovingFormationRobustnessConfig(max_steps=0)
    with pytest.raises(ValueError, match="target_radius"):
        DroneMovingFormationRobustnessConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="collision_radius"):
        DroneMovingFormationRobustnessConfig(
            collision_radius=0.0
        )
    with pytest.raises(ValueError, match="sensor_range"):
        DroneMovingFormationRobustnessConfig(
            sensor_range=0.0
        )
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationRobustnessConfig(train_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneMovingFormationRobustnessConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneMovingFormationRobustnessConfig(hidden=0)
    with pytest.raises(ValueError, match="variants must not"):
        DroneMovingFormationRobustnessConfig(variants=())
    with pytest.raises(ValueError, match="variant names"):
        DroneMovingFormationRobustnessConfig(
            variants=(DEFAULT_VARIANTS[0], DEFAULT_VARIANTS[0])
        )
    with pytest.raises(ValueError, match="missing required"):
        DroneMovingFormationRobustnessConfig(
            variants=(DEFAULT_VARIANTS[0],)
        )
    bad_lane = MovingFormationVariant(
        name="default",
        lane_y=(80.0, 20.0),
    )
    with pytest.raises(ValueError, match="lane_y"):
        DroneMovingFormationRobustnessConfig(
            variants=(bad_lane, *DEFAULT_VARIANTS[1:])
        )
    bad_velocity = MovingFormationVariant(
        name="default",
        target_velocity=(0.0, 0.0),
    )
    with pytest.raises(ValueError, match="target_velocity"):
        DroneMovingFormationRobustnessConfig(
            variants=(bad_velocity, *DEFAULT_VARIANTS[1:])
        )


def test_moving_formation_robustness_smoke() -> None:
    report = run_drone_moving_formation_robustness(
        DroneMovingFormationRobustnessConfig(
            eval_seeds=(530150, 530151),
            train_episodes=1,
            dagger_rounds=0,
            dagger_episodes=1,
            hidden=8,
            max_iter=10,
            max_steps=600,
            rotation_steps=300,
        )
    )
    assert report["experiment"] == "0233"
    assert report["task"] == "world.drone.moving-formation.v1"
    assert len(report["variants"]) == 11
    assert set(report["variants"][0]["results"]) == {
        "independent",
        "teacher",
        "local_bc",
        "local_dagger",
    }
    assert report["gates"]["H10_replay_hash"] is True
    assert report["gates"]["H11_cost"] is True
    assert report["replay"]["state_hash"]
