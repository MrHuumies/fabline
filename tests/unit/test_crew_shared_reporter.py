from __future__ import annotations

import pytest

from fabline.env.crew_shared_report import SharedReportCrewConfig
from fabline.harness.crew_shared_reporter import (
    SharedReporterConfig,
    run_shared_reporter,
)
from fabline.worlds.factory.config import FactoryConfig


def test_shared_reporter_config_validation() -> None:
    with pytest.raises(ValueError, match="train_episodes"):
        SharedReporterConfig(train_episodes=0)
    with pytest.raises(ValueError, match="max_states"):
        SharedReporterConfig(max_states=0)
    with pytest.raises(ValueError, match="eval_episodes"):
        SharedReporterConfig(eval_episodes=0)
    with pytest.raises(ValueError, match="max_iter"):
        SharedReporterConfig(max_iter=0)


def test_shared_reporter_smoke() -> None:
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
    crew = SharedReportCrewConfig(
        episode_ticks=200,
        decision_interval=10,
        target_count=5,
        repair_ticks=6,
        repair_slots=1,
        radius=10,
    )
    report = run_shared_reporter(
        config,
        crew,
        seeds=(110150,),
        cfg=SharedReporterConfig(
            train_episodes=2,
            max_states=3,
            eval_episodes=1,
            max_iter=10,
        ),
    )
    assert report["task"] == "factory.power.crew-shared-report.v1"
    assert report["experiment"] == "0164"
    assert report["gates"]["H6_cost_replay"] is True
    assert report["results"]["joint_reporter"]["model"]["rows"] > 0
