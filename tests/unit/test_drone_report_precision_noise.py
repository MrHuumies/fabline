from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_bouncing_report import _make_state
from fabline.harness.drone_report import _world_config
from fabline.harness.drone_report_precision_noise import (
    DroneReportPrecisionNoiseConfig,
    _observation_noise,
    _task,
    reporter_observation,
    run_drone_report_precision_noise,
)
from fabline.worlds.drone import DroneWorld


def test_drone_report_precision_noise_config_validation() -> None:
    with pytest.raises(ValueError, match="seeds"):
        DroneReportPrecisionNoiseConfig(seeds=())
    with pytest.raises(ValueError, match="starts must not be empty"):
        DroneReportPrecisionNoiseConfig(starts=())
    with pytest.raises(ValueError, match="starts must be unique"):
        DroneReportPrecisionNoiseConfig(starts=(60.0, 60.0))
    with pytest.raises(ValueError, match="starts must be inside"):
        DroneReportPrecisionNoiseConfig(starts=(0.0, 60.0))
    with pytest.raises(ValueError, match="target_y"):
        DroneReportPrecisionNoiseConfig(target_y=100.0)
    with pytest.raises(ValueError, match="train_episodes"):
        DroneReportPrecisionNoiseConfig(train_episodes=0)
    with pytest.raises(ValueError, match="model budgets"):
        DroneReportPrecisionNoiseConfig(hidden=0)
    with pytest.raises(ValueError, match="speed"):
        DroneReportPrecisionNoiseConfig(speed=0.0)
    with pytest.raises(ValueError, match="report_delay"):
        DroneReportPrecisionNoiseConfig(report_delay=-1)
    with pytest.raises(ValueError, match="max_steps"):
        DroneReportPrecisionNoiseConfig(max_steps=30, report_delay=30)
    with pytest.raises(ValueError, match="noise_bound"):
        DroneReportPrecisionNoiseConfig(noise_bound=0.0)
    with pytest.raises(ValueError, match="threshold"):
        DroneReportPrecisionNoiseConfig(threshold=1.5)
    with pytest.raises(ValueError, match="report costs"):
        DroneReportPrecisionNoiseConfig(cost_state=-1.0)


def test_report_precision_noise_observation_shape_and_noise() -> None:
    cfg = DroneReportPrecisionNoiseConfig(seeds=(110150,))
    task = _task(cfg, 110150)
    world_config = _world_config(task)
    world = DroneWorld(world_config)
    world.state = _make_state(110150, task, world_config)
    observation = reporter_observation(
        world,
        task,
        seed=110150,
        noise_bound=cfg.noise_bound,
    )
    assert observation.shape == (25,)
    noise = _observation_noise(110150, cfg.noise_bound)
    assert np.all(np.abs(noise) <= cfg.noise_bound)
    assert np.array_equal(
        noise, _observation_noise(110150, cfg.noise_bound)
    )
    assert not np.array_equal(
        noise, _observation_noise(110151, cfg.noise_bound)
    )


def test_drone_report_precision_noise_smoke() -> None:
    report = run_drone_report_precision_noise(
        DroneReportPrecisionNoiseConfig(
            seeds=(110150, 110151, 110152, 110153),
            train_episodes=4,
            hidden=8,
            max_iter=20,
        )
    )
    assert report["task"] == "world.drone.noisy-report-precision.v1"
    assert report["experiment"] == "0203"
    assert report["rows"]["teacher"] == 4
    assert report["rows"]["state_labels"] == 2
    assert report["rows"]["position_labels"] == 2
    assert set(report["results"]) == {
        "oracle",
        "always_state",
        "always_position",
        "learned",
    }
    assert report["targets_hidden_at_reset"] == 1.0
    assert report["gates"]["H7_one_report"] is True
    assert report["gates"]["H9_replay_hash"] is True
    assert report["gates"]["H10_cost"] is True
    assert report["replay"]["state_hash"]
