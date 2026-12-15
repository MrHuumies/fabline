from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_collision_swap import (
    DroneCollisionSwapConfig,
    _world_config,
    make_collision_swap_state,
    run_drone_collision_swap,
)
from fabline.worlds.drone import DroneWorld


def test_collision_swap_config_validation() -> None:
    with pytest.raises(ValueError, match="seeds"):
        DroneCollisionSwapConfig(seeds=())
    with pytest.raises(ValueError, match="width and height"):
        DroneCollisionSwapConfig(width=0.0)
    with pytest.raises(ValueError, match="max_steps"):
        DroneCollisionSwapConfig(max_steps=0)
    with pytest.raises(ValueError, match="target_radius"):
        DroneCollisionSwapConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="collision_radius must be positive"):
        DroneCollisionSwapConfig(collision_radius=0.0)
    with pytest.raises(ValueError, match="half width"):
        DroneCollisionSwapConfig(collision_radius=50.0)
    with pytest.raises(ValueError, match="lane_y"):
        DroneCollisionSwapConfig(lane_y=(80.0, 20.0))
    with pytest.raises(ValueError, match="start_x_left"):
        DroneCollisionSwapConfig(start_x_left=(25.0, 10.0))
    with pytest.raises(ValueError, match="start_x_right"):
        DroneCollisionSwapConfig(start_x_right=(90.0, 75.0))
    with pytest.raises(ValueError, match="start x ranges"):
        DroneCollisionSwapConfig(start_x_left=(10.0, 80.0))
    with pytest.raises(ValueError, match="kp"):
        DroneCollisionSwapConfig(kp=0.0)
    with pytest.raises(ValueError, match="avoid_radius"):
        DroneCollisionSwapConfig(avoid_radius=-1.0)
    with pytest.raises(ValueError, match="avoidance gains"):
        DroneCollisionSwapConfig(repulsion=-1.0)


def test_collision_swap_state_and_collision_flag() -> None:
    cfg = DroneCollisionSwapConfig(seeds=(110150,))
    world_config = _world_config(cfg)
    assert world_config.drone_collision_radius == 1.0
    state = make_collision_swap_state(
        110150, cfg, world_config
    )
    assert state.targets[0] == (
        state.drones[1].x,
        state.drones[1].y,
    )
    assert np.hypot(
        state.drones[0].x - state.drones[1].x,
        state.drones[0].y - state.drones[1].y,
    ) > cfg.collision_radius
    world = DroneWorld(world_config)
    world.state = state
    assert world.state_hash() == state.state_hash()


def test_drone_collision_swap_smoke() -> None:
    report = run_drone_collision_swap(
        DroneCollisionSwapConfig(
            seeds=(110150, 110151),
            max_steps=800,
        )
    )
    assert report["experiment"] == "0216"
    assert report["task"] == "world.drone.collision-swap.v1"
    assert set(report["results"]) == {
        "independent",
        "separation_aware",
        "hover",
        "random",
    }
    assert report["rows"]["seeds"] == 2
    assert report["gates"]["H6_replay_hash"] is True
    assert report["gates"]["H7_cost"] is True
    assert report["replay"]["state_hash"]
