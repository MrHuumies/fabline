from __future__ import annotations

import pytest

from fabline.env.crew_shared_local import SharedLocalCrewConfig
from fabline.harness.crew_shared_local_assignment import (
    SharedLocalAssignmentConfig,
    run_shared_local_assignment,
)
from fabline.worlds.factory.config import FactoryConfig


def test_shared_local_assignment_config_validation() -> None:
    with pytest.raises(ValueError, match="train_episodes"):
        SharedLocalAssignmentConfig(train_episodes=0)
    with pytest.raises(ValueError, match="eval_episodes"):
        SharedLocalAssignmentConfig(eval_episodes=0)
    with pytest.raises(ValueError, match="max_iter"):
        SharedLocalAssignmentConfig(max_iter=0)


def test_shared_local_assignment_smoke() -> None:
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
    crew = SharedLocalCrewConfig(
        episode_ticks=200,
        decision_interval=10,
        target_count=5,
        repair_ticks=6,
        repair_slots=1,
        radius=10,
    )
    report = run_shared_local_assignment(
        config,
        crew,
        seeds=(110150,),
        cfg=SharedLocalAssignmentConfig(
            train_episodes=5,
            train_seed_start=31_000,
            eval_episodes=1,
            max_iter=10,
        ),
    )
    assert report["task"] == "factory.power.crew-shared-local.v1"
    assert report["experiment"] == "0161"
    assert report["gates"]["H6_cost_replay"] is True
    assert report["results"]["local_assignment"]["model"]["rows"] > 0
