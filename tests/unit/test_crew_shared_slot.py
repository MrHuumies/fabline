from __future__ import annotations

import pytest

from fabline.env.crew_shared_sequential import SharedSequentialCrewConfig
from fabline.harness.crew_shared_slot import (
    SharedSlotConfig,
    run_shared_slot,
)
from fabline.worlds.factory.config import FactoryConfig


def test_shared_slot_config_validation() -> None:
    with pytest.raises(ValueError, match="train_episodes"):
        SharedSlotConfig(train_episodes=0)
    with pytest.raises(ValueError, match="max_states"):
        SharedSlotConfig(max_states=0)
    with pytest.raises(ValueError, match="eval_episodes"):
        SharedSlotConfig(eval_episodes=0)
    with pytest.raises(ValueError, match="max_iter"):
        SharedSlotConfig(max_iter=0)


def test_shared_slot_smoke() -> None:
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
    report = run_shared_slot(
        config,
        crew,
        seeds=(110150,),
        cfg=SharedSlotConfig(
            train_episodes=5,
            train_seed_start=31_000,
            max_states=5,
            eval_episodes=1,
            max_iter=10,
        ),
    )
    assert report["task"] == "factory.power.crew-shared-sequential.v1"
    assert report["experiment"] == "0154"
    assert report["gates"]["H6_cost_replay"] is True
    assert report["results"]["slot_critic"]["model"]["rows"] > 0
