from __future__ import annotations

import pytest

from fabline.env.crew_shared_local import (
    LocalViewSharedCrewEnv,
    SharedLocalCrewConfig,
)
from fabline.harness.crew_shared_local import run_shared_local
from fabline.worlds.factory.config import FactoryConfig


def test_shared_local_config_validation() -> None:
    with pytest.raises(ValueError, match="radius"):
        SharedLocalCrewConfig(radius=0)


def test_local_observation_mask() -> None:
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
    env = LocalViewSharedCrewEnv(config, crew)
    observation, _ = env.reset(110150)
    assert observation.shape == (35,)
    start = 2 + 2 * 3
    for target_index in range(len(env.targets)):
        base = start + target_index * 5
        if not env.known(target_index):
            assert not observation[base : base + 5].any()
        else:
            for crew_index in range(3):
                if not env.visible(crew_index, target_index):
                    assert observation[base + 1 + crew_index] == 0.0


def test_shared_local_smoke() -> None:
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
    report = run_shared_local(
        config,
        crew,
        seeds=(110150,),
        episodes=1,
    )
    assert report["task"] == "factory.power.crew-shared-local.v1"
    assert report["experiment"] == "0159"
    assert report["gates"]["H4_replay_hash"] is True
    assert report["gates"]["H5_cost"] is True
    assert "local_assigned" in report["results"]
