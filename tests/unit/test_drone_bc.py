from __future__ import annotations

from fabline.harness.drone_bc import DroneBCConfig, run_drone_bc


def test_drone_bc_smoke() -> None:
    report = run_drone_bc(
        DroneBCConfig(
            train_episodes=2,
            train_seed_start=31_000,
            dagger_rounds=1,
            dagger_episodes=1,
            hidden=8,
            max_iter=10,
            eval_seeds=(110150,),
        )
    )
    assert report["task"] == "world.drone.waypoint.v1"
    assert report["experiment"] == "0166"
    assert report["gates"]["H6_replay_hash"] is True
    assert report["gates"]["H7_cost"] is True
    assert report["rows"]["dagger"] > 0
