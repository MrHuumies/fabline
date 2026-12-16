from __future__ import annotations

import pytest

from fabline.harness.drone_corridor_swap_coverage import (
    HELDOUT_VARIANTS,
    DroneCorridorSwapCoverageConfig,
    run_drone_corridor_swap_coverage,
)
from fabline.harness.drone_corridor_swap_robustness import (
    DEFAULT_VARIANTS,
    CorridorGeometryVariant,
)


def test_coverage_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneCorridorSwapCoverageConfig(eval_seeds=())
    with pytest.raises(ValueError, match="width and height"):
        DroneCorridorSwapCoverageConfig(width=0.0)
    with pytest.raises(ValueError, match="max_steps"):
        DroneCorridorSwapCoverageConfig(max_steps=0)
    with pytest.raises(ValueError, match="target_radius"):
        DroneCorridorSwapCoverageConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="collision_radius"):
        DroneCorridorSwapCoverageConfig(collision_radius=0.0)
    with pytest.raises(ValueError, match="sensor_range"):
        DroneCorridorSwapCoverageConfig(sensor_range=0.0)
    with pytest.raises(ValueError, match="teacher_settle_radius"):
        DroneCorridorSwapCoverageConfig(
            teacher_settle_radius=0.0
        )
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCorridorSwapCoverageConfig(control_episodes=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCorridorSwapCoverageConfig(coverage_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneCorridorSwapCoverageConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneCorridorSwapCoverageConfig(hidden=0)
    with pytest.raises(ValueError, match="train_variants"):
        DroneCorridorSwapCoverageConfig(train_variants=())
    with pytest.raises(ValueError, match="heldout_variants"):
        DroneCorridorSwapCoverageConfig(
            heldout_variants=()
        )
    with pytest.raises(ValueError, match="missing required"):
        DroneCorridorSwapCoverageConfig(
            train_variants=(DEFAULT_VARIANTS[0],),
            heldout_variants=(HELDOUT_VARIANTS[0],),
        )
    with pytest.raises(ValueError, match="disjoint"):
        DroneCorridorSwapCoverageConfig(
            heldout_variants=(DEFAULT_VARIANTS[0],)
        )
    with pytest.raises(ValueError, match="variant names"):
        DroneCorridorSwapCoverageConfig(
            heldout_variants=(
                HELDOUT_VARIANTS[0],
                HELDOUT_VARIANTS[0],
            )
        )
    bad = CorridorGeometryVariant(
        name="bad",
        lane_y=(80.0, 20.0),
        left_rear=(8.0, 16.0),
        left_front=(24.0, 32.0),
        right_front=(68.0, 76.0),
        right_rear=(84.0, 92.0),
    )
    with pytest.raises(ValueError, match="lane_y"):
        DroneCorridorSwapCoverageConfig(
            heldout_variants=(bad,)
        )


def test_coverage_smoke() -> None:
    report = run_drone_corridor_swap_coverage(
        DroneCorridorSwapCoverageConfig(
            eval_seeds=(310150, 310151),
            control_episodes=1,
            coverage_episodes=2,
            dagger_rounds=0,
            hidden=8,
            max_iter=10,
            max_steps=600,
        )
    )
    assert report["experiment"] == "0223"
    assert report["task"] == "world.drone.corridor-swap.v1"
    assert len(report["variants"]) == 9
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
