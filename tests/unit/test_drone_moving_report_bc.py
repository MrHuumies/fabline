from __future__ import annotations

import pytest

from fabline.harness.drone_moving_report import (
    DroneMovingReportConfig,
    make_moving_report_state,
)
from fabline.harness.drone_moving_report_bc import (
    DroneMovingReportBCConfig,
    moving_report_observation,
    run_drone_moving_report_bc,
)
from fabline.harness.drone_report import _world_config
from fabline.worlds.drone import DroneWorld


def test_drone_moving_report_bc_config_validation() -> None:
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingReportBCConfig(train_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneMovingReportBCConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneMovingReportBCConfig(hidden=0)
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneMovingReportBCConfig(eval_seeds=())


def test_moving_report_observation_shape() -> None:
    cfg = DroneMovingReportConfig(seeds=(110150,))
    world_config = _world_config(cfg)
    world = DroneWorld(world_config)
    world.state = make_moving_report_state(
        110150, cfg, world_config
    )
    observation = moving_report_observation(
        world, cfg, (62.0, 50.0, 0), cfg.blind_index
    )
    assert observation.shape == (31,)
    assert observation[24] == 0.0
    assert observation[25] == 1.0
    assert observation[26] == pytest.approx(0.62)
    assert observation[27] == pytest.approx(0.50)
    assert observation[28] == pytest.approx(0.0)


def test_drone_moving_report_bc_smoke() -> None:
    task = DroneMovingReportConfig(seeds=(110150,))
    report = run_drone_moving_report_bc(
        DroneMovingReportBCConfig(
            train_episodes=1,
            dagger_rounds=0,
            dagger_episodes=1,
            hidden=8,
            max_iter=20,
            eval_seeds=(110150,),
        ),
        task,
    )
    assert report["task"] == "world.drone.moving-report.v1"
    assert report["experiment"] == "0191"
    assert report["rows"]["teacher"] > 0
    assert report["rows"]["dagger"] == report["rows"]["teacher"]
    assert report["gates"]["H6_replay_hash"] is True
    assert report["gates"]["H7_cost"] is True
    assert set(report["results"]) == {
        "teacher",
        "receiver_bc",
        "receiver_dagger",
    }
    assert report["replay"]["state_hash"]
