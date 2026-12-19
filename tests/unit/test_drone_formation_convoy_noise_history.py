from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_formation_convoy_noise_history import (
    DroneFormationConvoyNoiseHistoryConfig,
    HistoryLocalPolicy,
    run_drone_formation_convoy_noise_history,
)


def test_history_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneFormationConvoyNoiseHistoryConfig(eval_seeds=())
    with pytest.raises(ValueError, match="train_episodes"):
        DroneFormationConvoyNoiseHistoryConfig(train_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneFormationConvoyNoiseHistoryConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneFormationConvoyNoiseHistoryConfig(hidden=0)
    with pytest.raises(ValueError, match="window"):
        DroneFormationConvoyNoiseHistoryConfig(window=0)
    with pytest.raises(ValueError, match="sensor_range"):
        DroneFormationConvoyNoiseHistoryConfig(sensor_range=0.0)
    with pytest.raises(ValueError, match="train_noise_levels"):
        DroneFormationConvoyNoiseHistoryConfig(
            train_noise_levels=()
        )
    with pytest.raises(ValueError, match="eval_noise_levels"):
        DroneFormationConvoyNoiseHistoryConfig(
            eval_noise_levels=()
        )
    with pytest.raises(ValueError, match="non-negative"):
        DroneFormationConvoyNoiseHistoryConfig(
            train_noise_levels=(-0.1,)
        )
    with pytest.raises(ValueError, match="non-negative"):
        DroneFormationConvoyNoiseHistoryConfig(
            eval_noise_levels=(-0.1,)
        )


class _ConstantModel:
    def predict(self, features: np.ndarray) -> np.ndarray:
        return np.zeros((len(features), 2))


def test_history_policy_determinism_and_smoke() -> None:
    model = _ConstantModel()
    policy_a = HistoryLocalPolicy(
        model,
        sensor_range=60.0,
        noise_scale=1.0,
        window=4,
        name="a",
    )
    policy_b = HistoryLocalPolicy(
        model,
        sensor_range=60.0,
        noise_scale=1.0,
        window=4,
        name="b",
    )
    report = run_drone_formation_convoy_noise_history(
        DroneFormationConvoyNoiseHistoryConfig(
            eval_seeds=(440150, 440151),
            train_episodes=1,
            dagger_rounds=0,
            hidden=8,
            max_iter=10,
            max_steps=600,
            rotation_steps=300,
            train_noise_levels=(0.0, 1.0),
            eval_noise_levels=(0.0, 1.0),
        )
    )
    assert report["experiment"] == "0229"
    assert report["task"] == "world.drone.formation-convoy.v1"
    assert len(report["levels"]) == 2
    assert set(report["levels"][0]["results"]) == {
        "single_bc",
        "single_dagger",
        "stack_bc",
        "stack_dagger",
    }
    assert report["gates"]["H7_replay_hash"] is True
    assert report["gates"]["H8_cost"] is True
    assert report["replay"]["state_hash"]
    assert policy_a.window == 4 and policy_b.window == 4
