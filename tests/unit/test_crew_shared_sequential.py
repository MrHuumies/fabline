from __future__ import annotations

import numpy as np
import pytest

from fabline.env.crew_shared_sequential import (
    N_CREW_ACTIONS,
    SharedSequentialCrewConfig,
    SharedSequentialCrewEnv,
)
from fabline.harness.crew_shared_sequential import (
    run_shared_sequential,
)
from fabline.worlds.factory.config import FactoryConfig


def make_env(ticks: int = 200, slots: int = 1) -> SharedSequentialCrewEnv:
    return SharedSequentialCrewEnv(
        FactoryConfig(
            width=32,
            height=32,
            ticks_per_episode=ticks,
            decision_interval=10,
            entity_budget=64,
            rock_density=0.06,
            ore_patches=4,
            starter_line=True,
            emit_events=True,
        ),
        SharedSequentialCrewConfig(
            episode_ticks=ticks,
            decision_interval=10,
            target_count=5,
            repair_ticks=6,
            repair_slots=slots,
        ),
    )


def test_shared_sequential_config_validation() -> None:
    with pytest.raises(ValueError, match="repair_slots"):
        SharedSequentialCrewConfig(repair_slots=0)
    with pytest.raises(ValueError, match="repair_slots"):
        SharedSequentialCrewConfig(repair_slots=4)


def test_shared_sequential_contract() -> None:
    env = make_env()
    observation, info = env.reset(110150)
    assert observation.shape == (35,)
    assert len(env.feature_names) == 35
    assert len(info["positions"]) == 3
    assert env.n_actions == N_CREW_ACTIONS**3
    mask = env.joint_mask()
    assert mask.shape == (env.n_actions,)
    for action in np.flatnonzero(mask):
        first = action // 36
        second = (action // 6) % 6
        third = action % 6
        assert sum(value == 5 for value in (first, second, third)) <= 1


def test_shared_sequential_smoke() -> None:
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
    report = run_shared_sequential(
        config,
        crew,
        seeds=(110150,),
        episodes=1,
    )
    assert report["task"] == "factory.power.crew-shared-sequential.v1"
    assert report["gates"]["H4_replay"] is True
    assert report["gates"]["H5_cost"] is True
    assert "assigned" in report["results"]
    assert "pressure" in report
