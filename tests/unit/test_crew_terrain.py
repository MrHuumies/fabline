from __future__ import annotations

import pytest

from fabline.env.sequential_crew import SequentialCrewConfig
from fabline.harness.crew_terrain import (
    CREW_TERRAIN_TASK_ID,
    CrewTerrainConfig,
    run_crew_terrain,
)
from fabline.worlds.factory.config import FactoryConfig


def test_crew_terrain_config_validation() -> None:
    with pytest.raises(ValueError, match="train_episodes"):
        CrewTerrainConfig(train_episodes=0)
    with pytest.raises(ValueError, match="eval_episodes"):
        CrewTerrainConfig(eval_episodes=0)
    with pytest.raises(ValueError, match="max_iter"):
        CrewTerrainConfig(move_max_iter=0)
    with pytest.raises(ValueError, match="bc_episodes"):
        CrewTerrainConfig(bc_episodes=0)
    with pytest.raises(ValueError, match="grid_radius"):
        CrewTerrainConfig(grid_radius=0)


def test_crew_terrain_smoke() -> None:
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
    report = run_crew_terrain(
        config,
        crew,
        seeds=(110150,),
        cfg=CrewTerrainConfig(
            train_episodes=5,
            eval_episodes=1,
            assign_max_iter=10,
            move_max_iter=10,
            bc_episodes=1,
            grid_radius=3,
        ),
    )
    assert report["task"] == CREW_TERRAIN_TASK_ID
    assert report["experiment"] == "0143"
    assert report["gates"]["H1_teacher_success"] is True
    assert report["gates"]["H7_cost_reported"] is True
    assert report["results"]["terrain_end_to_end"]["model"]["movement_rows"] > 0
    assert isinstance(report["terrain_positive"], bool)
