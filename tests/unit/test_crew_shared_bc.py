from __future__ import annotations

import pytest

from fabline.env.crew_shared_sequential import SharedSequentialCrewConfig
from fabline.harness.crew_shared_bc import SharedBCConfig, run_shared_bc
from fabline.worlds.factory.config import FactoryConfig


def test_shared_bc_config_validation() -> None:
    with pytest.raises(ValueError, match="train_episodes"):
        SharedBCConfig(train_episodes=0)
    with pytest.raises(ValueError, match="eval_episodes"):
        SharedBCConfig(eval_episodes=0)
    with pytest.raises(ValueError, match="max_iter"):
        SharedBCConfig(max_iter=0)


def test_shared_bc_smoke() -> None:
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
    report = run_shared_bc(
        config,
        crew,
        seeds=(110150,),
        cfg=SharedBCConfig(
            train_episodes=5,
            train_seed_start=31_000,
            eval_episodes=1,
            max_iter=10,
        ),
    )
    assert report["task"] == "factory.power.crew-shared-sequential.v1"
    assert report["experiment"] == "0150"
    assert report["gates"]["H5_cost_reported"] is True
    assert report["gates"]["H6_replay"] is True
    assert report["results"]["factored_bc"]["model"]["rows"] > 0
