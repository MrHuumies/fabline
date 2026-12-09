from __future__ import annotations

import pytest

from fabline.harness.drone_partial_report import (
    DronePartialReportConfig,
    partial_report_observation,
    run_drone_partial_report,
)
from fabline.harness.drone_report import make_report_state
from fabline.worlds.drone import DroneConfig, DroneWorld


def test_drone_partial_report_config_validation() -> None:
    with pytest.raises(ValueError, match="n_drones"):
        DronePartialReportConfig(n_drones=1)
    with pytest.raises(ValueError, match="search_gain"):
        DronePartialReportConfig(search_gain=0.0)
    with pytest.raises(ValueError, match="seeds"):
        DronePartialReportConfig(seeds=())


def test_partial_report_observation_shape() -> None:
    cfg = DronePartialReportConfig()
    world_config = DroneConfig(
        width=cfg.width,
        height=cfg.height,
        n_drones=cfg.n_drones,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        obstacle_count=0,
    )
    world = DroneWorld(world_config)
    world.state = make_report_state(110150, cfg, world_config)
    observation = partial_report_observation(
        world, cfg, 82.0, cfg.blind_index
    )
    assert observation.shape == (27,)
    assert observation[24] == 0.0
    assert observation[25] == 1.0
    assert observation[26] == pytest.approx(0.82)


def test_drone_partial_report_smoke() -> None:
    report = run_drone_partial_report(
        DronePartialReportConfig(
            seeds=(110150,),
            max_steps=1_500,
        )
    )
    assert report["task"] == "world.drone.partial-report.v1"
    assert report["experiment"] == "0185"
    assert report["targets_hidden_at_reset"] == 1.0
    assert report["gates"]["H4_one_report"] is True
    assert report["gates"]["H6_replay_hash"] is True
    assert report["gates"]["H7_cost"] is True
    assert report["results"]["partial_report"]["success_rate"] == 1.0
    assert report["results"]["no_report"]["success_rate"] == 0.0
