from __future__ import annotations

import pytest

from fabline.harness.drone_moving_delay_regime import (
    DroneMovingDelayRegimeConfig,
    run_drone_moving_delay_regime,
)


def test_drone_moving_delay_regime_config_validation() -> None:
    with pytest.raises(ValueError, match="delays"):
        DroneMovingDelayRegimeConfig(delays=())
    with pytest.raises(ValueError, match="non-negative"):
        DroneMovingDelayRegimeConfig(delays=(-1,))
    with pytest.raises(ValueError, match="sorted and unique"):
        DroneMovingDelayRegimeConfig(delays=(30, 0))
    with pytest.raises(ValueError, match="target_velocity"):
        DroneMovingDelayRegimeConfig(target_velocity=(0.0, 0.0))
    with pytest.raises(ValueError, match="max_steps"):
        DroneMovingDelayRegimeConfig(max_steps=90, delays=(0, 90))


def test_drone_moving_delay_regime_smoke() -> None:
    report = run_drone_moving_delay_regime(
        DroneMovingDelayRegimeConfig(seeds=(110150,))
    )
    assert report["task"] == "world.drone.moving-report.v1"
    assert report["experiment"] == "0193"
    assert report["gates"]["H7_one_report"] is True
    assert report["gates"]["H8_replay_hash"] is True
    assert report["gates"]["H9_cost"] is True
    assert [row["delay"] for row in report["results"]] == [
        0,
        30,
        60,
        90,
    ]
    assert report["results"][0]["lead"]["success_rate"] == 1.0
    assert report["replay"]["state_hash"]
