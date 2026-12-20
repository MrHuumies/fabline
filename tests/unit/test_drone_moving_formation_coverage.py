from __future__ import annotations

import pytest

from fabline.harness.drone_moving_formation_coverage import (
    HELDOUT_VARIANTS,
    TRAIN_VARIANTS,
    DroneMovingFormationCoverageConfig,
    run_drone_moving_formation_coverage,
)
from fabline.harness.drone_moving_formation_robustness import (
    MovingFormationVariant,
)


def test_moving_formation_coverage_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneMovingFormationCoverageConfig(eval_seeds=())
    with pytest.raises(ValueError, match="width and height"):
        DroneMovingFormationCoverageConfig(width=0.0)
    with pytest.raises(ValueError, match="max_steps"):
        DroneMovingFormationCoverageConfig(max_steps=0)
    with pytest.raises(ValueError, match="target_radius"):
        DroneMovingFormationCoverageConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="collision_radius"):
        DroneMovingFormationCoverageConfig(
            collision_radius=0.0
        )
    with pytest.raises(ValueError, match="sensor_range"):
        DroneMovingFormationCoverageConfig(sensor_range=0.0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationCoverageConfig(control_episodes=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationCoverageConfig(
            coverage_episodes=0
        )
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneMovingFormationCoverageConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneMovingFormationCoverageConfig(hidden=0)
    with pytest.raises(ValueError, match="train_variants"):
        DroneMovingFormationCoverageConfig(train_variants=())
    with pytest.raises(ValueError, match="heldout_variants"):
        DroneMovingFormationCoverageConfig(
            heldout_variants=()
        )
    with pytest.raises(ValueError, match="disjoint"):
        DroneMovingFormationCoverageConfig(
            heldout_variants=(TRAIN_VARIANTS[0],)
        )
    with pytest.raises(ValueError, match="variant names"):
        DroneMovingFormationCoverageConfig(
            heldout_variants=(
                HELDOUT_VARIANTS[0],
                HELDOUT_VARIANTS[0],
            )
        )
    with pytest.raises(ValueError, match="missing required"):
        DroneMovingFormationCoverageConfig(
            train_variants=(TRAIN_VARIANTS[0],),
            heldout_variants=HELDOUT_VARIANTS,
        )
    bad = MovingFormationVariant(
        name="bad_lane",
        lane_y=(80.0, 20.0),
    )
    with pytest.raises(ValueError, match="lane_y"):
        DroneMovingFormationCoverageConfig(
            train_variants=(*TRAIN_VARIANTS, bad)
        )


def test_moving_formation_coverage_smoke() -> None:
    report = run_drone_moving_formation_coverage(
        DroneMovingFormationCoverageConfig(
            eval_seeds=(550150, 550151),
            control_episodes=1,
            coverage_episodes=2,
            dagger_rounds=0,
            hidden=8,
            max_iter=10,
            max_steps=600,
            rotation_steps=300,
        )
    )
    assert report["experiment"] == "0234"
    assert report["task"] == "world.drone.moving-formation.v1"
    assert len(report["variants"]) == 15
    assert report["rows"]["train_variants"] == 11
    assert report["rows"]["heldout_variants"] == 4
    assert set(report["variants"][0]["results"]) == {
        "independent",
        "teacher",
        "control_dagger",
        "coverage_bc",
        "coverage_dagger",
    }
    assert report["gates"]["H12_replay_hash"] is True
    assert report["gates"]["H13_cost"] is True
    assert report["replay"]["state_hash"]
