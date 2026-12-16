from __future__ import annotations

import pytest

from fabline.harness.drone_corridor_swap_robustness import (
    CorridorGeometryVariant,
    DroneCorridorSwapRobustnessConfig,
    run_drone_corridor_swap_robustness,
)


def test_corridor_robustness_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneCorridorSwapRobustnessConfig(eval_seeds=())
    with pytest.raises(ValueError, match="width and height"):
        DroneCorridorSwapRobustnessConfig(width=0.0)
    with pytest.raises(ValueError, match="max_steps"):
        DroneCorridorSwapRobustnessConfig(max_steps=0)
    with pytest.raises(ValueError, match="target_radius"):
        DroneCorridorSwapRobustnessConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="collision_radius"):
        DroneCorridorSwapRobustnessConfig(collision_radius=0.0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCorridorSwapRobustnessConfig(train_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneCorridorSwapRobustnessConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneCorridorSwapRobustnessConfig(hidden=0)
    with pytest.raises(ValueError, match="teacher_settle_radius"):
        DroneCorridorSwapRobustnessConfig(
            teacher_settle_radius=0.0
        )
    with pytest.raises(ValueError, match="variants must not"):
        DroneCorridorSwapRobustnessConfig(variants=())
    with pytest.raises(ValueError, match="missing required"):
        DroneCorridorSwapRobustnessConfig(
            variants=(
                CorridorGeometryVariant(
                    name="bogus",
                    lane_y=(40.0, 60.0),
                    left_rear=(8.0, 16.0),
                    left_front=(24.0, 32.0),
                    right_front=(68.0, 76.0),
                    right_rear=(84.0, 92.0),
                ),
            )
        )


def test_corridor_robustness_smoke() -> None:
    report = run_drone_corridor_swap_robustness(
        DroneCorridorSwapRobustnessConfig(
            eval_seeds=(290150, 290151),
            train_episodes=1,
            dagger_rounds=0,
            dagger_episodes=1,
            hidden=8,
            max_iter=10,
            max_steps=600,
        )
    )
    assert report["experiment"] == "0222"
    assert report["task"] == "world.drone.corridor-swap.v1"
    assert len(report["variants"]) == 6
    assert set(report["variants"][0]["results"]) == {
        "independent",
        "teacher",
        "local_bc",
        "local_dagger",
    }
    assert report["gates"]["H8_replay_hash"] is True
    assert report["gates"]["H9_cost"] is True
    assert report["replay"]["state_hash"]
