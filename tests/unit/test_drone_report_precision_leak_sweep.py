from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_bouncing_report import _make_state
from fabline.harness.drone_report import _world_config
from fabline.harness.drone_report_precision_leak_sweep import (
    DroneReportPrecisionLeakSweepConfig,
    _observation,
    _task,
    run_drone_report_precision_leak_sweep,
)
from fabline.worlds.drone import DroneWorld


def test_leak_sweep_config_validation() -> None:
    with pytest.raises(ValueError, match="seeds"):
        DroneReportPrecisionLeakSweepConfig(seeds=())
    with pytest.raises(ValueError, match="starts must not be empty"):
        DroneReportPrecisionLeakSweepConfig(starts=())
    with pytest.raises(ValueError, match="starts must be unique"):
        DroneReportPrecisionLeakSweepConfig(
            starts=(60.0, 60.0)
        )
    with pytest.raises(ValueError, match="starts must be inside"):
        DroneReportPrecisionLeakSweepConfig(starts=(0.0, 60.0))
    with pytest.raises(ValueError, match="target_y"):
        DroneReportPrecisionLeakSweepConfig(target_y=100.0)
    with pytest.raises(ValueError, match="noise_bounds must not"):
        DroneReportPrecisionLeakSweepConfig(noise_bounds=())
    with pytest.raises(ValueError, match="noise_bounds must be non-negative"):
        DroneReportPrecisionLeakSweepConfig(noise_bounds=(-1.0, 1.0))
    with pytest.raises(ValueError, match="sorted and unique"):
        DroneReportPrecisionLeakSweepConfig(
            noise_bounds=(1.0, 0.0), leak_audit_noise=1.0
        )
    with pytest.raises(ValueError, match="smaller than half width"):
        DroneReportPrecisionLeakSweepConfig(
            noise_bounds=(50.0,), leak_audit_noise=50.0
        )
    with pytest.raises(ValueError, match="leak_audit_noise"):
        DroneReportPrecisionLeakSweepConfig(leak_audit_noise=4.0)
    with pytest.raises(ValueError, match="low_noise_reference"):
        DroneReportPrecisionLeakSweepConfig(low_noise_reference=4.0)
    with pytest.raises(ValueError, match="train_episodes"):
        DroneReportPrecisionLeakSweepConfig(train_episodes=0)
    with pytest.raises(ValueError, match="model budgets"):
        DroneReportPrecisionLeakSweepConfig(hidden=0)
    with pytest.raises(ValueError, match="speed"):
        DroneReportPrecisionLeakSweepConfig(speed=0.0)
    with pytest.raises(ValueError, match="report_delay"):
        DroneReportPrecisionLeakSweepConfig(report_delay=-1)
    with pytest.raises(ValueError, match="max_steps"):
        DroneReportPrecisionLeakSweepConfig(max_steps=30, report_delay=30)
    with pytest.raises(ValueError, match="threshold"):
        DroneReportPrecisionLeakSweepConfig(threshold=1.5)
    with pytest.raises(ValueError, match="report costs"):
        DroneReportPrecisionLeakSweepConfig(cost_state=-1.0)


def test_leak_sweep_observation_views() -> None:
    cfg = DroneReportPrecisionLeakSweepConfig(seeds=(110150,))
    task = _task(cfg, 110150)
    world_config = _world_config(task)
    world = DroneWorld(world_config)
    world.state = _make_state(110150, task, world_config)
    for view, shape in (
        ("full", 25),
        ("scout_only", 23),
        ("leak_free", 3),
    ):
        observation = _observation(
            view,
            world,
            task,
            seed=110150,
            noise_bound=1.0,
        )
        assert observation.shape == (shape,)
    with pytest.raises(ValueError, match="unknown observation view"):
        _observation(
            "bogus",
            world,
            task,
            seed=110150,
            noise_bound=1.0,
        )
    low = _observation(
        "leak_free",
        world,
        task,
        seed=110150,
        noise_bound=0.0,
    )
    assert np.all(np.isfinite(low))


def test_drone_report_precision_leak_sweep_smoke() -> None:
    report = run_drone_report_precision_leak_sweep(
        DroneReportPrecisionLeakSweepConfig(
            seeds=(110150, 110151, 110152, 110153),
            noise_bounds=(0.0, 1.0, 10.0),
            leak_audit_noise=10.0,
            low_noise_reference=1.0,
            train_episodes=4,
            hidden=8,
            max_iter=20,
        )
    )
    assert report["experiment"] == "0204"
    assert report["task"] == "world.drone.noisy-report-precision.v1"
    assert len(report["sweep"]) == 3
    assert report["rows"]["teacher"] == 4
    assert set(report["baselines"]) == {
        "oracle",
        "always_state",
        "always_position",
    }
    assert set(report["leak_audit"]["learned"]) == {
        "full",
        "scout_only",
        "leak_free",
    }
    assert report["targets_hidden_at_reset"] == 1.0
    assert report["gates"]["H9_one_report"] is True
    assert report["gates"]["H11_replay_hash"] is True
    assert report["gates"]["H12_cost"] is True
    assert report["replay"]["state_hash"]
