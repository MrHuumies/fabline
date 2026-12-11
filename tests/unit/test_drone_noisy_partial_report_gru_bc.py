from __future__ import annotations

import pytest

pytest.importorskip("torch")

from fabline.harness.drone_noisy_partial_report import (
    DroneNoisyPartialReportConfig,
)
from fabline.harness.drone_noisy_partial_report_gru_bc import (
    DroneNoisyPartialReportGRUConfig,
    run_drone_noisy_partial_report_gru_bc,
)


def test_drone_noisy_partial_report_gru_config_validation() -> None:
    with pytest.raises(ValueError, match="episode budgets"):
        DroneNoisyPartialReportGRUConfig(train_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneNoisyPartialReportGRUConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="window and hidden"):
        DroneNoisyPartialReportGRUConfig(window=0)
    with pytest.raises(ValueError, match="epochs and batch_size"):
        DroneNoisyPartialReportGRUConfig(epochs=0)
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneNoisyPartialReportGRUConfig(eval_seeds=())


def test_drone_noisy_partial_report_gru_smoke() -> None:
    task = DroneNoisyPartialReportConfig(
        seeds=(110150,),
        max_steps=1_200,
    )
    report = run_drone_noisy_partial_report_gru_bc(
        DroneNoisyPartialReportGRUConfig(
            train_episodes=1,
            dagger_rounds=0,
            dagger_episodes=1,
            window=4,
            hidden=8,
            epochs=1,
            batch_size=8,
            eval_seeds=(110150,),
        ),
        task,
    )
    assert report["task"] == "world.drone.noisy-partial-report.v1"
    assert report["experiment"] == "0189"
    assert report["rows"]["teacher"] > 0
    assert report["rows"]["dagger"] == report["rows"]["teacher"]
    assert report["gates"]["H7_replay_hash"] is True
    assert report["gates"]["H8_cost"] is True
    assert set(report["results"]) == {
        "teacher",
        "receiver_gru_bc",
        "receiver_gru_dagger",
    }
    assert report["bc_parameters"] > 0
    assert report["replay"]["state_hash"]
