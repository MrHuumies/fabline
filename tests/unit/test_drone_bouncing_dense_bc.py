from __future__ import annotations

from fabline.harness.drone_bouncing_dense_bc import (
    DroneBouncingDenseBCConfig,
    run_drone_bouncing_dense_bc,
)


def test_drone_bouncing_dense_bc_smoke() -> None:
    cfg = DroneBouncingDenseBCConfig(
        episodes_per_speed=1,
        dagger_rounds=0,
        dagger_episodes_per_speed=1,
        hidden=8,
        max_iter=20,
        eval_seeds=(140150,),
    )
    assert len(cfg.train_speeds) == 9
    assert len(cfg.eval_speeds) == 17
    report = run_drone_bouncing_dense_bc(cfg)
    assert report["task"] == "world.drone.bouncing-report.v1"
    assert report["experiment"] == "0200"
    assert report["rows"]["teacher"] > 0
    assert report["rows"]["dagger"] == report["rows"]["teacher"]
    assert report["gates"]["H5_one_report"] is True
    assert report["gates"]["H6_replay_hash"] is True
    assert report["gates"]["H7_cost"] is True
    assert len(report["results"]) == 17
    assert report["replay"]["state_hash"]
