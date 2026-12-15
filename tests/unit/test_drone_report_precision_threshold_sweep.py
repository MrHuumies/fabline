from __future__ import annotations

import pytest

from fabline.harness.drone_report_precision_threshold_sweep import (
    DroneReportPrecisionThresholdSweepConfig,
    run_drone_report_precision_threshold_sweep,
)


def test_threshold_sweep_config_validation() -> None:
    with pytest.raises(ValueError, match="seeds"):
        DroneReportPrecisionThresholdSweepConfig(seeds=())
    with pytest.raises(ValueError, match="validation_seeds"):
        DroneReportPrecisionThresholdSweepConfig(
            validation_seeds=()
        )
    with pytest.raises(ValueError, match="starts must not be empty"):
        DroneReportPrecisionThresholdSweepConfig(starts=())
    with pytest.raises(ValueError, match="starts must be unique"):
        DroneReportPrecisionThresholdSweepConfig(
            starts=(60.0, 60.0)
        )
    with pytest.raises(ValueError, match="starts must be inside"):
        DroneReportPrecisionThresholdSweepConfig(starts=(0.0, 60.0))
    with pytest.raises(ValueError, match="target_y"):
        DroneReportPrecisionThresholdSweepConfig(target_y=100.0)
    with pytest.raises(ValueError, match="noise_bounds must not"):
        DroneReportPrecisionThresholdSweepConfig(noise_bounds=())
    with pytest.raises(ValueError, match="noise_bounds must be non-negative"):
        DroneReportPrecisionThresholdSweepConfig(noise_bounds=(-1.0, 1.0))
    with pytest.raises(ValueError, match="smaller than half width"):
        DroneReportPrecisionThresholdSweepConfig(
            noise_bounds=(50.0,),
            low_noise_reference=50.0,
            boundary_high_noise=50.0,
            calibration_low_noise=(50.0,),
            calibration_high_noise=(50.0,),
        )
    with pytest.raises(ValueError, match="thresholds must not"):
        DroneReportPrecisionThresholdSweepConfig(thresholds=())
    with pytest.raises(ValueError, match="thresholds must be in"):
        DroneReportPrecisionThresholdSweepConfig(thresholds=(-0.1,))
    with pytest.raises(ValueError, match="sorted and unique"):
        DroneReportPrecisionThresholdSweepConfig(
            thresholds=(0.3, 0.2)
        )
    with pytest.raises(ValueError, match="fixed_threshold"):
        DroneReportPrecisionThresholdSweepConfig(
            fixed_threshold=0.99
        )
    with pytest.raises(ValueError, match="low_noise_threshold"):
        DroneReportPrecisionThresholdSweepConfig(
            low_noise_threshold=0.99
        )
    with pytest.raises(ValueError, match="high_noise_threshold"):
        DroneReportPrecisionThresholdSweepConfig(
            high_noise_threshold=0.99
        )
    with pytest.raises(ValueError, match="low_noise_reference"):
        DroneReportPrecisionThresholdSweepConfig(
            low_noise_reference=4.0
        )
    with pytest.raises(ValueError, match="boundary_high_noise"):
        DroneReportPrecisionThresholdSweepConfig(
            boundary_high_noise=4.0
        )
    with pytest.raises(ValueError, match="calibration_low_noise"):
        DroneReportPrecisionThresholdSweepConfig(
            calibration_low_noise=()
        )
    with pytest.raises(ValueError, match="calibration_high_noise"):
        DroneReportPrecisionThresholdSweepConfig(
            calibration_high_noise=(4.0,)
        )
    with pytest.raises(ValueError, match="train_episodes"):
        DroneReportPrecisionThresholdSweepConfig(train_episodes=0)
    with pytest.raises(ValueError, match="model budgets"):
        DroneReportPrecisionThresholdSweepConfig(hidden=0)
    with pytest.raises(ValueError, match="speed"):
        DroneReportPrecisionThresholdSweepConfig(speed=0.0)
    with pytest.raises(ValueError, match="report_delay"):
        DroneReportPrecisionThresholdSweepConfig(report_delay=-1)
    with pytest.raises(ValueError, match="max_steps"):
        DroneReportPrecisionThresholdSweepConfig(
            max_steps=30, report_delay=30
        )
    with pytest.raises(ValueError, match="report costs"):
        DroneReportPrecisionThresholdSweepConfig(cost_state=-1.0)


def test_drone_report_precision_threshold_sweep_smoke() -> None:
    report = run_drone_report_precision_threshold_sweep(
        DroneReportPrecisionThresholdSweepConfig(
            seeds=(110150, 110151, 110152, 110153),
            validation_seeds=(32000, 32001, 32002, 32003),
            noise_bounds=(0.0, 10.0),
            thresholds=(0.05, 0.20, 0.30),
            fixed_threshold=0.20,
            low_noise_threshold=0.30,
            high_noise_threshold=0.05,
            low_noise_reference=0.0,
            boundary_high_noise=10.0,
            calibration_low_noise=(10.0,),
            calibration_high_noise=(10.0,),
            train_episodes=4,
            hidden=8,
            max_iter=20,
        )
    )
    assert report["experiment"] == "0205"
    assert report["task"] == "world.drone.noisy-report-precision.v1"
    assert len(report["sweep"]) == 2
    assert len(report["sweep"][0]["thresholds"]) == 3
    assert report["rows"]["teacher"] == 4
    assert set(report["baselines"]) == {
        "oracle",
        "always_state",
        "always_position",
    }
    assert report["targets_hidden_at_reset"] == 1.0
    assert report["gates"]["H9_one_report"] is True
    assert report["gates"]["H11_replay_hash"] is True
    assert report["gates"]["H12_cost"] is True
    assert report["replay"]["state_hash"]
