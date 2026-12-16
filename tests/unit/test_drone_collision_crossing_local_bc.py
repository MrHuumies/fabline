from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_collision_crossing import (
    DroneCollisionCrossingConfig,
    _world_config,
    make_collision_crossing_state,
)
from fabline.harness.drone_collision_crossing_local_bc import (
    DroneCollisionCrossingLocalBCConfig,
    local_observation,
    run_drone_collision_crossing_local_bc,
)
from fabline.worlds.drone import DroneWorld


def test_collision_crossing_local_bc_config_validation() -> None:
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCollisionCrossingLocalBCConfig(train_episodes=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCollisionCrossingLocalBCConfig(dagger_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneCollisionCrossingLocalBCConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneCollisionCrossingLocalBCConfig(hidden=0)
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneCollisionCrossingLocalBCConfig(eval_seeds=())
    with pytest.raises(ValueError, match="sensor_range"):
        DroneCollisionCrossingLocalBCConfig(sensor_range=0.0)


def test_collision_crossing_local_observation_shape_and_mask() -> None:
    task = DroneCollisionCrossingConfig(seeds=(200150,))
    world_config = _world_config(task)
    world = DroneWorld(world_config)
    world.state = make_collision_crossing_state(
        200150, task, world_config
    )
    observation = local_observation(
        world, 0, sensor_range=60.0
    )
    assert observation.shape == (17,)
    assert np.all(np.isfinite(observation))
    close = local_observation(world, 0, sensor_range=1.0)
    assert close[10] == 0.0
    assert close[9] == 0.0
    assert close[8] == 0.0
    assert close[-1] == 0.0


def test_collision_crossing_local_bc_smoke() -> None:
    report = run_drone_collision_crossing_local_bc(
        DroneCollisionCrossingLocalBCConfig(
            train_episodes=2,
            dagger_rounds=1,
            dagger_episodes=2,
            hidden=8,
            max_iter=20,
            eval_seeds=(200150, 200151),
        )
    )
    assert report["experiment"] == "0219"
    assert report["task"] == "world.drone.collision-crossing.v1"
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
