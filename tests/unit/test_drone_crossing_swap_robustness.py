from __future__ import annotations

import pytest

from fabline.harness.drone_crossing_swap_robustness import (
    DEFAULT_VARIANTS,
    CrossingGeometryVariant,
    DroneCrossingSwapRobustnessConfig,
    run_drone_crossing_swap_robustness,
)


def test_crossing_robustness_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneCrossingSwapRobustnessConfig(eval_seeds=())
    with pytest.raises(ValueError, match="width and height"):
        DroneCrossingSwapRobustnessConfig(width=0.0)
    with pytest.raises(ValueError, match="max_steps"):
        DroneCrossingSwapRobustnessConfig(max_steps=0)
    with pytest.raises(ValueError, match="target_radius"):
        DroneCrossingSwapRobustnessConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="separation_min"):
        DroneCrossingSwapRobustnessConfig(separation_min=0.0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCrossingSwapRobustnessConfig(train_episodes=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCrossingSwapRobustnessConfig(dagger_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneCrossingSwapRobustnessConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneCrossingSwapRobustnessConfig(hidden=0)
    with pytest.raises(ValueError, match="variant names"):
        DroneCrossingSwapRobustnessConfig(
            variants=(DEFAULT_VARIANTS[0], DEFAULT_VARIANTS[0])
        )
    with pytest.raises(ValueError, match="missing required"):
        DroneCrossingSwapRobustnessConfig(
            variants=(DEFAULT_VARIANTS[0],)
        )
    bad_lane = CrossingGeometryVariant(
        name="default",
        lane_y=(80.0, 20.0),
        start_x_left=(10.0, 25.0),
        start_x_right=(75.0, 90.0),
    )
    with pytest.raises(ValueError, match="lane_y"):
        DroneCrossingSwapRobustnessConfig(
            variants=(bad_lane, *DEFAULT_VARIANTS[1:])
        )
    bad_x = CrossingGeometryVariant(
        name="default",
        lane_y=(20.0, 80.0),
        start_x_left=(10.0, 80.0),
        start_x_right=(75.0, 90.0),
    )
    with pytest.raises(ValueError, match="overlap"):
        DroneCrossingSwapRobustnessConfig(
            variants=(bad_x, *DEFAULT_VARIANTS[1:])
        )


def test_crossing_robustness_smoke() -> None:
    report = run_drone_crossing_swap_robustness(
        DroneCrossingSwapRobustnessConfig(
            eval_seeds=(130150, 130151),
            train_episodes=2,
            dagger_rounds=1,
            dagger_episodes=2,
            hidden=8,
            max_iter=20,
        )
    )
    assert report["experiment"] == "0209"
    assert report["task"] == "world.drone.crossing-swap.v1"
    assert len(report["variants"]) == len(DEFAULT_VARIANTS)
    assert report["rows"]["variants"] == len(DEFAULT_VARIANTS)
    assert report["gates"]["H8_replay_hash"] is True
    assert report["gates"]["H9_cost"] is True
    assert report["replay"]["state_hash"]
