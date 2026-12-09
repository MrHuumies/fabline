from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_report import (
    DroneReportConfig,
    make_report_state,
    report_observation,
    run_drone_report,
)
from fabline.worlds.drone import DroneConfig, DroneWorld


def test_drone_report_config_validation() -> None:
    with pytest.raises(ValueError, match="n_drones"):
        DroneReportConfig(n_drones=1)
    with pytest.raises(ValueError, match="blind_index"):
        DroneReportConfig(blind_index=2)
    with pytest.raises(ValueError, match="report_range"):
        DroneReportConfig(report_range=0.0)


def test_report_observation_and_state_are_deterministic() -> None:
    cfg = DroneReportConfig()
    world_config = DroneConfig(
        width=cfg.width,
        height=cfg.height,
        n_drones=cfg.n_drones,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        obstacle_count=0,
    )
    first = make_report_state(110150, cfg, world_config)
    second = make_report_state(110150, cfg, world_config)
    assert first.state_hash() == second.state_hash()
    for drone, target in zip(first.drones, first.targets, strict=True):
        assert np.hypot(
            target[0] - drone.x, target[1] - drone.y
        ) > cfg.report_range
    world = DroneWorld(world_config)
    world.state = first
    scout = report_observation(world, cfg, None, 0)
    blind = report_observation(world, cfg, None, 1)
    assert scout.shape == (28,)
    assert blind.shape == (28,)
    assert scout[24] == 1.0
    assert scout[25] == 0.0
    assert blind[24] == 0.0


def test_drone_report_smoke() -> None:
    report = run_drone_report(
        DroneReportConfig(
            seeds=(110150,),
            max_steps=1_200,
        )
    )
    assert report["task"] == "world.drone.scout-report.v1"
    assert report["experiment"] == "0183"
    assert report["targets_hidden_at_reset"] == 1.0
    assert report["gates"]["H4_one_report"] is True
    assert report["gates"]["H6_replay_hash"] is True
    assert report["gates"]["H7_cost"] is True
    assert report["results"]["scout_report"]["success_rate"] == 1.0
    assert report["results"]["scout_no_report"]["success_rate"] == 0.0
