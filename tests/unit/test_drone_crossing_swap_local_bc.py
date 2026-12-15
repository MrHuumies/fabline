from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_crossing_swap import (
    _world_config,
    make_crossing_swap_state,
)
from fabline.harness.drone_crossing_swap_local_bc import (
    DroneCrossingSwapLocalBCConfig,
    local_observation,
    run_drone_crossing_swap_local_bc,
)
from fabline.worlds.drone import DroneWorld


def test_local_bc_config_validation() -> None:
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCrossingSwapLocalBCConfig(train_episodes=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCrossingSwapLocalBCConfig(dagger_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneCrossingSwapLocalBCConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneCrossingSwapLocalBCConfig(hidden=0)
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneCrossingSwapLocalBCConfig(eval_seeds=())
    with pytest.raises(ValueError, match="sensor_range"):
        DroneCrossingSwapLocalBCConfig(sensor_range=0.0)


def test_local_observation_shape_and_mask() -> None:
    from fabline.harness.drone_crossing_swap import (
        DroneCrossingSwapConfig,
    )

    task = DroneCrossingSwapConfig(seeds=(110150,))
    world_config = _world_config(task)
    world = DroneWorld(world_config)
    world.state = make_crossing_swap_state(
        110150, task, world_config
    )
    obs = local_observation(world, 0, sensor_range=60.0)
    assert obs.shape == (11,)
    assert np.all(np.isfinite(obs))
    close = local_observation(world, 0, sensor_range=1.0)
    assert close[-1] == 0.0
    assert close[-3] == 0.0
    assert close[-2] == 0.0


def test_local_bc_smoke() -> None:
    report = run_drone_crossing_swap_local_bc(
        DroneCrossingSwapLocalBCConfig(
            train_episodes=2,
            dagger_rounds=1,
            dagger_episodes=2,
            hidden=8,
            max_iter=20,
            eval_seeds=(110150, 110151),
        )
    )
    assert report["experiment"] == "0211"
    assert report["task"] == "world.drone.crossing-swap.v1"
    assert set(report["results"]) == {
        "independent",
        "teacher",
        "hover",
        "random",
        "bc",
        "dagger",
    }
    assert report["rows"]["teacher"] > 0
    assert report["rows"]["dagger"] > report["rows"]["teacher"]
    assert len(report["dagger_history"]) == 1
    assert report["gates"]["H10_replay_hash"] is True
    assert report["gates"]["H11_cost"] is True
    assert report["replay"]["state_hash"]
