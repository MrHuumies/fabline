from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_formation_convoy_noise import (
    NoisyLocalPolicy,
    feature_noise_std,
    local_observation_noise,
)
from fabline.harness.drone_moving_formation import (
    DroneMovingFormationConfig,
    _world_config,
    make_moving_formation_state,
)
from fabline.harness.drone_moving_formation_noise import (
    DroneMovingFormationNoiseConfig,
    run_drone_moving_formation_noise,
)
from fabline.worlds.drone import DroneWorld


def test_moving_formation_noise_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneMovingFormationNoiseConfig(eval_seeds=())
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationNoiseConfig(clean_episodes=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationNoiseConfig(noisy_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneMovingFormationNoiseConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneMovingFormationNoiseConfig(hidden=0)
    with pytest.raises(ValueError, match="sensor_range"):
        DroneMovingFormationNoiseConfig(sensor_range=0.0)
    with pytest.raises(ValueError, match="train_noise_levels"):
        DroneMovingFormationNoiseConfig(
            train_noise_levels=()
        )
    with pytest.raises(ValueError, match="eval_noise_levels"):
        DroneMovingFormationNoiseConfig(
            eval_noise_levels=()
        )
    with pytest.raises(ValueError, match="non-negative"):
        DroneMovingFormationNoiseConfig(
            train_noise_levels=(-0.1,)
        )
    with pytest.raises(ValueError, match="non-negative"):
        DroneMovingFormationNoiseConfig(
            eval_noise_levels=(-0.1,)
        )


def test_moving_noise_contract_determinism_and_smoke() -> None:
    task = DroneMovingFormationConfig(
        seeds=(570150,),
        max_steps=600,
        rotation_steps=300,
    )
    wc = _world_config(task)
    state = make_moving_formation_state(570150, task, wc)
    world = DroneWorld(wc)
    world.state = state
    std = feature_noise_std(wc, 1.0)
    assert std.shape == (17,)
    assert std[5] == 0.0 and std[10] == 0.0
    assert std[13] == 0.0 and std[16] == 0.0
    first = local_observation_noise(world, 1.0)
    second = local_observation_noise(world, 1.0)
    assert np.array_equal(first, second)
    zero = local_observation_noise(world, 0.0)
    assert np.all(zero == 0.0)
    model = _ConstantModel()
    policy = NoisyLocalPolicy(
        model,
        sensor_range=60.0,
        noise_scale=1.0,
        name="constant",
    )
    action_a = policy.act(world)
    action_b = policy.act(world)
    assert np.array_equal(action_a, action_b)
    assert action_a.shape == (4, 2)
    report = run_drone_moving_formation_noise(
        DroneMovingFormationNoiseConfig(
            eval_seeds=(570150, 570151),
            clean_episodes=1,
            noisy_episodes=2,
            dagger_rounds=0,
            hidden=8,
            max_iter=10,
            max_steps=600,
            rotation_steps=300,
            train_noise_levels=(0.0, 1.0),
            eval_noise_levels=(0.0, 1.0),
        )
    )
    assert report["experiment"] == "0235"
    assert report["task"] == "world.drone.moving-formation.v1"
    assert len(report["levels"]) == 2
    assert set(report["levels"][0]["results"]) == {
        "clean_bc",
        "clean_dagger",
        "noisy_bc",
        "noisy_dagger",
    }
    assert report["gates"]["H9_replay_hash"] is True
    assert report["gates"]["H10_cost"] is True
    assert report["replay"]["state_hash"]


class _ConstantModel:
    def predict(self, observations: np.ndarray) -> np.ndarray:
        return np.zeros((len(observations), 2))
