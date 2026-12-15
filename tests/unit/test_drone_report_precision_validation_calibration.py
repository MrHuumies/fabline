from __future__ import annotations

import pytest

from fabline.harness.drone_report_precision_validation_calibration import (
    DroneReportPrecisionValidationConfig,
    _collect_seed_data,
    _pool_decision,
    _probabilities,
    run_drone_report_precision_validation_calibration,
)


def test_validation_calibration_config_validation() -> None:
    with pytest.raises(ValueError, match="seeds must not be empty"):
        DroneReportPrecisionValidationConfig(seeds=())
    with pytest.raises(ValueError, match="validation_seeds"):
        DroneReportPrecisionValidationConfig(validation_seeds=())
    with pytest.raises(ValueError, match="disjoint"):
        DroneReportPrecisionValidationConfig(
            seeds=(120150,), validation_seeds=(120150,)
        )
    with pytest.raises(ValueError, match="starts must not be empty"):
        DroneReportPrecisionValidationConfig(starts=())
    with pytest.raises(ValueError, match="starts must be unique"):
        DroneReportPrecisionValidationConfig(
            starts=(60.0, 60.0)
        )
    with pytest.raises(ValueError, match="starts must be inside"):
        DroneReportPrecisionValidationConfig(starts=(0.0, 60.0))
    with pytest.raises(ValueError, match="target_y"):
        DroneReportPrecisionValidationConfig(target_y=100.0)
    with pytest.raises(ValueError, match="noise_bounds must not"):
        DroneReportPrecisionValidationConfig(noise_bounds=())
    with pytest.raises(ValueError, match="noise_bounds must be non-negative"):
        DroneReportPrecisionValidationConfig(noise_bounds=(-1.0, 1.0))
    with pytest.raises(ValueError, match="smaller than half width"):
        DroneReportPrecisionValidationConfig(
            noise_bounds=(50.0,),
            low_noise_reference=50.0,
            high_noise_references=(50.0,),
        )
    with pytest.raises(ValueError, match="threshold_grid must not"):
        DroneReportPrecisionValidationConfig(threshold_grid=())
    with pytest.raises(ValueError, match="threshold_grid must be in"):
        DroneReportPrecisionValidationConfig(
            threshold_grid=(-0.1,)
        )
    with pytest.raises(ValueError, match="sorted and unique"):
        DroneReportPrecisionValidationConfig(
            threshold_grid=(0.3, 0.2)
        )
    with pytest.raises(ValueError, match="fixed_threshold"):
        DroneReportPrecisionValidationConfig(
            fixed_threshold=0.99
        )
    with pytest.raises(ValueError, match="validation_sizes must not"):
        DroneReportPrecisionValidationConfig(
            validation_sizes=()
        )
    with pytest.raises(ValueError, match="validation_sizes must be positive"):
        DroneReportPrecisionValidationConfig(
            validation_sizes=(0,), small_validation_size=0,
            large_validation_size=0,
        )
    with pytest.raises(ValueError, match="sorted and unique"):
        DroneReportPrecisionValidationConfig(
            validation_sizes=(64, 16)
        )
    with pytest.raises(ValueError, match="must not exceed"):
        DroneReportPrecisionValidationConfig(
            validation_seeds=(32000, 32001),
            validation_sizes=(16,),
            small_validation_size=16,
            large_validation_size=16,
        )
    with pytest.raises(ValueError, match="small_validation_size"):
        DroneReportPrecisionValidationConfig(
            small_validation_size=32
        )
    with pytest.raises(ValueError, match="large_validation_size"):
        DroneReportPrecisionValidationConfig(
            large_validation_size=32
        )
    with pytest.raises(ValueError, match="selection_modes must not"):
        DroneReportPrecisionValidationConfig(selection_modes=())
    with pytest.raises(ValueError, match="selection_modes must be"):
        DroneReportPrecisionValidationConfig(
            selection_modes=("bogus",)
        )
    with pytest.raises(ValueError, match="selection_modes must be unique"):
        DroneReportPrecisionValidationConfig(
            selection_modes=("grid", "grid")
        )
    with pytest.raises(ValueError, match="low_noise_reference"):
        DroneReportPrecisionValidationConfig(
            low_noise_reference=4.0
        )
    with pytest.raises(ValueError, match="high_noise_references"):
        DroneReportPrecisionValidationConfig(
            high_noise_references=(4.0,)
        )
    with pytest.raises(ValueError, match="train_episodes"):
        DroneReportPrecisionValidationConfig(
            train_episodes=0
        )
    with pytest.raises(ValueError, match="model budgets"):
        DroneReportPrecisionValidationConfig(hidden=0)
    with pytest.raises(ValueError, match="speed"):
        DroneReportPrecisionValidationConfig(speed=0.0)
    with pytest.raises(ValueError, match="report_delay"):
        DroneReportPrecisionValidationConfig(report_delay=-1)
    with pytest.raises(ValueError, match="max_steps"):
        DroneReportPrecisionValidationConfig(
            max_steps=30, report_delay=30
        )
    with pytest.raises(ValueError, match="report costs"):
        DroneReportPrecisionValidationConfig(cost_state=-1.0)


def test_cached_decision_matches_outcomes() -> None:
    cfg = DroneReportPrecisionValidationConfig(
        seeds=(120150, 120151),
        validation_seeds=(32000, 32001),
        noise_bounds=(0.0,),
        threshold_grid=(0.2,),
        fixed_threshold=0.2,
        validation_sizes=(2,),
        small_validation_size=2,
        large_validation_size=2,
        selection_modes=("grid",),
        low_noise_reference=0.0,
        high_noise_references=(0.0,),
        train_episodes=4,
        hidden=8,
        max_iter=20,
    )
    _, test_data, _ = _collect_seed_data(cfg)
    probabilities = _probabilities(
        test_data,
        _DummyModel(),
        noise_bound=0.0,
        width=cfg.width,
        height=cfg.height,
    )
    pooled = _pool_decision(probabilities, test_data, 0.5)
    expected_score = (
        test_data[0].state_row["score"]
        + test_data[1].position_row["score"]
    ) / 2.0
    assert pooled["mean_score"] == pytest.approx(expected_score)
    assert pooled["state_reports"] == pytest.approx(0.5)
    assert pooled["report_count"] == pytest.approx(1.0)


class _DummyModel:
    def predict_proba(self, features: object) -> object:
        import numpy as np

        values = np.asarray(features)
        probabilities = np.zeros((len(values), 2), dtype=float)
        probabilities[:, 1] = np.asarray([0.9, 0.1])[: len(values)]
        probabilities[:, 0] = 1.0 - probabilities[:, 1]
        return probabilities


def test_drone_report_precision_validation_smoke() -> None:
    report = run_drone_report_precision_validation_calibration(
        DroneReportPrecisionValidationConfig(
            seeds=(120150, 120151, 120152, 120153),
            validation_seeds=(32000, 32001, 32002, 32003),
            noise_bounds=(0.0, 10.0),
            threshold_grid=(0.05, 0.2, 0.3),
            fixed_threshold=0.2,
            validation_sizes=(2, 4),
            small_validation_size=2,
            large_validation_size=4,
            selection_modes=("grid", "full_cutoff"),
            low_noise_reference=0.0,
            high_noise_references=(10.0,),
            train_episodes=4,
            hidden=8,
            max_iter=20,
        )
    )
    assert report["experiment"] == "0206"
    assert report["task"] == "world.drone.noisy-report-precision.v1"
    assert len(report["sweep"]) == 2
    assert len(report["sweep"][0]["selections"]) == 4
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
