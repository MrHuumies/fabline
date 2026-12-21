from __future__ import annotations

import pytest

from fabline.harness.drone_moving_formation_wind import (
    DEFAULT_VARIANTS,
    HELDOUT_VARIANTS,
    TRAIN_VARIANTS,
    DroneMovingFormationWindConfig,
    MovingFormationWindVariant,
    run_drone_moving_formation_wind,
)


def test_moving_formation_wind_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneMovingFormationWindConfig(eval_seeds=())
    with pytest.raises(ValueError, match="variants must not"):
        DroneMovingFormationWindConfig(variants=())
    with pytest.raises(ValueError, match="train_variants"):
        DroneMovingFormationWindConfig(train_variants=())
    with pytest.raises(ValueError, match="heldout_variants"):
        DroneMovingFormationWindConfig(
            heldout_variants=()
        )
    with pytest.raises(ValueError, match="variant names"):
        DroneMovingFormationWindConfig(
            variants=(DEFAULT_VARIANTS[0], DEFAULT_VARIANTS[0])
        )
    with pytest.raises(ValueError, match="disjoint"):
        DroneMovingFormationWindConfig(
            heldout_variants=(TRAIN_VARIANTS[0],)
        )
    with pytest.raises(ValueError, match="train/heldout"):
        DroneMovingFormationWindConfig(
            variants=DEFAULT_VARIANTS[:-1]
        )
    with pytest.raises(ValueError, match="missing required"):
        DroneMovingFormationWindConfig(
            variants=DEFAULT_VARIANTS[:-1],
            train_variants=TRAIN_VARIANTS,
            heldout_variants=HELDOUT_VARIANTS[:-1],
        )
    bad = MovingFormationWindVariant(
        name="bad_wind",
        wind=(float("nan"), 0.0),
    )
    with pytest.raises(ValueError, match="finite"):
        DroneMovingFormationWindConfig(
            variants=(*DEFAULT_VARIANTS, bad)
        )
    with pytest.raises(ValueError, match="width and height"):
        DroneMovingFormationWindConfig(width=0.0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationWindConfig(control_episodes=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationWindConfig(wind_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneMovingFormationWindConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneMovingFormationWindConfig(hidden=0)
    with pytest.raises(ValueError, match="sensor_range"):
        DroneMovingFormationWindConfig(sensor_range=0.0)


def test_moving_formation_wind_smoke() -> None:
    report = run_drone_moving_formation_wind(
        DroneMovingFormationWindConfig(
            eval_seeds=(630150, 630151),
            control_episodes=1,
            wind_episodes=2,
            dagger_rounds=0,
            hidden=8,
            max_iter=10,
            max_steps=600,
            rotation_steps=300,
        )
    )
    assert report["experiment"] == "0238"
    assert report["task"] == "world.drone.moving-formation.v1"
    assert len(report["variants"]) == 9
    assert len(report["config"]["train_winds"]) == 5
    assert len(report["config"]["heldout_winds"]) == 4
    assert set(report["variants"][0]["results"]) == {
        "independent",
        "teacher",
        "control_dagger",
        "wind_bc",
        "wind_dagger",
    }
    assert report["gates"]["H11_replay_hash"] is True
    assert report["gates"]["H12_cost"] is True
    assert report["replay"]["state_hash"]
