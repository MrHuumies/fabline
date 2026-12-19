from __future__ import annotations

import pytest

from fabline.harness.drone_moving_formation import (
    DroneMovingFormationConfig,
    _world_config,
    make_moving_formation_state,
    run_drone_moving_formation,
)


def test_moving_formation_config_validation() -> None:
    with pytest.raises(ValueError, match="seeds"):
        DroneMovingFormationConfig(seeds=())
    with pytest.raises(ValueError, match="width and height"):
        DroneMovingFormationConfig(width=0.0)
    with pytest.raises(ValueError, match="max_steps"):
        DroneMovingFormationConfig(max_steps=0)
    with pytest.raises(ValueError, match="target_radius"):
        DroneMovingFormationConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="collision_radius"):
        DroneMovingFormationConfig(collision_radius=0.0)
    with pytest.raises(ValueError, match="lane_y"):
        DroneMovingFormationConfig(lane_y=(60.0, 40.0))
    with pytest.raises(ValueError, match="start/target"):
        DroneMovingFormationConfig(
            start_center_x=80.0, target_center_x=20.0
        )
    with pytest.raises(ValueError, match="target_velocity"):
        DroneMovingFormationConfig(
            target_velocity=(0.0, 0.0)
        )
    with pytest.raises(ValueError, match="formation_radius_range"):
        DroneMovingFormationConfig(
            formation_radius_range=(9.0, 7.0)
        )
    with pytest.raises(ValueError, match="formation_radius_max"):
        DroneMovingFormationConfig(formation_radius_max=8.0)
    with pytest.raises(ValueError, match="corridor_half_width"):
        DroneMovingFormationConfig(corridor_half_width=10.0)
    with pytest.raises(ValueError, match="kp"):
        DroneMovingFormationConfig(kp=0.0)
    with pytest.raises(ValueError, match="rotation_steps"):
        DroneMovingFormationConfig(rotation_steps=0)
    with pytest.raises(ValueError, match="avoid_radius"):
        DroneMovingFormationConfig(avoid_radius=-1.0)
    with pytest.raises(ValueError, match="settle_radius"):
        DroneMovingFormationConfig(settle_radius=-1.0)


def test_moving_formation_state_and_smoke() -> None:
    report = run_drone_moving_formation(
        DroneMovingFormationConfig(
            seeds=(490150, 490151),
            max_steps=600,
            rotation_steps=300,
        )
    )
    assert report["experiment"] == "0231"
    assert report["task"] == "world.drone.moving-formation.v1"
    assert set(report["results"]) == {
        "independent",
        "separation_aware",
        "teacher",
        "hover",
        "random",
    }
    assert report["gates"]["H8_replay_hash"] is True
    assert report["gates"]["H9_cost"] is True
    assert report["replay"]["state_hash"]
    cfg = DroneMovingFormationConfig(seeds=(490150,))
    wc = _world_config(cfg)
    state = make_moving_formation_state(490150, cfg, wc)
    assert len(state.drones) == 4
    assert len(state.targets) == 4
    assert state.target_velocities == (
        cfg.target_velocity,
    ) * 4
