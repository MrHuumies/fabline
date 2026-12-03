from __future__ import annotations

import pytest

from fabline.env.crew_shared_sequential import SharedSequentialCrewConfig
from fabline.harness.crew_shared_stability import (
    SharedStabilityConfig,
    run_shared_stability,
)
from fabline.worlds.factory.config import FactoryConfig


def test_shared_stability_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_episodes"):
        SharedStabilityConfig(eval_episodes=0)
    with pytest.raises(ValueError, match="movement_train_episodes"):
        SharedStabilityConfig(movement_train_episodes=0)
    with pytest.raises(ValueError, match="slot_train_episodes"):
        SharedStabilityConfig(slot_train_episodes=0)
    with pytest.raises(ValueError, match="max_states"):
        SharedStabilityConfig(max_states=0)


def test_shared_stability_smoke() -> None:
    config = FactoryConfig(
        width=32,
        height=32,
        ticks_per_episode=200,
        decision_interval=10,
        entity_budget=64,
        rock_density=0.06,
        ore_patches=4,
        starter_line=True,
        emit_events=True,
    )
    crew = SharedSequentialCrewConfig(
        episode_ticks=200,
        decision_interval=10,
        target_count=5,
        repair_ticks=6,
        repair_slots=1,
    )
    report = run_shared_stability(
        config,
        crew,
        seeds=(112000, 112001),
        cfg=SharedStabilityConfig(
            eval_episodes=1,
            movement_train_episodes=2,
            slot_train_episodes=2,
            max_states=2,
            max_iter=10,
        ),
    )
    assert report["task"] == "factory.power.crew-shared-sequential.v1"
    assert report["experiment"] == "0158"
    assert report["gates"]["H6_replay_hash"] is True
    assert report["gates"]["H7_cost_reported"] is True
    assert "learned_movement" in report["results"]
