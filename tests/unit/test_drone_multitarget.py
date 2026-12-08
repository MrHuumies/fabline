from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_multitarget import (
    DroneMultiTargetConfig,
    make_multitarget_state,
    run_drone_multitarget,
)
from fabline.worlds.drone import DroneConfig, DroneWorld


def test_drone_multitarget_config_validation() -> None:
    with pytest.raises(ValueError, match="target_ys"):
        DroneMultiTargetConfig(n_drones=1, target_ys=(30.0, 70.0))
    with pytest.raises(ValueError, match="target_y"):
        DroneMultiTargetConfig(n_drones=2, target_ys=(30.0, 101.0))
    with pytest.raises(ValueError, match="seeds"):
        DroneMultiTargetConfig(seeds=())


def test_multitarget_state_is_deterministic_and_hidden() -> None:
    cfg = DroneMultiTargetConfig()
    world_config = DroneConfig(
        width=cfg.width,
        height=cfg.height,
        n_drones=cfg.n_drones,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        obstacle_count=0,
    )
    first = make_multitarget_state(110150, cfg, world_config)
    second = make_multitarget_state(110150, cfg, world_config)
    assert first.state_hash() == second.state_hash()
    assert len(first.drones) == 2
    for drone, target in zip(first.drones, first.targets, strict=True):
        assert np.hypot(
            target[0] - drone.x, target[1] - drone.y
        ) > cfg.target_sensor_range
    world = DroneWorld(world_config)
    world.state = first
    assert world.info()["state_hash"] == first.state_hash()


def test_drone_multitarget_smoke() -> None:
    report = run_drone_multitarget(
        DroneMultiTargetConfig(
            seeds=(110150,),
            max_steps=1_200,
        )
    )
    assert report["task"] == "world.drone.multitarget-search.v1"
    assert report["experiment"] == "0181"
    assert report["targets_hidden_at_reset"] == 1.0
    assert report["gates"]["H4_all_targets_hidden"] is True
    assert report["gates"]["H5_replay_hash"] is True
    assert report["gates"]["H6_cost"] is True
    assert report["results"]["multi_sweep"]["success_rate"] == 1.0
