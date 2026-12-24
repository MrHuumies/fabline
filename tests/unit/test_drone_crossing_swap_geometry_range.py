from __future__ import annotations

import pytest

from fabline.harness.drone_crossing_swap_geometry_range import (
    DroneCrossingSwapGeometryRangeConfig,
    run_drone_crossing_swap_geometry_range,
)
from fabline.harness.drone_crossing_swap_robustness import (
    DEFAULT_VARIANTS,
)


def test_crossing_geometry_range_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneCrossingSwapGeometryRangeConfig(
            eval_seeds=()
        )
    with pytest.raises(
        ValueError, match="geometry_variants"
    ):
        DroneCrossingSwapGeometryRangeConfig(
            geometry_variants=()
        )
    with pytest.raises(ValueError, match="unique"):
        DroneCrossingSwapGeometryRangeConfig(
            geometry_variants=(
                DEFAULT_VARIANTS[0],
                DEFAULT_VARIANTS[0],
            )
        )
    with pytest.raises(
        ValueError, match="missing required"
    ):
        DroneCrossingSwapGeometryRangeConfig(
            geometry_variants=DEFAULT_VARIANTS[1:]
        )
    with pytest.raises(ValueError, match="sensor_ranges"):
        DroneCrossingSwapGeometryRangeConfig(
            sensor_ranges=()
        )
    with pytest.raises(
        ValueError, match="sensor_ranges must be positive"
    ):
        DroneCrossingSwapGeometryRangeConfig(
            sensor_ranges=(0.0, 20.0)
        )
    with pytest.raises(
        ValueError, match="sorted and unique"
    ):
        DroneCrossingSwapGeometryRangeConfig(
            sensor_ranges=(60.0, 20.0)
        )
    with pytest.raises(
        ValueError, match="eval_sensor_ranges"
    ):
        DroneCrossingSwapGeometryRangeConfig(
            eval_sensor_ranges=()
        )
    with pytest.raises(
        ValueError, match="must be in sensor_ranges"
    ):
        DroneCrossingSwapGeometryRangeConfig(
            eval_sensor_ranges=(30.0,)
        )
    with pytest.raises(
        ValueError,
        match="control_sensor_range must be in",
    ):
        DroneCrossingSwapGeometryRangeConfig(
            eval_sensor_ranges=(20.0, 100.0)
        )
    with pytest.raises(
        ValueError, match="width and height"
    ):
        DroneCrossingSwapGeometryRangeConfig(
            width=0.0
        )
    with pytest.raises(ValueError, match="max_steps"):
        DroneCrossingSwapGeometryRangeConfig(
            max_steps=0
        )
    with pytest.raises(ValueError, match="target_radius"):
        DroneCrossingSwapGeometryRangeConfig(
            target_radius=0.0
        )
    with pytest.raises(ValueError, match="separation_min"):
        DroneCrossingSwapGeometryRangeConfig(
            separation_min=0.0
        )
    with pytest.raises(
        ValueError, match="episode budgets"
    ):
        DroneCrossingSwapGeometryRangeConfig(
            control_episodes=0
        )
    with pytest.raises(
        ValueError, match="episode budgets"
    ):
        DroneCrossingSwapGeometryRangeConfig(
            augmented_episodes=0
        )
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneCrossingSwapGeometryRangeConfig(
            dagger_rounds=-1
        )
    with pytest.raises(ValueError, match="model budgets"):
        DroneCrossingSwapGeometryRangeConfig(hidden=0)


def test_crossing_geometry_range_smoke() -> None:
    report = run_drone_crossing_swap_geometry_range(
        DroneCrossingSwapGeometryRangeConfig(
            eval_seeds=(850150, 850151),
            sensor_ranges=(20.0, 60.0),
            eval_sensor_ranges=(60.0,),
            control_episodes=1,
            augmented_episodes=2,
            dagger_rounds=0,
            hidden=8,
            max_iter=10,
            max_steps=300,
        )
    )
    assert report["experiment"] == "0247"
    assert report["task"] == (
        "world.drone.crossing-swap.v1"
    )
    assert len(report["combos"]) == 6
    assert report["rows"]["combos"] == 6
    assert set(report["combos"][0]["results"]) == {
        "control_dagger",
        "augmented_bc",
        "augmented_dagger",
    }
    assert report["gates"]["H9_replay_hash"] is True
    assert report["gates"]["H10_cost"] is True
    assert report["replay"]["state_hash"]
