from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_gap import (
    DroneGapConfig,
    gap_obstacles,
    make_gap_state,
    run_drone_gap,
)
from fabline.worlds.drone import DroneConfig


def test_drone_gap_config_validation() -> None:
    with pytest.raises(ValueError, match="seeds"):
        DroneGapConfig(seeds=())
    with pytest.raises(ValueError, match="start_x"):
        DroneGapConfig(start_x=(45.0, 35.0))
    with pytest.raises(ValueError, match="gap_width"):
        DroneGapConfig(gap_width=0.0)
    with pytest.raises(ValueError, match="gains"):
        DroneGapConfig(repulsion=-1.0)


def test_gap_state_is_deterministic_and_clear() -> None:
    cfg = DroneGapConfig()
    world_config = DroneConfig(
        width=cfg.width,
        height=cfg.height,
        n_drones=1,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        obstacle_count=0,
    )
    first = make_gap_state(110150, cfg, world_config)
    second = make_gap_state(110150, cfg, world_config)
    assert first.state_hash() == second.state_hash()
    assert first.obstacles == gap_obstacles(cfg)
    drone = first.drones[0]
    for ox, oy, radius in first.obstacles:
        assert np.hypot(drone.x - ox, drone.y - oy) > radius + 0.5
    gap_low = cfg.gap_center - cfg.gap_width / 2.0
    gap_high = cfg.gap_center + cfg.gap_width / 2.0
    assert all(
        not (gap_low < oy < gap_high) for _, oy, _ in first.obstacles
    )


def test_drone_gap_smoke() -> None:
    report = run_drone_gap(
        DroneGapConfig(
            seeds=(110150,),
            max_steps=1_200,
        )
    )
    assert report["task"] == "world.drone.gap-waypoint.v1"
    assert report["experiment"] == "0170"
    assert report["gates"]["H5_replay_hash"] is True
    assert report["gates"]["H6_cost"] is True
    assert report["results"]["local"]["success_rate"] == 1.0
