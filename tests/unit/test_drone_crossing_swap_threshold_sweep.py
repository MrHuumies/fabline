from __future__ import annotations

import pytest

from fabline.harness.drone_crossing_swap_threshold_sweep import (
    DroneCrossingSwapThresholdSweepConfig,
    run_drone_crossing_swap_threshold_sweep,
)


def test_threshold_sweep_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneCrossingSwapThresholdSweepConfig(eval_seeds=())
    with pytest.raises(ValueError, match="thresholds must not"):
        DroneCrossingSwapThresholdSweepConfig(thresholds=())
    with pytest.raises(ValueError, match="thresholds must be positive"):
        DroneCrossingSwapThresholdSweepConfig(thresholds=(0.0,))
    with pytest.raises(ValueError, match="sorted and unique"):
        DroneCrossingSwapThresholdSweepConfig(
            thresholds=(8.0, 2.0)
        )
    with pytest.raises(ValueError, match="separation_min"):
        DroneCrossingSwapThresholdSweepConfig(
            thresholds=(2.0, 4.0),
            separation_min=6.0,
            safety_margin_high=4.0,
        )
    with pytest.raises(ValueError, match="safety_margin_high"):
        DroneCrossingSwapThresholdSweepConfig(
            thresholds=(2.0, 8.0),
            separation_min=8.0,
            safety_margin_high=10.0,
        )
    with pytest.raises(ValueError, match="width and height"):
        DroneCrossingSwapThresholdSweepConfig(width=0.0)
    with pytest.raises(ValueError, match="max_steps"):
        DroneCrossingSwapThresholdSweepConfig(max_steps=0)
    with pytest.raises(ValueError, match="target_radius"):
        DroneCrossingSwapThresholdSweepConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCrossingSwapThresholdSweepConfig(train_episodes=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCrossingSwapThresholdSweepConfig(dagger_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneCrossingSwapThresholdSweepConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneCrossingSwapThresholdSweepConfig(hidden=0)
    with pytest.raises(ValueError, match="sensor_range"):
        DroneCrossingSwapThresholdSweepConfig(sensor_range=0.0)


def test_threshold_sweep_smoke() -> None:
    report = run_drone_crossing_swap_threshold_sweep(
        DroneCrossingSwapThresholdSweepConfig(
            eval_seeds=(160150, 160151),
            thresholds=(2.0, 8.0, 12.0),
            separation_min=8.0,
            safety_margin_high=12.0,
            train_episodes=2,
            dagger_rounds=1,
            dagger_episodes=2,
            hidden=8,
            max_iter=20,
        )
    )
    assert report["experiment"] == "0215"
    assert report["task"] == "world.drone.crossing-swap.v1"
    assert len(report["sweep"]) == 3
    assert set(report["policy_margins"]) == {
        "independent",
        "teacher",
        "local_bc",
        "local_dagger",
    }
    assert report["gates"]["H8_replay_hash"] is True
    assert report["gates"]["H9_cost"] is True
    assert report["replay"]["state_hash"]
