from __future__ import annotations

import pytest

from fabline.harness.drone_moving_formation_noise_coverage import (
    HELDOUT_VARIANTS,
    DroneMovingFormationNoiseCoverageConfig,
    run_drone_moving_formation_noise_coverage,
)
from fabline.harness.drone_moving_formation_robustness import (
    DEFAULT_VARIANTS,
)


def test_moving_noise_coverage_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneMovingFormationNoiseCoverageConfig(
            eval_seeds=()
        )
    with pytest.raises(ValueError, match="train_variants"):
        DroneMovingFormationNoiseCoverageConfig(
            train_variants=()
        )
    with pytest.raises(ValueError, match="heldout_variants"):
        DroneMovingFormationNoiseCoverageConfig(
            heldout_variants=()
        )
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationNoiseCoverageConfig(
            control_episodes=0
        )
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationNoiseCoverageConfig(
            noise_episodes=0
        )
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneMovingFormationNoiseCoverageConfig(
            dagger_rounds=-1
        )
    with pytest.raises(ValueError, match="model budgets"):
        DroneMovingFormationNoiseCoverageConfig(
            hidden=0
        )
    with pytest.raises(ValueError, match="sensor_range"):
        DroneMovingFormationNoiseCoverageConfig(
            sensor_range=0.0
        )
    with pytest.raises(
        ValueError, match="train_noise_levels"
    ):
        DroneMovingFormationNoiseCoverageConfig(
            train_noise_levels=()
        )
    with pytest.raises(
        ValueError, match="eval_noise_levels"
    ):
        DroneMovingFormationNoiseCoverageConfig(
            eval_noise_levels=()
        )
    with pytest.raises(
        ValueError, match="train_noise_levels.*non-negative"
    ):
        DroneMovingFormationNoiseCoverageConfig(
            train_noise_levels=(-0.1,)
        )
    with pytest.raises(
        ValueError, match="eval_noise_levels.*non-negative"
    ):
        DroneMovingFormationNoiseCoverageConfig(
            eval_noise_levels=(0.0, -0.1)
        )
    with pytest.raises(
        ValueError, match="must include 0.0"
    ):
        DroneMovingFormationNoiseCoverageConfig(
            eval_noise_levels=(0.1, 0.2)
        )
    with pytest.raises(
        ValueError, match="positive level"
    ):
        DroneMovingFormationNoiseCoverageConfig(
            eval_noise_levels=(0.0,)
        )
    with pytest.raises(ValueError, match="disjoint"):
        DroneMovingFormationNoiseCoverageConfig(
            heldout_variants=(DEFAULT_VARIANTS[0],)
        )
    with pytest.raises(ValueError, match="variant names"):
        DroneMovingFormationNoiseCoverageConfig(
            heldout_variants=(
                HELDOUT_VARIANTS[0],
                HELDOUT_VARIANTS[0],
            )
        )
    with pytest.raises(
        ValueError, match="missing required default"
    ):
        DroneMovingFormationNoiseCoverageConfig(
            train_variants=tuple(
                variant
                for variant in DEFAULT_VARIANTS
                if variant.name != "default"
            )
        )
    with pytest.raises(
        ValueError, match="missing required variants"
    ):
        DroneMovingFormationNoiseCoverageConfig(
            train_variants=tuple(
                variant
                for variant in DEFAULT_VARIANTS
                if variant.name != "low_lane"
            )
        )


def test_moving_noise_coverage_smoke() -> None:
    report = run_drone_moving_formation_noise_coverage(
        DroneMovingFormationNoiseCoverageConfig(
            eval_seeds=(690150, 690151),
            train_variants=DEFAULT_VARIANTS,
            heldout_variants=(HELDOUT_VARIANTS[0],),
            control_episodes=2,
            noise_episodes=12,
            dagger_rounds=0,
            hidden=8,
            max_iter=10,
            max_steps=600,
            rotation_steps=300,
            train_noise_levels=(0.0, 0.2),
            eval_noise_levels=(0.0, 0.2),
        )
    )
    assert report["experiment"] == "0241"
    assert report["task"] == "world.drone.moving-formation.v1"
    assert len(report["variants"]) == 2
    assert report["rows"]["eval_variants"] == 2
    assert report["rows"]["noise_levels"] == 2
    assert set(
        report["variants"][0]["levels"][0]["results"]
    ) == {"clean_dagger", "noisy_dagger"}
    assert "high_noise_bc" in report["variants"][0]
    assert report["gates"]["H10_replay_hash"] is True
    assert report["gates"]["H11_cost"] is True
    assert report["replay"]["state_hash"]
