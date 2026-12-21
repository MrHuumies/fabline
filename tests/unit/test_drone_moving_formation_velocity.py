from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_moving_formation import (
    DroneMovingFormationConfig,
    _world_config,
    make_moving_formation_state,
)
from fabline.harness.drone_moving_formation_robustness import (
    MovingFormationVariant,
)
from fabline.harness.drone_moving_formation_velocity import (
    EXTRAPOLATION_VARIANTS,
    TRAIN_VARIANTS,
    DroneMovingFormationVelocityConfig,
    run_drone_moving_formation_velocity,
    velocity_aware_observation,
)
from fabline.worlds.drone import DroneWorld


def test_moving_velocity_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneMovingFormationVelocityConfig(eval_seeds=())
    with pytest.raises(ValueError, match="train_variants"):
        DroneMovingFormationVelocityConfig(
            train_variants=()
        )
    with pytest.raises(ValueError, match="extrapolation_variants"):
        DroneMovingFormationVelocityConfig(
            extrapolation_variants=()
        )
    with pytest.raises(ValueError, match="disjoint"):
        DroneMovingFormationVelocityConfig(
            extrapolation_variants=(TRAIN_VARIANTS[0],)
        )
    with pytest.raises(ValueError, match="missing required"):
        DroneMovingFormationVelocityConfig(
            train_variants=TRAIN_VARIANTS[1:]
        )
    with pytest.raises(ValueError, match="variant names"):
        DroneMovingFormationVelocityConfig(
            extrapolation_variants=(
                EXTRAPOLATION_VARIANTS[0],
                EXTRAPOLATION_VARIANTS[0],
            )
        )
    with pytest.raises(ValueError, match="train_episodes"):
        DroneMovingFormationVelocityConfig(train_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneMovingFormationVelocityConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneMovingFormationVelocityConfig(hidden=0)
    with pytest.raises(ValueError, match="sensor_range"):
        DroneMovingFormationVelocityConfig(sensor_range=0.0)
    bad = MovingFormationVariant(
        name="bad", target_velocity=(0.0, 0.0)
    )
    with pytest.raises(ValueError, match="target_velocity"):
        DroneMovingFormationVelocityConfig(
            extrapolation_variants=(*EXTRAPOLATION_VARIANTS, bad)
        )


def test_moving_velocity_observation_and_smoke() -> None:
    task = DroneMovingFormationConfig(
        seeds=(650150,),
        max_steps=600,
        rotation_steps=300,
    )
    wc = _world_config(task)
    world = DroneWorld(wc)
    world.state = make_moving_formation_state(
        650150, task, wc
    )
    observation = velocity_aware_observation(
        world, 0, sensor_range=60.0
    )
    assert observation.shape == (19,)
    assert np.isfinite(observation).all()
    report = run_drone_moving_formation_velocity(
        DroneMovingFormationVelocityConfig(
            eval_seeds=(650150, 650151),
            train_episodes=2,
            dagger_rounds=0,
            hidden=8,
            max_iter=10,
            max_steps=600,
            rotation_steps=300,
        )
    )
    assert report["experiment"] == "0239"
    assert report["task"] == "world.drone.moving-formation.v1"
    assert report["features"] == {"local": 17, "velocity": 19}
    assert len(report["variants"]) == 5
    assert set(report["variants"][0]["results"]) == {
        "independent",
        "teacher",
        "local_bc",
        "local_dagger",
        "velocity_bc",
        "velocity_dagger",
    }
    assert report["gates"]["H9_replay_hash"] is True
    assert report["gates"]["H10_cost"] is True
    assert report["replay"]["state_hash"]
