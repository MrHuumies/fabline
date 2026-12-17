from __future__ import annotations

import pytest

from fabline.harness.drone_formation_convoy_robustness import (
    DEFAULT_VARIANTS,
    DroneFormationConvoyRobustnessConfig,
    FormationGeometryVariant,
    run_drone_formation_convoy_robustness,
)


def test_formation_robustness_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneFormationConvoyRobustnessConfig(eval_seeds=())
    with pytest.raises(ValueError, match="width and height"):
        DroneFormationConvoyRobustnessConfig(width=0.0)
    with pytest.raises(ValueError, match="max_steps"):
        DroneFormationConvoyRobustnessConfig(max_steps=0)
    with pytest.raises(ValueError, match="target_radius"):
        DroneFormationConvoyRobustnessConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="collision_radius"):
        DroneFormationConvoyRobustnessConfig(
            collision_radius=0.0
        )
    with pytest.raises(ValueError, match="sensor_range"):
        DroneFormationConvoyRobustnessConfig(
            sensor_range=0.0
        )
    with pytest.raises(ValueError, match="episode budgets"):
        DroneFormationConvoyRobustnessConfig(train_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneFormationConvoyRobustnessConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneFormationConvoyRobustnessConfig(hidden=0)
    with pytest.raises(ValueError, match="variants must not"):
        DroneFormationConvoyRobustnessConfig(variants=())
    with pytest.raises(ValueError, match="variant names"):
        DroneFormationConvoyRobustnessConfig(
            variants=(DEFAULT_VARIANTS[0], DEFAULT_VARIANTS[0])
        )
    with pytest.raises(ValueError, match="missing required"):
        DroneFormationConvoyRobustnessConfig(
            variants=(DEFAULT_VARIANTS[0],)
        )
    bad = FormationGeometryVariant(
        name="default",
        lane_y=(80.0, 20.0),
        start_center_x=24.0,
        target_center_x=76.0,
        formation_radius_range=(7.0, 9.0),
    )
    with pytest.raises(ValueError, match="lane_y"):
        DroneFormationConvoyRobustnessConfig(
            variants=(bad, *DEFAULT_VARIANTS[1:])
        )


def test_formation_robustness_smoke() -> None:
    report = run_drone_formation_convoy_robustness(
        DroneFormationConvoyRobustnessConfig(
            eval_seeds=(380150, 380151),
            train_episodes=1,
            dagger_rounds=0,
            dagger_episodes=1,
            hidden=8,
            max_iter=10,
            max_steps=600,
            rotation_steps=300,
        )
    )
    assert report["experiment"] == "0226"
    assert report["task"] == "world.drone.formation-convoy.v1"
    assert len(report["variants"]) == 7
    assert set(report["variants"][0]["results"]) == {
        "independent",
        "teacher",
        "local_bc",
        "local_dagger",
    }
    assert report["gates"]["H9_replay_hash"] is True
    assert report["gates"]["H10_cost"] is True
    assert report["replay"]["state_hash"]
