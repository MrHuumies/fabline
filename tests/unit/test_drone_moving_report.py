from __future__ import annotations

import pytest

from fabline.harness.drone_moving_report import (
    DroneMovingReportConfig,
    make_moving_report_state,
    run_drone_moving_report,
)
from fabline.harness.drone_report import _world_config


def test_drone_moving_report_config_validation() -> None:
    with pytest.raises(ValueError, match="target_velocity"):
        DroneMovingReportConfig(target_velocity=(0.0, 0.0))
    with pytest.raises(ValueError, match="report_delay"):
        DroneMovingReportConfig(report_delay=-1)
    with pytest.raises(ValueError, match="max_steps"):
        DroneMovingReportConfig(max_steps=10, report_delay=10)
    with pytest.raises(ValueError, match="target x"):
        DroneMovingReportConfig(target=(-1.0, 50.0))


def test_moving_report_state_has_velocity() -> None:
    cfg = DroneMovingReportConfig(seeds=(110150,))
    world_config = _world_config(cfg)
    state = make_moving_report_state(110150, cfg, world_config)
    assert state.targets == (cfg.target, cfg.target)
    assert state.target_velocities == (
        cfg.target_velocity,
        cfg.target_velocity,
    )
    assert "target_velocities" in state.canonical()


def test_drone_moving_report_smoke() -> None:
    report = run_drone_moving_report(
        DroneMovingReportConfig(seeds=(110150,))
    )
    assert report["task"] == "world.drone.moving-report.v1"
    assert report["experiment"] == "0190"
    assert report["targets_hidden_at_reset"] == 1.0
    assert report["target_displacement"] > 0.0
    assert report["gates"]["H4_one_report"] is True
    assert report["gates"]["H8_replay_hash"] is True
    assert report["gates"]["H9_cost"] is True
    assert report["results"]["lead"]["success_rate"] == 1.0
    assert report["results"]["naive"]["success_rate"] == 0.0
    assert report["replay"]["state_hash"]
