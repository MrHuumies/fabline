from __future__ import annotations

import pytest

from fabline.harness.drone_crossing_swap_local_robustness import (
    DroneCrossingSwapLocalRobustnessConfig,
    run_drone_crossing_swap_local_robustness,
)
from fabline.harness.drone_crossing_swap_robustness import (
    DEFAULT_VARIANTS,
    CrossingGeometryVariant,
)


def test_local_robustness_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneCrossingSwapLocalRobustnessConfig(eval_seeds=())
    with pytest.raises(ValueError, match="width and height"):
        DroneCrossingSwapLocalRobustnessConfig(width=0.0)
    with pytest.raises(ValueError, match="max_steps"):
        DroneCrossingSwapLocalRobustnessConfig(max_steps=0)
    with pytest.raises(ValueError, match="target_radius"):
        DroneCrossingSwapLocalRobustnessConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="separation_min"):
        DroneCrossingSwapLocalRobustnessConfig(separation_min=0.0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCrossingSwapLocalRobustnessConfig(train_episodes=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCrossingSwapLocalRobustnessConfig(dagger_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneCrossingSwapLocalRobustnessConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneCrossingSwapLocalRobustnessConfig(hidden=0)
    with pytest.raises(ValueError, match="sensor_range"):
        DroneCrossingSwapLocalRobustnessConfig(sensor_range=0.0)
    with pytest.raises(ValueError, match="variants must not be empty"):
        DroneCrossingSwapLocalRobustnessConfig(variants=())
    with pytest.raises(ValueError, match="variant names"):
        DroneCrossingSwapLocalRobustnessConfig(
            variants=(DEFAULT_VARIANTS[0], DEFAULT_VARIANTS[0])
        )
    with pytest.raises(ValueError, match="missing required"):
        DroneCrossingSwapLocalRobustnessConfig(
            variants=(DEFAULT_VARIANTS[0],)
        )
    bad = CrossingGeometryVariant(
        name="default",
        lane_y=(80.0, 20.0),
        start_x_left=(10.0, 25.0),
        start_x_right=(75.0, 90.0),
    )
    with pytest.raises(ValueError, match="lane_y"):
        DroneCrossingSwapLocalRobustnessConfig(
            variants=(bad, *DEFAULT_VARIANTS[1:])
        )


def test_local_robustness_smoke() -> None:
    report = run_drone_crossing_swap_local_robustness(
        DroneCrossingSwapLocalRobustnessConfig(
            eval_seeds=(130150, 130151),
            train_episodes=2,
            dagger_rounds=1,
            dagger_episodes=2,
            hidden=8,
            max_iter=20,
        )
    )
    assert report["experiment"] == "0212"
    assert report["task"] == "world.drone.crossing-swap.v1"
    assert len(report["variants"]) == len(DEFAULT_VARIANTS)
    assert set(report["variants"][0]["results"]) == {
        "independent",
        "teacher",
        "central_dagger",
        "local_bc",
        "local_dagger",
    }
    assert report["gates"]["H9_replay_hash"] is True
    assert report["gates"]["H10_cost"] is True
    assert report["replay"]["state_hash"]
