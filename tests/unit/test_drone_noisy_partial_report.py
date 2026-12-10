from __future__ import annotations

import pytest

from fabline.harness.drone_noisy_partial_report import (
    DroneNoisyPartialReportConfig,
    _report_noise,
    noisy_partial_report_observation,
    run_drone_noisy_partial_report,
)
from fabline.harness.drone_report import make_report_state
from fabline.worlds.drone import DroneConfig, DroneWorld


def test_drone_noisy_partial_report_config_validation() -> None:
    with pytest.raises(ValueError, match="report_noise"):
        DroneNoisyPartialReportConfig(report_noise=0.0)
    with pytest.raises(ValueError, match="report_noise"):
        DroneNoisyPartialReportConfig(report_noise=50.0)
    with pytest.raises(ValueError, match="seeds"):
        DroneNoisyPartialReportConfig(seeds=())


def test_report_noise_is_deterministic() -> None:
    assert _report_noise(110150, 1.8) == _report_noise(110150, 1.8)
    assert _report_noise(110150, 1.8) != _report_noise(110151, 1.8)
    assert abs(_report_noise(110150, 1.8)) <= 1.8


def test_noisy_partial_report_observation_shape() -> None:
    cfg = DroneNoisyPartialReportConfig()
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
    observation = noisy_partial_report_observation(
        world, cfg, 82.0, cfg.blind_index
    )
    assert observation.shape == (28,)
    assert observation[24] == 0.0
    assert observation[25] == 1.0
    assert observation[26] == pytest.approx(0.82)
    assert observation[27] == pytest.approx(cfg.report_noise / cfg.width)


def test_drone_noisy_partial_report_smoke() -> None:
    report = run_drone_noisy_partial_report(
        DroneNoisyPartialReportConfig(
            seeds=(110150,),
            max_steps=6_000,
        )
    )
    assert report["task"] == "world.drone.noisy-partial-report.v1"
    assert report["experiment"] == "0187"
    assert report["targets_hidden_at_reset"] == 1.0
    assert report["gates"]["H6_one_report"] is True
    assert report["gates"]["H8_replay_hash"] is True
    assert report["gates"]["H9_cost"] is True
    assert report["results"]["band_noisy"]["success_rate"] == 1.0
    assert report["results"]["no_report"]["success_rate"] == 0.0
