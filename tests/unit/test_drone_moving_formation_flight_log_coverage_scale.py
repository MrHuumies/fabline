from __future__ import annotations

import pytest

from fabline.harness.drone_moving_formation_flight_log_coverage import (
    BASE_VARIANTS,
    EXTRAPOLATION_TRAIN_VARIANTS,
    HELDOUT_VARIANTS,
)
from fabline.harness.drone_moving_formation_flight_log_coverage_scale import (
    DroneMovingFormationFlightLogCoverageScaleConfig,
    run_drone_moving_formation_flight_log_coverage_scale,
)


def test_moving_flight_log_coverage_scale_validation() -> None:
    cfg = DroneMovingFormationFlightLogCoverageScaleConfig()
    assert cfg.recovery_episodes == 150
    assert cfg.clean_episodes == 150
    assert cfg.matched_clean_episodes == 220
    assert cfg.eval_seeds[0] == 770150
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationFlightLogCoverageScaleConfig(
            recovery_episodes=0
        )
    with pytest.raises(ValueError, match="base_variants"):
        DroneMovingFormationFlightLogCoverageScaleConfig(
            base_variants=()
        )
    with pytest.raises(
        ValueError, match="extrapolation_variants"
    ):
        DroneMovingFormationFlightLogCoverageScaleConfig(
            extrapolation_variants=()
        )
    with pytest.raises(ValueError, match="heldout_variants"):
        DroneMovingFormationFlightLogCoverageScaleConfig(
            heldout_variants=()
        )
    with pytest.raises(ValueError, match="disjoint"):
        DroneMovingFormationFlightLogCoverageScaleConfig(
            heldout_variants=(BASE_VARIANTS[0],)
        )
    with pytest.raises(
        ValueError, match="missing required variants"
    ):
        DroneMovingFormationFlightLogCoverageScaleConfig(
            base_variants=BASE_VARIANTS[1:],
            extrapolation_variants=(
                EXTRAPOLATION_TRAIN_VARIANTS
            ),
            heldout_variants=HELDOUT_VARIANTS,
        )


def test_moving_flight_log_coverage_scale_smoke() -> None:
    report = (
        run_drone_moving_formation_flight_log_coverage_scale(
            DroneMovingFormationFlightLogCoverageScaleConfig(
                eval_seeds=(770150, 770151),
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
    )
    assert report["experiment"] == "0245"
    assert report["task"] == (
        "world.drone.moving-formation.v1"
    )
    assert len(report["variants"]) == 6
    assert report["collection"]["student_queries"] == 0
    assert report["gates"]["H9_replay_hash"] is True
    assert report["gates"]["H10_cost"] is True
