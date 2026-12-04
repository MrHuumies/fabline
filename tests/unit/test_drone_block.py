from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_block import (
    DroneBlockConfig,
    make_block_state,
    run_drone_block,
)
from fabline.worlds.drone import DroneConfig


def test_drone_block_config_validation() -> None:
    with pytest.raises(ValueError, match="seeds"):
        DroneBlockConfig(seeds=())
    with pytest.raises(ValueError, match="start_x"):
        DroneBlockConfig(start_x=(30.0, 10.0))
    with pytest.raises(ValueError, match="target x"):
        DroneBlockConfig(target=(101.0, 50.0))
    with pytest.raises(ValueError, match="gains"):
        DroneBlockConfig(repulsion=-1.0)


def test_block_state_is_deterministic_and_clear() -> None:
    cfg = DroneBlockConfig()
    world_config = DroneConfig(
        width=cfg.width,
        height=cfg.height,
        n_drones=1,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        obstacle_count=0,
    )
    first = make_block_state(110150, cfg, world_config)
    second = make_block_state(110150, cfg, world_config)
    assert first.state_hash() == second.state_hash()
    drone = first.drones[0]
    ox, oy, radius = first.obstacles[0]
    assert np.hypot(drone.x - ox, drone.y - oy) > radius + 0.5
    assert np.hypot(
        first.targets[0][0] - ox,
        first.targets[0][1] - oy,
    ) > radius + 0.5


def test_drone_block_smoke() -> None:
    report = run_drone_block(
        DroneBlockConfig(
            seeds=(110150,),
            max_steps=1_200,
        )
    )
    assert report["task"] == "world.drone.blocked-waypoint.v1"
    assert report["experiment"] == "0168"
    assert report["gates"]["H5_replay_hash"] is True
    assert report["gates"]["H6_cost"] is True
    assert report["results"]["local"]["success_rate"] == 1.0
    assert report["results"]["pd"]["success_rate"] == 0.0
