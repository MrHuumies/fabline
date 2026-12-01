from __future__ import annotations

import pytest

from fabline.env.sequential_crew import SequentialCrewConfig
from fabline.harness.crew_assignment_bc import (
    CREW_SEQUENTIAL_TASK_ID,
    CrewAssignmentBCConfig,
    run_crew_assignment_bc,
)
from fabline.worlds.factory.config import FactoryConfig


def test_crew_assignment_bc_config_validation() -> None:
    with pytest.raises(ValueError, match="train_episodes"):
        CrewAssignmentBCConfig(train_episodes=0)
    with pytest.raises(ValueError, match="eval_episodes"):
        CrewAssignmentBCConfig(eval_episodes=0)
    with pytest.raises(ValueError, match="max_iter"):
        CrewAssignmentBCConfig(max_iter=0)
    with pytest.raises(ValueError, match="bc_episodes"):
        CrewAssignmentBCConfig(bc_episodes=0)


def test_crew_assignment_bc_smoke() -> None:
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
    report = run_crew_assignment_bc(
        config,
        crew,
        seeds=(110150,),
        cfg=CrewAssignmentBCConfig(
            train_episodes=3,
            train_seed_start=31_000,
            eval_episodes=1,
            max_iter=10,
            bc_episodes=2,
        ),
    )
    assert report["task"] == CREW_SEQUENTIAL_TASK_ID
    assert report["experiment"] == "0142"
    assert report["gates"]["H1_teacher_success"] is True
    assert report["gates"]["H5_cost_reported"] is True
    assert report["results"]["assignment_bc"]["model"]["rows"] > 0
    assert report["results"]["assignment_bc"]["model"]["positives"] > 0
