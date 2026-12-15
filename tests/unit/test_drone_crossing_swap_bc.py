from __future__ import annotations

import pytest

from fabline.harness.drone_crossing_swap_bc import (
    DroneCrossingSwapBCConfig,
    run_drone_crossing_swap_bc,
)


def test_crossing_swap_bc_config_validation() -> None:
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCrossingSwapBCConfig(train_episodes=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCrossingSwapBCConfig(dagger_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneCrossingSwapBCConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneCrossingSwapBCConfig(hidden=0)
    with pytest.raises(ValueError, match="model budgets"):
        DroneCrossingSwapBCConfig(max_iter=0)
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneCrossingSwapBCConfig(eval_seeds=())


def test_crossing_swap_bc_smoke() -> None:
    report = run_drone_crossing_swap_bc(
        DroneCrossingSwapBCConfig(
            train_episodes=2,
            dagger_rounds=1,
            dagger_episodes=2,
            hidden=8,
            max_iter=20,
            eval_seeds=(110150, 110151),
        )
    )
    assert report["experiment"] == "0208"
    assert report["task"] == "world.drone.crossing-swap.v1"
    assert set(report["results"]) == {
        "independent",
        "separation_aware",
        "hover",
        "random",
        "bc",
        "dagger",
    }
    assert report["rows"]["teacher"] > 0
    assert report["rows"]["dagger"] > report["rows"]["teacher"]
    assert len(report["dagger_history"]) == 1
    assert report["gates"]["H8_replay_hash"] is True
    assert report["gates"]["H9_cost"] is True
    assert report["replay"]["state_hash"]
