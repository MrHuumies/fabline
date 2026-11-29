from __future__ import annotations

from fabline.env.sequential_crew import SequentialCrewConfig, SequentialCrewEnv
from fabline.harness.crew_joint_bc import (
    CrewJointBCConfig,
    run_crew_joint_bc,
)
from fabline.worlds.factory.config import FactoryConfig


def test_crew_joint_bc_smoke() -> None:
    config = FactoryConfig(
        width=32,
        height=32,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=64,
        rock_density=0.06,
        ore_patches=4,
        starter_line=True,
        emit_events=True,
    )
    crew = SequentialCrewConfig(
        episode_ticks=500,
        decision_interval=10,
        target_count=5,
        repair_ticks=6,
    )
    result = run_crew_joint_bc(
        config,
        crew,
        seeds=(110150,),
        cfg=CrewJointBCConfig(
            train_episodes=2,
            train_seed_start=31_000,
            eval_episodes=1,
            max_iter=10,
            hidden=(8, 8),
        ),
    )
    assert result["task"] == "factory.power.crew-sequential.v1"
    assert result["gates"]["H1_teacher_success"] is True
    assert result["gates"]["H4_cost_reported"] is True
    assert isinstance(result["negative"], bool)
    env = SequentialCrewEnv(config, crew)
    env.reset(110150)
    assert env.observe().shape == (28,)
