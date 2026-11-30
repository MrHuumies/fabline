from __future__ import annotations

from fabline.env.multi_crew import MultiCrewConfig
from fabline.harness.crew_ranker import (
    CREW_RANKER_EXPERIMENT,
    CrewRankerConfig,
    run_crew_ranker,
)
from fabline.worlds.factory.config import FactoryConfig


def test_crew_ranker_smoke() -> None:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    multi = MultiCrewConfig(
        episode_ticks=500,
        decision_interval=10,
        loop_failure_tick=90,
        small_failure_tick=110,
        large_failure_tick=130,
        success_score=150,
    )
    result = run_crew_ranker(
        config,
        multi,
        cfg=CrewRankerConfig(
            train_seeds=(25_000, 25_001),
            eval_seeds=(3_000,),
            max_iter=10,
        ),
    )
    assert result["experiment"] == CREW_RANKER_EXPERIMENT
    assert result["task"] == "factory.power.crew-coordination.v1"
    assert result["gates"]["H4_cost_reported"] is True
    assert isinstance(result["positive"], bool)
    assert result["results"]["rollout_ranker"]["mean_score"] >= 0.0
