from __future__ import annotations

import pytest

from fabline.harness.drone_crossing_swap_range_augmented import (
    DroneCrossingSwapRangeAugmentedConfig,
    run_drone_crossing_swap_range_augmented,
)


def test_range_augmented_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneCrossingSwapRangeAugmentedConfig(eval_seeds=())
    with pytest.raises(ValueError, match="sensor_ranges must not"):
        DroneCrossingSwapRangeAugmentedConfig(sensor_ranges=())
    with pytest.raises(ValueError, match="sensor_ranges must be positive"):
        DroneCrossingSwapRangeAugmentedConfig(sensor_ranges=(0.0,))
    with pytest.raises(ValueError, match="sorted and unique"):
        DroneCrossingSwapRangeAugmentedConfig(
            sensor_ranges=(60.0, 20.0)
        )
    with pytest.raises(ValueError, match="control_sensor_range"):
        DroneCrossingSwapRangeAugmentedConfig(
            control_sensor_range=55.0
        )
    with pytest.raises(ValueError, match="width and height"):
        DroneCrossingSwapRangeAugmentedConfig(width=0.0)
    with pytest.raises(ValueError, match="max_steps"):
        DroneCrossingSwapRangeAugmentedConfig(max_steps=0)
    with pytest.raises(ValueError, match="target_radius"):
        DroneCrossingSwapRangeAugmentedConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="separation_min"):
        DroneCrossingSwapRangeAugmentedConfig(separation_min=0.0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCrossingSwapRangeAugmentedConfig(control_episodes=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCrossingSwapRangeAugmentedConfig(augmented_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneCrossingSwapRangeAugmentedConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneCrossingSwapRangeAugmentedConfig(hidden=0)


def test_range_augmented_smoke() -> None:
    report = run_drone_crossing_swap_range_augmented(
        DroneCrossingSwapRangeAugmentedConfig(
            eval_seeds=(150150, 150151),
            sensor_ranges=(20.0, 60.0),
            control_sensor_range=60.0,
            control_episodes=2,
            augmented_episodes=2,
            dagger_rounds=1,
            hidden=8,
            max_iter=20,
        )
    )
    assert report["experiment"] == "0214"
    assert report["task"] == "world.drone.crossing-swap.v1"
    assert len(report["ranges"]) == 2
    assert set(report["ranges"][0]) == {
        "sensor_range",
        "control_dagger",
        "augmented_bc",
        "augmented_dagger",
    }
    assert report["gates"]["H8_replay_hash"] is True
    assert report["gates"]["H9_cost"] is True
    assert report["replay"]["state_hash"]
