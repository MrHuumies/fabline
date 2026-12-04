from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_local import (
    DroneLocalConfig,
    local_observation,
    ray_distances,
    run_drone_local,
)
from fabline.worlds.drone import (
    DroneBody,
    DroneConfig,
    DroneState,
    DroneWorld,
)


def test_ray_sensor_shape() -> None:
    config = DroneConfig(obstacle_count=3, obstacle_clearance=8.0)
    world = DroneWorld(config)
    world.reset(110150)
    ranges = ray_distances(world, rays=16, sensor_range=20.0)
    assert ranges.shape == (1, 16)
    assert np.all(ranges >= 0.0)
    assert np.all(ranges <= 20.0)
    observation = local_observation(world, rays=16, sensor_range=20.0)
    assert observation.shape == (28,)
    assert np.all(np.isfinite(observation))


def test_ray_sensor_geometry_and_determinism() -> None:
    world = DroneWorld(DroneConfig())
    world.state = DroneState(
        seed=1,
        tick=0,
        width=100.0,
        height=100.0,
        drones=(DroneBody(id=0, x=10.0, y=10.0, vx=0.0, vy=0.0, battery=100.0),),
        targets=((90.0, 90.0),),
        obstacles=((20.0, 10.0, 2.0),),
        wind=(0.0, 0.0),
    )
    first = ray_distances(world, rays=4, sensor_range=20.0)
    second = ray_distances(world, rays=4, sensor_range=20.0)
    assert np.array_equal(first, second)
    assert first[0, 0] == pytest.approx(8.0)
    assert first[0, 2] == pytest.approx(20.0)


def test_drone_local_smoke() -> None:
    report = run_drone_local(
        DroneLocalConfig(
            seeds=(110150,),
            max_steps=1_000,
            obstacle_count=2,
            obstacle_radius=3.0,
            obstacle_clearance=8.0,
        )
    )
    assert report["task"] == "world.drone.local-waypoint.v1"
    assert report["experiment"] == "0167"
    assert report["gates"]["H6_replay_hash"] is True
    assert report["gates"]["H7_cost"] is True
    assert "local_potential" in report["results"]
