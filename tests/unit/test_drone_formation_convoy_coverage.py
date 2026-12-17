from __future__ import annotations

import pytest

from fabline.harness.drone_formation_convoy_coverage import (
    HELDOUT_VARIANTS,
    TRAIN_VARIANTS,
    DroneFormationConvoyCoverageConfig,
    run_drone_formation_convoy_coverage,
)
from fabline.harness.drone_formation_convoy_robustness import (
    FormationGeometryVariant,
)


def test_formation_coverage_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneFormationConvoyCoverageConfig(eval_seeds=())
    with pytest.raises(ValueError, match="width and height"):
        DroneFormationConvoyCoverageConfig(width=0.0)
    with pytest.raises(ValueError, match="max_steps"):
        DroneFormationConvoyCoverageConfig(max_steps=0)
    with pytest.raises(ValueError, match="target_radius"):
        DroneFormationConvoyCoverageConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="collision_radius"):
        DroneFormationConvoyCoverageConfig(
            collision_radius=0.0
        )
    with pytest.raises(ValueError, match="sensor_range"):
        DroneFormationConvoyCoverageConfig(sensor_range=0.0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneFormationConvoyCoverageConfig(control_episodes=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneFormationConvoyCoverageConfig(
            coverage_episodes=0
        )
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneFormationConvoyCoverageConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneFormationConvoyCoverageConfig(hidden=0)
    with pytest.raises(ValueError, match="train_variants"):
        DroneFormationConvoyCoverageConfig(train_variants=())
    with pytest.raises(ValueError, match="heldout_variants"):
        DroneFormationConvoyCoverageConfig(
            heldout_variants=()
        )
    with pytest.raises(ValueError, match="disjoint"):
        DroneFormationConvoyCoverageConfig(
            heldout_variants=(TRAIN_VARIANTS[0],)
        )
    with pytest.raises(ValueError, match="variant names"):
        DroneFormationConvoyCoverageConfig(
            heldout_variants=(
                HELDOUT_VARIANTS[0],
                HELDOUT_VARIANTS[0],
            )
        )
    with pytest.raises(ValueError, match="missing required"):
        DroneFormationConvoyCoverageConfig(
            train_variants=(TRAIN_VARIANTS[0],),
            heldout_variants=HELDOUT_VARIANTS,
        )
    bad = FormationGeometryVariant(
        name="low_lane",
        lane_y=(80.0, 20.0),
        start_center_x=24.0,
        target_center_x=76.0,
        formation_radius_range=(7.0, 9.0),
    )
    with pytest.raises(ValueError, match="lane_y"):
        DroneFormationConvoyCoverageConfig(
            train_variants=(*TRAIN_VARIANTS, bad)
        )


def test_formation_coverage_smoke() -> None:
    report = run_drone_formation_convoy_coverage(
        DroneFormationConvoyCoverageConfig(
            eval_seeds=(400150, 400151),
            control_episodes=1,
            coverage_episodes=2,
            dagger_rounds=0,
            hidden=8,
            max_iter=10,
            max_steps=600,
            rotation_steps=300,
        )
    )
    assert report["experiment"] == "0227"
    assert report["task"] == "world.drone.formation-convoy.v1"
    assert len(report["variants"]) == 7
    assert report["rows"]["train_variants"] == 4
    assert report["rows"]["heldout_variants"] == 3
    assert set(report["variants"][0]["results"]) == {
        "independent",
        "teacher",
        "control_dagger",
        "coverage_bc",
        "coverage_dagger",
    }
    assert report["gates"]["H9_replay_hash"] is True
    assert report["gates"]["H10_cost"] is True
    assert report["replay"]["state_hash"]
