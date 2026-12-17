from __future__ import annotations

import pytest

from fabline.harness.drone_formation_convoy import (
    DroneFormationConvoyConfig,
    _world_config,
    make_formation_convoy_state,
)
from fabline.harness.drone_formation_convoy_local_bc import (
    DroneFormationConvoyLocalBCConfig,
    phase_aware_observation,
    run_drone_formation_convoy_local_bc,
)
from fabline.worlds.drone import DroneWorld


def test_formation_local_bc_config_validation() -> None:
    with pytest.raises(ValueError, match="episode budgets"):
        DroneFormationConvoyLocalBCConfig(train_episodes=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneFormationConvoyLocalBCConfig(
            dagger_episodes=0
        )
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneFormationConvoyLocalBCConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneFormationConvoyLocalBCConfig(hidden=0)
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneFormationConvoyLocalBCConfig(eval_seeds=())
    with pytest.raises(ValueError, match="sensor_range"):
        DroneFormationConvoyLocalBCConfig(sensor_range=0.0)
    with pytest.raises(ValueError, match="rotation_steps"):
        DroneFormationConvoyLocalBCConfig(
            rotation_steps=0
        )
    with pytest.raises(ValueError, match="formation_radius_max"):
        DroneFormationConvoyLocalBCConfig(
            formation_radius_max=8.0
        )


def test_phase_observation_and_smoke() -> None:
    task = DroneFormationConvoyConfig(
        seeds=(360150,),
        max_steps=600,
        rotation_steps=300,
    )
    wc = _world_config(task)
    state = make_formation_convoy_state(360150, task, wc)
    world = DroneWorld(wc)
    world.state = state
    local_obs = phase_aware_observation(
        world, 0, sensor_range=60.0
    )
    assert local_obs.shape == (20,)
    report = run_drone_formation_convoy_local_bc(
        DroneFormationConvoyLocalBCConfig(
            eval_seeds=(360150, 360151),
            train_episodes=1,
            dagger_rounds=0,
            dagger_episodes=1,
            hidden=8,
            max_iter=10,
            max_steps=600,
            rotation_steps=300,
        )
    )
    assert report["experiment"] == "0225"
    assert report["task"] == "world.drone.formation-convoy.v1"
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
    assert report["replay"]["policy"] == "local_dagger"
