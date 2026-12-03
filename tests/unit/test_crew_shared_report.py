from __future__ import annotations

from fabline.env.crew_shared_report import (
    ReportChannelSharedCrewEnv,
    SharedReportCrewConfig,
)
from fabline.harness.crew_shared_report import run_shared_report
from fabline.worlds.factory.config import FactoryConfig


def test_report_observation_mask() -> None:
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
    env = ReportChannelSharedCrewEnv(config, crew)
    observation, info = env.reset(110150)
    assert observation.shape == (35,)
    assert len(info["reports"]) == 3
    start = 2 + 2 * 3
    for target_index in range(len(env.targets)):
        base = start + target_index * 5
        if target_index not in env.reports:
            assert not observation[base : base + 5].any()


def test_shared_report_smoke() -> None:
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
    report = run_shared_report(
        config,
        crew,
        seeds=(110150,),
        episodes=1,
    )
    assert report["task"] == "factory.power.crew-shared-report.v1"
    assert report["experiment"] == "0163"
    assert report["gates"]["H5_replay_hash"] is True
    assert report["gates"]["H6_cost"] is True
    assert "report_greedy" in report["results"]
