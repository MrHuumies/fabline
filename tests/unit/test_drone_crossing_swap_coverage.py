from __future__ import annotations

import pytest

from fabline.harness.drone_crossing_swap_coverage import (
    DroneCrossingSwapCoverageConfig,
    run_drone_crossing_swap_coverage,
)
from fabline.harness.drone_crossing_swap_robustness import (
    DEFAULT_VARIANTS,
    CrossingGeometryVariant,
)


def test_coverage_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneCrossingSwapCoverageConfig(eval_seeds=())
    with pytest.raises(ValueError, match="width and height"):
        DroneCrossingSwapCoverageConfig(width=0.0)
    with pytest.raises(ValueError, match="max_steps"):
        DroneCrossingSwapCoverageConfig(max_steps=0)
    with pytest.raises(ValueError, match="target_radius"):
        DroneCrossingSwapCoverageConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="separation_min"):
        DroneCrossingSwapCoverageConfig(separation_min=0.0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCrossingSwapCoverageConfig(control_episodes=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCrossingSwapCoverageConfig(coverage_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneCrossingSwapCoverageConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneCrossingSwapCoverageConfig(hidden=0)
    with pytest.raises(ValueError, match="variants must not be empty"):
        DroneCrossingSwapCoverageConfig(variants=())
    with pytest.raises(ValueError, match="variant names"):
        DroneCrossingSwapCoverageConfig(
            variants=(DEFAULT_VARIANTS[0], DEFAULT_VARIANTS[0])
        )
    with pytest.raises(ValueError, match="missing required"):
        DroneCrossingSwapCoverageConfig(
            variants=(DEFAULT_VARIANTS[0],)
        )
    bad = CrossingGeometryVariant(
        name="default",
        lane_y=(80.0, 20.0),
        start_x_left=(10.0, 25.0),
        start_x_right=(75.0, 90.0),
    )
    with pytest.raises(ValueError, match="lane_y"):
        DroneCrossingSwapCoverageConfig(
            variants=(bad, *DEFAULT_VARIANTS[1:])
        )


def test_coverage_smoke() -> None:
    report = run_drone_crossing_swap_coverage(
        DroneCrossingSwapCoverageConfig(
            eval_seeds=(130150, 130151),
            control_episodes=2,
            coverage_episodes=2,
            dagger_rounds=1,
            hidden=8,
            max_iter=20,
        )
    )
    assert report["experiment"] == "0210"
    assert report["task"] == "world.drone.crossing-swap.v1"
    assert len(report["variants"]) == len(DEFAULT_VARIANTS)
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
