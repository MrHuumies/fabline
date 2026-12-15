from __future__ import annotations

import pytest

from fabline.harness.drone_bouncing_speed_sweep import (
    DroneBouncingSpeedSweepConfig,
    run_drone_bouncing_speed_sweep,
)


def test_bouncing_speed_sweep_config_validation() -> None:
    with pytest.raises(ValueError, match="speeds"):
        DroneBouncingSpeedSweepConfig(speeds=())
    with pytest.raises(ValueError, match="positive"):
        DroneBouncingSpeedSweepConfig(speeds=(-0.2, 0.6))
    with pytest.raises(ValueError, match="sorted and unique"):
        DroneBouncingSpeedSweepConfig(speeds=(0.6, 0.2))
    with pytest.raises(ValueError, match="seeds"):
        DroneBouncingSpeedSweepConfig(seeds=())
    with pytest.raises(ValueError, match="max_steps"):
        DroneBouncingSpeedSweepConfig(max_steps=30, report_delay=30)


def test_bouncing_speed_sweep_smoke() -> None:
    report = run_drone_bouncing_speed_sweep(
        DroneBouncingSpeedSweepConfig(seeds=(110150,))
    )
    assert report["task"] == "world.drone.bouncing-report.v1"
    assert report["experiment"] == "0197"
    assert [row["speed"] for row in report["results"]] == [
        0.2,
        0.4,
        0.5,
        0.6,
        0.8,
        1.0,
    ]
    assert report["gates"]["H7_one_report"] is True
    assert report["gates"]["H8_replay_hash"] is True
    assert report["gates"]["H9_cost"] is True
    assert report["replay"]["state_hash"]
