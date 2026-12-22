from __future__ import annotations

import pytest

from fabline.harness.drone_moving_formation_velocity_coverage import (
    BASE_VARIANTS,
    EXTRAPOLATION_TRAIN_VARIANTS,
    HELDOUT_VARIANTS,
    DroneMovingFormationVelocityCoverageConfig,
    run_drone_moving_formation_velocity_coverage,
)


def test_moving_velocity_coverage_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneMovingFormationVelocityCoverageConfig(
            eval_seeds=()
        )
    with pytest.raises(ValueError, match="base_variants"):
        DroneMovingFormationVelocityCoverageConfig(
            base_variants=()
        )
    with pytest.raises(ValueError, match="extrapolation_variants"):
        DroneMovingFormationVelocityCoverageConfig(
            extrapolation_variants=()
        )
    with pytest.raises(ValueError, match="heldout_variants"):
        DroneMovingFormationVelocityCoverageConfig(
            heldout_variants=()
        )
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationVelocityCoverageConfig(
            control_episodes=0
        )
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationVelocityCoverageConfig(
            coverage_episodes=0
        )
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneMovingFormationVelocityCoverageConfig(
            dagger_rounds=-1
        )
    with pytest.raises(ValueError, match="model budgets"):
        DroneMovingFormationVelocityCoverageConfig(
            hidden=0
        )
    with pytest.raises(ValueError, match="sensor_range"):
        DroneMovingFormationVelocityCoverageConfig(
            sensor_range=0.0
        )
    with pytest.raises(ValueError, match="variant names"):
        DroneMovingFormationVelocityCoverageConfig(
            heldout_variants=(
                HELDOUT_VARIANTS[0],
                HELDOUT_VARIANTS[0],
            )
        )
    with pytest.raises(ValueError, match="missing required"):
        DroneMovingFormationVelocityCoverageConfig(
            base_variants=BASE_VARIANTS[1:],
            extrapolation_variants=(
                EXTRAPOLATION_TRAIN_VARIANTS
            ),
            heldout_variants=HELDOUT_VARIANTS,
        )
    with pytest.raises(ValueError, match="disjoint"):
        DroneMovingFormationVelocityCoverageConfig(
            heldout_variants=(BASE_VARIANTS[0],)
        )


def test_moving_velocity_coverage_smoke() -> None:
    report = run_drone_moving_formation_velocity_coverage(
        DroneMovingFormationVelocityCoverageConfig(
            eval_seeds=(670150, 670151),
            control_episodes=1,
            coverage_episodes=2,
            dagger_rounds=0,
            hidden=8,
            max_iter=10,
            max_steps=600,
            rotation_steps=300,
        )
    )
    assert report["experiment"] == "0240"
    assert report["task"] == "world.drone.moving-formation.v1"
    assert len(report["variants"]) == 9
    assert report["rows"]["variants"] == 9
    assert set(report["variants"][0]["results"]) == {
        "independent",
        "teacher",
        "control_dagger",
        "coverage_bc",
        "coverage_dagger",
    }
    assert report["gates"]["H11_replay_hash"] is True
    assert report["gates"]["H12_cost"] is True
    assert report["replay"]["state_hash"]
