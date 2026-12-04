from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_random_search import (
    DroneRandomSearchConfig,
    make_random_search_state,
    run_drone_random_search,
)
from fabline.harness.drone_search import search_observation
from fabline.worlds.drone import DroneConfig, DroneWorld


def test_drone_random_search_config_validation() -> None:
    with pytest.raises(ValueError, match="target_y_range"):
        DroneRandomSearchConfig(target_y_range=(80.0, 20.0))
    with pytest.raises(ValueError, match="target_x"):
        DroneRandomSearchConfig(target_x=101.0)
    with pytest.raises(ValueError, match="sweep_trigger"):
        DroneRandomSearchConfig(sweep_trigger=(90.0, 80.0))


def test_random_target_state_is_deterministic_and_hidden() -> None:
    cfg = DroneRandomSearchConfig()
    world_config = DroneConfig(
        width=cfg.width,
        height=cfg.height,
        n_drones=1,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        obstacle_count=0,
    )
    first = make_random_search_state(110150, cfg, world_config)
    second = make_random_search_state(110150, cfg, world_config)
    assert first.state_hash() == second.state_hash()
    assert cfg.target_y_range[0] <= first.targets[0][1] <= cfg.target_y_range[1]
    drone = first.drones[0]
    target = first.targets[0]
    assert np.hypot(target[0] - drone.x, target[1] - drone.y) > cfg.target_sensor_range
    world = DroneWorld(world_config)
    world.state = first
    observation = search_observation(world, cfg)
    assert observation[8] == 0.0
    assert observation[9] == 0.0


def test_drone_random_search_smoke() -> None:
    report = run_drone_random_search(
        DroneRandomSearchConfig(
            seeds=(110150,),
            max_steps=1_500,
        )
    )
    assert report["task"] == "world.drone.random-search.v1"
    assert report["experiment"] == "0173"
    assert report["target_hidden_at_reset"] == 1.0
    assert report["gates"]["H4_target_hidden_at_reset"] is True
    assert report["gates"]["H5_replay_hash"] is True
    assert report["gates"]["H6_cost"] is True
    assert report["results"]["sweep"]["success_rate"] == 1.0
