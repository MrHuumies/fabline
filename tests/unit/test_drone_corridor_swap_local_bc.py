from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_corridor_swap import (
    DroneCorridorSwapConfig,
    _world_config,
    make_corridor_swap_state,
)
from fabline.harness.drone_corridor_swap_local_bc import (
    DroneCorridorSwapLocalBCConfig,
    local_observation,
    run_drone_corridor_swap_local_bc,
)
from fabline.worlds.drone import DroneWorld


def test_corridor_swap_local_bc_config_validation() -> None:
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCorridorSwapLocalBCConfig(train_episodes=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCorridorSwapLocalBCConfig(dagger_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneCorridorSwapLocalBCConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneCorridorSwapLocalBCConfig(hidden=0)
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneCorridorSwapLocalBCConfig(eval_seeds=())
    with pytest.raises(ValueError, match="sensor_range"):
        DroneCorridorSwapLocalBCConfig(sensor_range=0.0)
    with pytest.raises(ValueError, match="teacher_settle_radius"):
        DroneCorridorSwapLocalBCConfig(
            teacher_settle_radius=0.0
        )


def test_corridor_swap_local_observation_shape_and_mask() -> None:
    task = DroneCorridorSwapConfig(seeds=(250150,))
    world_config = _world_config(task)
    world = DroneWorld(world_config)
    world.state = make_corridor_swap_state(
        250150, task, world_config
    )
    observation = local_observation(
        world, 0, sensor_range=60.0
    )
    assert observation.shape == (17,)
    assert np.all(np.isfinite(observation))
    close = local_observation(world, 0, sensor_range=1.0)
    assert close[8] == 0.0
    assert close[9] == 0.0
    assert close[10] == 0.0
    assert close[-1] == 0.0


def test_corridor_swap_local_bc_smoke() -> None:
    report = run_drone_corridor_swap_local_bc(
        DroneCorridorSwapLocalBCConfig(
            train_episodes=2,
            dagger_rounds=1,
            dagger_episodes=2,
            hidden=8,
            max_iter=20,
            eval_seeds=(250150, 250151),
        )
    )
    assert report["experiment"] == "0221"
    assert report["task"] == "world.drone.corridor-swap.v1"
    assert set(report["results"]) == {
        "independent",
        "teacher",
        "hover",
        "random",
        "local_bc",
        "local_dagger",
    }
    assert report["rows"]["teacher"] > 0
    assert report["rows"]["dagger"] > report["rows"]["teacher"]
    assert len(report["dagger_history"]) == 1
    assert report["gates"]["H10_replay_hash"] is True
    assert report["gates"]["H11_cost"] is True
    assert report["replay"]["state_hash"]
