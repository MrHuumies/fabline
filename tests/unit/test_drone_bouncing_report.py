from __future__ import annotations

import pytest

from fabline.harness.drone_bouncing_report import (
    DroneBouncingReportConfig,
    _make_state,
    run_drone_bouncing_report,
)
from fabline.harness.drone_report import _world_config


def test_drone_bouncing_report_config_validation() -> None:
    with pytest.raises(ValueError, match="target_velocity"):
        DroneBouncingReportConfig(target_velocity=(0.0, 0.0))
    with pytest.raises(ValueError, match="target x"):
        DroneBouncingReportConfig(target=(100.0, 50.0))
    with pytest.raises(ValueError, match="report_delay"):
        DroneBouncingReportConfig(report_delay=-1)
    with pytest.raises(ValueError, match="max_steps"):
        DroneBouncingReportConfig(max_steps=10, report_delay=10)


def test_bouncing_report_state_has_no_obstacles() -> None:
    cfg = DroneBouncingReportConfig(seeds=(110150,))
    world_config = _world_config(cfg)
    state = _make_state(110150, cfg, world_config)
    assert state.obstacles == ()
    assert state.targets == (cfg.target, cfg.target)
    assert state.target_velocities == (
        cfg.target_velocity,
        cfg.target_velocity,
    )


def test_drone_bouncing_report_smoke() -> None:
    report = run_drone_bouncing_report(
        DroneBouncingReportConfig(seeds=(110150,))
    )
    assert report["task"] == "world.drone.bouncing-report.v1"
    assert report["experiment"] == "0195"
    assert report["targets_hidden_at_reset"] == 1.0
    assert report["gates"]["H1_lead_success"] is True
    assert report["gates"]["H2_stale_fails"] is True
    assert report["gates"]["H5_one_report"] is True
    assert report["gates"]["H7_target_bounces"] is True
    assert report["gates"]["H8_replay_hash"] is True
    assert report["results"]["lead"]["success_rate"] == 1.0
    assert report["results"]["stale"]["success_rate"] == 0.0
    assert report["results"]["naive"]["success_rate"] == 0.0
    assert report["replay"]["state_hash"]
