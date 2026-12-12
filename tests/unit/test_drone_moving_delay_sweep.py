from __future__ import annotations

import pytest

from fabline.harness.drone_moving_delay_sweep import (
    DroneMovingDelaySweepConfig,
    run_drone_moving_delay_sweep,
)


def test_drone_moving_delay_sweep_config_validation() -> None:
    with pytest.raises(ValueError, match="delays"):
        DroneMovingDelaySweepConfig(delays=())
    with pytest.raises(ValueError, match="non-negative"):
        DroneMovingDelaySweepConfig(delays=(-1,))
    with pytest.raises(ValueError, match="sorted and unique"):
        DroneMovingDelaySweepConfig(delays=(30, 0))
    with pytest.raises(ValueError, match="seeds"):
        DroneMovingDelaySweepConfig(seeds=())


def test_drone_moving_delay_sweep_smoke() -> None:
    report = run_drone_moving_delay_sweep(
        DroneMovingDelaySweepConfig(
            delays=(0, 30),
            seeds=(110150,),
        )
    )
    assert report["task"] == "world.drone.moving-report.v1"
    assert report["experiment"] == "0192"
    assert report["gates"]["H1_lead_all_delays"] is True
    assert report["gates"]["H2_naive_all_delays"] is True
    assert report["gates"]["H5_replay_hash"] is True
    for row in report["results"]:
        assert row["lead"]["success_rate"] == 1.0
        assert row["naive"]["success_rate"] == 0.0
        assert row["lead"]["report_count"] == 1.0
        assert row["naive"]["report_count"] == 1.0
    assert report["replay"]["state_hash"]
