from __future__ import annotations

import pytest

from fabline.harness.drone_moving_formation_flight_log_coverage import (
    BASE_VARIANTS,
    EXTRAPOLATION_TRAIN_VARIANTS,
    HELDOUT_VARIANTS,
    DroneMovingFormationFlightLogCoverageConfig,
    run_drone_moving_formation_flight_log_coverage,
)


def test_moving_flight_log_coverage_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneMovingFormationFlightLogCoverageConfig(
            eval_seeds=()
        )
    with pytest.raises(ValueError, match="base_variants"):
        DroneMovingFormationFlightLogCoverageConfig(
            base_variants=()
        )
    with pytest.raises(
        ValueError, match="extrapolation_variants"
    ):
        DroneMovingFormationFlightLogCoverageConfig(
            extrapolation_variants=()
        )
    with pytest.raises(ValueError, match="heldout_variants"):
        DroneMovingFormationFlightLogCoverageConfig(
            heldout_variants=()
        )
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationFlightLogCoverageConfig(
            clean_episodes=0
        )
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationFlightLogCoverageConfig(
            matched_clean_episodes=0
        )
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationFlightLogCoverageConfig(
            recovery_episodes=0
        )
    with pytest.raises(
        ValueError, match="perturbation_levels"
    ):
        DroneMovingFormationFlightLogCoverageConfig(
            perturbation_levels=()
        )
    with pytest.raises(
        ValueError, match="perturbation_levels.*non-negative"
    ):
        DroneMovingFormationFlightLogCoverageConfig(
            perturbation_levels=(-0.1,)
        )
    with pytest.raises(ValueError, match="model budgets"):
        DroneMovingFormationFlightLogCoverageConfig(
            hidden=0
        )
    with pytest.raises(ValueError, match="model budgets"):
        DroneMovingFormationFlightLogCoverageConfig(
            max_iter=0
        )
    with pytest.raises(ValueError, match="sensor_range"):
        DroneMovingFormationFlightLogCoverageConfig(
            sensor_range=0.0
        )
    with pytest.raises(ValueError, match="disjoint"):
        DroneMovingFormationFlightLogCoverageConfig(
            heldout_variants=(BASE_VARIANTS[0],)
        )
    with pytest.raises(ValueError, match="variant names"):
        DroneMovingFormationFlightLogCoverageConfig(
            heldout_variants=(
                HELDOUT_VARIANTS[0],
                HELDOUT_VARIANTS[0],
            )
        )
    with pytest.raises(
        ValueError, match="missing required variants"
    ):
        DroneMovingFormationFlightLogCoverageConfig(
            base_variants=BASE_VARIANTS[1:],
            extrapolation_variants=(
                EXTRAPOLATION_TRAIN_VARIANTS
            ),
            heldout_variants=HELDOUT_VARIANTS,
        )


def test_moving_flight_log_coverage_smoke() -> None:
    report = run_drone_moving_formation_flight_log_coverage(
        DroneMovingFormationFlightLogCoverageConfig(
            eval_seeds=(750150, 750151),
            heldout_variants=(HELDOUT_VARIANTS[0],),
            clean_episodes=1,
            matched_clean_episodes=2,
            recovery_episodes=2,
            perturbation_levels=(0.0, 0.5),
            hidden=8,
            max_iter=10,
            max_steps=600,
            rotation_steps=300,
        )
    )
    assert report["experiment"] == "0244"
    assert report["task"] == (
        "world.drone.moving-formation.v1"
    )
    assert report["collection"]["student_queries"] == 0
    assert len(report["variants"]) == 6
    assert report["rows"]["variants"] == 6
    assert set(report["variants"][0]["results"]) == {
        "independent",
        "teacher",
        "clean_log_bc",
        "clean_matched_bc",
        "recovery_log_bc",
    }
    assert report["gates"]["H9_replay_hash"] is True
    assert report["gates"]["H10_cost"] is True
    assert report["replay"]["state_hash"]
