from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_gap import make_gap_state
from fabline.harness.drone_search import (
    DroneSearchConfig,
    run_drone_search,
    search_observation,
)
from fabline.worlds.drone import DroneBody, DroneConfig, DroneWorld


def test_drone_search_config_validation() -> None:
    with pytest.raises(ValueError, match="target_sensor_range"):
        DroneSearchConfig(target_sensor_range=0.0)
    with pytest.raises(ValueError, match="virtual_target x"):
        DroneSearchConfig(virtual_target=(101.0, 50.0))
    with pytest.raises(ValueError, match="search_repulsion"):
        DroneSearchConfig(search_repulsion=-1.0)


def test_search_observation_hides_and_reveals_target() -> None:
    cfg = DroneSearchConfig()
    world_config = DroneConfig(
        width=cfg.width,
        height=cfg.height,
        n_drones=1,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        obstacle_count=0,
    )
    world = DroneWorld(world_config)
    world.state = make_gap_state(110150, cfg, world_config)
    hidden = search_observation(world, cfg)
    assert hidden[8] == 0.0
    assert hidden[9] == 0.0
    assert hidden.shape == (28,)

    state = world.state
    assert state is not None
    state.drones = (
        DroneBody(
            id=0,
            x=80.0,
            y=50.0,
            vx=0.0,
            vy=0.0,
            battery=100.0,
        ),
    )
    visible = search_observation(world, cfg)
    assert visible[8] != 0.0
    assert np.isfinite(visible).all()


def test_drone_search_smoke() -> None:
    report = run_drone_search(
        DroneSearchConfig(
            seeds=(110150,),
            max_steps=1_200,
        )
    )
    assert report["task"] == "world.drone.target-search.v1"
    assert report["experiment"] == "0172"
    assert report["target_hidden_at_reset"] == 1.0
    assert report["gates"]["H4_target_hidden_at_reset"] is True
    assert report["gates"]["H5_replay_hash"] is True
    assert report["gates"]["H6_cost"] is True
    assert report["results"]["search"]["success_rate"] == 1.0
