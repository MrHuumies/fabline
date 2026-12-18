from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_formation_convoy import (
    DroneFormationConvoyConfig,
    _world_config,
    make_formation_convoy_state,
)
from fabline.harness.drone_formation_convoy_noise import (
    DroneFormationConvoyNoiseConfig,
    NoisyLocalPolicy,
    feature_noise_std,
    local_observation_noise,
    run_drone_formation_convoy_noise,
)
from fabline.worlds.drone import DroneWorld


def test_formation_noise_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneFormationConvoyNoiseConfig(eval_seeds=())
    with pytest.raises(ValueError, match="episode budgets"):
        DroneFormationConvoyNoiseConfig(clean_episodes=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneFormationConvoyNoiseConfig(noisy_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneFormationConvoyNoiseConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneFormationConvoyNoiseConfig(hidden=0)
    with pytest.raises(ValueError, match="sensor_range"):
        DroneFormationConvoyNoiseConfig(sensor_range=0.0)
    with pytest.raises(ValueError, match="train_noise_levels"):
        DroneFormationConvoyNoiseConfig(
            train_noise_levels=()
        )
    with pytest.raises(ValueError, match="eval_noise_levels"):
        DroneFormationConvoyNoiseConfig(
            eval_noise_levels=()
        )
    with pytest.raises(ValueError, match="non-negative"):
        DroneFormationConvoyNoiseConfig(
            train_noise_levels=(-0.1,)
        )
    with pytest.raises(ValueError, match="non-negative"):
        DroneFormationConvoyNoiseConfig(
            eval_noise_levels=(-0.1,)
        )


def test_noise_contract_determinism_and_smoke() -> None:
    task = DroneFormationConvoyConfig(
        seeds=(420150,),
        max_steps=600,
        rotation_steps=300,
    )
    wc = _world_config(task)
    state = make_formation_convoy_state(420150, task, wc)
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
    report = run_drone_formation_convoy_noise(
        DroneFormationConvoyNoiseConfig(
            eval_seeds=(420150, 420151),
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
    assert report["experiment"] == "0228"
    assert report["task"] == "world.drone.formation-convoy.v1"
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
