from __future__ import annotations

from fabline.harness.drone_waypoint import (
    DroneWaypointConfig,
    run_drone_waypoint,
)


def test_drone_waypoint_config_validation() -> None:
    import pytest

    with pytest.raises(ValueError, match="seeds"):
        DroneWaypointConfig(seeds=())
    with pytest.raises(ValueError, match="max_steps"):
        DroneWaypointConfig(max_steps=0)


def test_drone_waypoint_smoke() -> None:
    report = run_drone_waypoint(
        DroneWaypointConfig(
            seeds=(110150,),
            max_steps=500,
            obstacle_count=0,
        )
    )
    assert report["task"] == "world.drone.waypoint.v1"
    assert report["experiment"] == "0165"
    assert report["gates"]["H1_scripted_success"] is True
    assert report["gates"]["H4_replay_hash"] is True
    assert report["gates"]["H5_cost"] is True
    assert report["results"]["random"]["success_rate"] == 0.0
