from __future__ import annotations

from fabline.harness.drone_report import DroneReportConfig
from fabline.harness.drone_report_bc import (
    DroneReportBCConfig,
    run_drone_report_bc,
)


def test_drone_report_bc_config_validation() -> None:
    import pytest

    with pytest.raises(ValueError, match="episode budgets"):
        DroneReportBCConfig(train_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneReportBCConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneReportBCConfig(eval_seeds=())


def test_drone_report_bc_smoke() -> None:
    report = run_drone_report_bc(
        DroneReportBCConfig(
            train_episodes=1,
            train_seed_start=31_000,
            dagger_rounds=1,
            dagger_episodes=1,
            hidden=8,
            max_iter=10,
            eval_seeds=(110150,),
        ),
        DroneReportConfig(seeds=(110150,), max_steps=300),
    )
    assert report["task"] == "world.drone.scout-report.v1"
    assert report["experiment"] == "0184"
    assert report["gates"]["H5_replay_hash"] is True
    assert report["gates"]["H6_cost"] is True
    assert report["rows"]["dagger"] > 0
