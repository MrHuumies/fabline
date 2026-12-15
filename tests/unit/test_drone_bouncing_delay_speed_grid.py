from __future__ import annotations

import pytest

from fabline.harness.drone_bouncing_delay_speed_grid import (
    DroneBouncingDelaySpeedGridConfig,
    run_drone_bouncing_delay_speed_grid,
)


def test_bouncing_delay_speed_grid_config_validation() -> None:
    with pytest.raises(ValueError, match="speeds"):
        DroneBouncingDelaySpeedGridConfig(speeds=())
    with pytest.raises(ValueError, match="positive"):
        DroneBouncingDelaySpeedGridConfig(speeds=(0.0, 0.6))
    with pytest.raises(ValueError, match="sorted and unique"):
        DroneBouncingDelaySpeedGridConfig(speeds=(0.6, 0.2))
    with pytest.raises(ValueError, match="delays"):
        DroneBouncingDelaySpeedGridConfig(delays=())
    with pytest.raises(ValueError, match="non-negative"):
        DroneBouncingDelaySpeedGridConfig(delays=(-1,))
    with pytest.raises(ValueError, match="sorted and unique"):
        DroneBouncingDelaySpeedGridConfig(delays=(30, 0))
    with pytest.raises(ValueError, match="max_steps"):
        DroneBouncingDelaySpeedGridConfig(max_steps=60, delays=(0, 60))
    with pytest.raises(ValueError, match="seeds"):
        DroneBouncingDelaySpeedGridConfig(seeds=())


def test_bouncing_delay_speed_grid_smoke() -> None:
    report = run_drone_bouncing_delay_speed_grid(
        DroneBouncingDelaySpeedGridConfig(seeds=(110150,))
    )
    assert report["task"] == "world.drone.bouncing-report.v1"
    assert report["experiment"] == "0201"
    assert len(report["results"]) == 25
    assert report["gates"]["H7_one_report"] is True
    assert report["gates"]["H8_replay_hash"] is True
    assert report["gates"]["H9_cost"] is True
    assert report["replay"]["state_hash"]
