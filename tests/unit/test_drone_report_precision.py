from __future__ import annotations

import pytest

from fabline.harness.drone_bouncing_report import (
    _make_state,
)
from fabline.harness.drone_report import _world_config
from fabline.harness.drone_report_precision import (
    DroneReportPrecisionConfig,
    _task,
    reporter_observation,
    run_drone_report_precision,
)
from fabline.worlds.drone import DroneWorld


def test_drone_report_precision_config_validation() -> None:
    with pytest.raises(ValueError, match="seeds"):
        DroneReportPrecisionConfig(seeds=())
    with pytest.raises(ValueError, match="train_episodes"):
        DroneReportPrecisionConfig(train_episodes=0)
    with pytest.raises(ValueError, match="model budgets"):
        DroneReportPrecisionConfig(hidden=0)
    with pytest.raises(ValueError, match="speed"):
        DroneReportPrecisionConfig(speed=0.0)
    with pytest.raises(ValueError, match="report_delay"):
        DroneReportPrecisionConfig(report_delay=-1)
    with pytest.raises(ValueError, match="max_steps"):
        DroneReportPrecisionConfig(max_steps=30, report_delay=30)
    with pytest.raises(ValueError, match="report costs"):
        DroneReportPrecisionConfig(cost_state=-1.0)


def test_report_precision_observation_shape() -> None:
    cfg = DroneReportPrecisionConfig(seeds=(110150,))
    task = _task(cfg, 110150)
    world_config = _world_config(task)
    world = DroneWorld(world_config)
    world.state = _make_state(110150, task, world_config)
    observation = reporter_observation(world, task)
    assert observation.shape == (29,)


def test_drone_report_precision_smoke() -> None:
    report = run_drone_report_precision(
        DroneReportPrecisionConfig(
            seeds=(110150, 110151),
            train_episodes=2,
            hidden=8,
            max_iter=20,
        )
    )
    assert report["task"] == "world.drone.report-precision.v1"
    assert report["experiment"] == "0202"
    assert report["rows"]["teacher"] == 2
    assert set(report["results"]) == {
        "oracle",
        "always_state",
        "always_position",
        "learned",
    }
    assert report["gates"]["H7_one_report"] is True
    assert report["gates"]["H9_replay_hash"] is True
    assert report["gates"]["H10_cost"] is True
    assert report["replay"]["state_hash"]
