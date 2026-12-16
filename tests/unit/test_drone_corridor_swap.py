from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_corridor_swap import (
    DroneCorridorSwapConfig,
    _min_separation,
    _world_config,
    make_corridor_swap_state,
    run_drone_corridor_swap,
)
from fabline.worlds.drone import DroneWorld


def test_corridor_swap_config_validation() -> None:
    with pytest.raises(ValueError, match="seeds"):
        DroneCorridorSwapConfig(seeds=())
    with pytest.raises(ValueError, match="width and height"):
        DroneCorridorSwapConfig(width=0.0)
    with pytest.raises(ValueError, match="max_steps"):
        DroneCorridorSwapConfig(max_steps=0)
    with pytest.raises(ValueError, match="target_radius"):
        DroneCorridorSwapConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="collision_radius must be positive"):
        DroneCorridorSwapConfig(collision_radius=0.0)
    with pytest.raises(ValueError, match="half width"):
        DroneCorridorSwapConfig(collision_radius=50.0)
    with pytest.raises(ValueError, match="lane_y"):
        DroneCorridorSwapConfig(lane_y=(60.0, 40.0))
    with pytest.raises(ValueError, match="left_rear"):
        DroneCorridorSwapConfig(left_rear=(16.0, 8.0))
    with pytest.raises(ValueError, match="ordered and disjoint"):
        DroneCorridorSwapConfig(left_front=(10.0, 20.0))
    with pytest.raises(ValueError, match="kp"):
        DroneCorridorSwapConfig(kp=0.0)
    with pytest.raises(ValueError, match="avoid_radius"):
        DroneCorridorSwapConfig(avoid_radius=-1.0)
    with pytest.raises(ValueError, match="avoidance gains"):
        DroneCorridorSwapConfig(repulsion=-1.0)
    with pytest.raises(ValueError, match="settle_radius"):
        DroneCorridorSwapConfig(settle_radius=-1.0)


def test_corridor_swap_state_positions_and_targets() -> None:
    cfg = DroneCorridorSwapConfig(seeds=(250150,))
    world_config = _world_config(cfg)
    assert world_config.n_drones == 4
    assert world_config.drone_collision_radius == 1.0
    state = make_corridor_swap_state(
        250150, cfg, world_config
    )
    assert len(state.drones) == 4
    assert state.drones[0].y == state.drones[1].y
    assert state.drones[0].x < state.drones[1].x
    assert state.drones[1].x < state.drones[3].x < state.drones[2].x
    assert state.targets[0] == (
        state.drones[2].x,
        state.drones[2].y,
    )
    assert state.targets[1] == (
        state.drones[3].x,
        state.drones[3].y,
    )
    assert state.targets[2] == (
        state.drones[0].x,
        state.drones[0].y,
    )
    assert state.targets[3] == (
        state.drones[1].x,
        state.drones[1].y,
    )
    assert _min_separation(state) > cfg.collision_radius
    world = DroneWorld(world_config)
    world.state = state
    assert world.state_hash() == state.state_hash()
    assert np.isfinite(_min_separation(state))


def test_drone_corridor_swap_smoke() -> None:
    report = run_drone_corridor_swap(
        DroneCorridorSwapConfig(
            seeds=(250150, 250151),
            max_steps=1_200,
        )
    )
    assert report["experiment"] == "0220"
    assert report["task"] == "world.drone.corridor-swap.v1"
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
