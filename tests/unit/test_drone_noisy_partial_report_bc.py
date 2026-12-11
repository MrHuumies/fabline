from __future__ import annotations

import pytest

from fabline.harness.drone_noisy_partial_report import (
    DroneNoisyPartialReportConfig,
)
from fabline.harness.drone_noisy_partial_report_bc import (
    DroneNoisyPartialReportBCConfig,
    run_drone_noisy_partial_report_bc,
)


def test_drone_noisy_partial_report_bc_config_validation() -> None:
    with pytest.raises(ValueError, match="episode budgets"):
        DroneNoisyPartialReportBCConfig(train_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneNoisyPartialReportBCConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneNoisyPartialReportBCConfig(hidden=0)
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneNoisyPartialReportBCConfig(eval_seeds=())


def test_drone_noisy_partial_report_bc_smoke() -> None:
    task = DroneNoisyPartialReportConfig(
        seeds=(110150,),
        max_steps=1_500,
    )
    report = run_drone_noisy_partial_report_bc(
        DroneNoisyPartialReportBCConfig(
            train_episodes=1,
            dagger_rounds=0,
            dagger_episodes=1,
            hidden=8,
            max_iter=20,
            eval_seeds=(110150,),
        ),
        task,
    )
    assert report["task"] == "world.drone.noisy-partial-report.v1"
    assert report["experiment"] == "0188"
    assert report["rows"]["teacher"] > 0
    assert report["rows"]["dagger"] == report["rows"]["teacher"]
    assert report["gates"]["H7_replay_hash"] is True
    assert report["gates"]["H8_cost"] is True
    assert set(report["results"]) == {
        "teacher",
        "receiver_bc",
        "receiver_dagger",
    }
    assert report["replay"]["state_hash"]
