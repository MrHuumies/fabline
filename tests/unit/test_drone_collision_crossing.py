from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_collision_crossing import (
    DroneCollisionCrossingConfig,
    _min_separation,
    _world_config,
    make_collision_crossing_state,
    run_drone_collision_crossing,
)
from fabline.worlds.drone import DroneWorld


def test_collision_crossing_config_validation() -> None:
    with pytest.raises(ValueError, match="seeds"):
        DroneCollisionCrossingConfig(seeds=())
    with pytest.raises(ValueError, match="width and height"):
        DroneCollisionCrossingConfig(width=0.0)
    with pytest.raises(ValueError, match="max_steps"):
        DroneCollisionCrossingConfig(max_steps=0)
    with pytest.raises(ValueError, match="target_radius"):
        DroneCollisionCrossingConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="collision_radius must be positive"):
        DroneCollisionCrossingConfig(collision_radius=0.0)
    with pytest.raises(ValueError, match="half width"):
        DroneCollisionCrossingConfig(collision_radius=50.0)
    with pytest.raises(ValueError, match="center_range"):
        DroneCollisionCrossingConfig(center_range=(55.0, 45.0))
    with pytest.raises(ValueError, match="center_range exceeds"):
        DroneCollisionCrossingConfig(
            height=60.0, center_range=(45.0, 70.0)
        )
    with pytest.raises(ValueError, match="spawn_radius_range"):
        DroneCollisionCrossingConfig(spawn_radius_range=(28.0, 22.0))
    with pytest.raises(ValueError, match="spawn circle"):
        DroneCollisionCrossingConfig(spawn_radius_range=(22.0, 60.0))
    with pytest.raises(ValueError, match="kp"):
        DroneCollisionCrossingConfig(kp=0.0)
    with pytest.raises(ValueError, match="avoid_radius"):
        DroneCollisionCrossingConfig(avoid_radius=-1.0)
    with pytest.raises(ValueError, match="avoidance gains"):
        DroneCollisionCrossingConfig(repulsion=-1.0)


def test_collision_crossing_state_and_opposite_targets() -> None:
    cfg = DroneCollisionCrossingConfig(seeds=(200150,))
    world_config = _world_config(cfg)
    assert world_config.n_drones == 4
    assert world_config.drone_collision_radius == 1.0
    state = make_collision_crossing_state(
        200150, cfg, world_config
    )
    assert len(state.drones) == 4
    assert len(state.targets) == 4
    for index, drone in enumerate(state.drones):
        target = state.targets[index]
        assert np.hypot(
            drone.x - target[0], drone.y - target[1]
        ) > cfg.collision_radius
        assert 0.0 <= target[0] <= cfg.width
        assert 0.0 <= target[1] <= cfg.height
    assert _min_separation(state) > cfg.collision_radius
    world = DroneWorld(world_config)
    world.state = state
    assert world.state_hash() == state.state_hash()


def test_drone_collision_crossing_smoke() -> None:
    report = run_drone_collision_crossing(
        DroneCollisionCrossingConfig(
            seeds=(200150, 200151),
            max_steps=1_200,
        )
    )
    assert report["experiment"] == "0218"
    assert report["task"] == "world.drone.collision-crossing.v1"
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
