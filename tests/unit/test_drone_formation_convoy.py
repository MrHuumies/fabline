from __future__ import annotations

import pytest

from fabline.harness.drone_formation_convoy import (
    DroneFormationConvoyConfig,
    _world_config,
    make_formation_convoy_state,
    run_drone_formation_convoy,
)


def test_formation_convoy_config_validation() -> None:
    with pytest.raises(ValueError, match="seeds"):
        DroneFormationConvoyConfig(seeds=())
    with pytest.raises(ValueError, match="width and height"):
        DroneFormationConvoyConfig(width=0.0)
    with pytest.raises(ValueError, match="max_steps"):
        DroneFormationConvoyConfig(max_steps=0)
    with pytest.raises(ValueError, match="target_radius"):
        DroneFormationConvoyConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="collision_radius"):
        DroneFormationConvoyConfig(collision_radius=0.0)
    with pytest.raises(ValueError, match="lane_y"):
        DroneFormationConvoyConfig(lane_y=(60.0, 40.0))
    with pytest.raises(ValueError, match="start/target"):
        DroneFormationConvoyConfig(
            start_center_x=80.0, target_center_x=20.0
        )
    with pytest.raises(ValueError, match="formation_radius_range"):
        DroneFormationConvoyConfig(
            formation_radius_range=(9.0, 7.0)
        )
    with pytest.raises(ValueError, match="formation_radius_max"):
        DroneFormationConvoyConfig(formation_radius_max=8.0)
    with pytest.raises(ValueError, match="corridor_half_width"):
        DroneFormationConvoyConfig(corridor_half_width=10.0)
    with pytest.raises(ValueError, match="corridor band"):
        DroneFormationConvoyConfig(
            lane_y=(5.0, 60.0), corridor_half_width=20.0
        )
    with pytest.raises(ValueError, match="kp"):
        DroneFormationConvoyConfig(kp=0.0)
    with pytest.raises(ValueError, match="rotation_steps"):
        DroneFormationConvoyConfig(rotation_steps=0)
    with pytest.raises(ValueError, match="avoid_radius"):
        DroneFormationConvoyConfig(avoid_radius=-1.0)
    with pytest.raises(ValueError, match="settle_radius"):
        DroneFormationConvoyConfig(settle_radius=-1.0)
    with pytest.raises(ValueError, match="base_angles"):
        DroneFormationConvoyConfig(base_angles=())


def test_formation_convoy_state_and_smoke() -> None:
    report = run_drone_formation_convoy(
        DroneFormationConvoyConfig(
            seeds=(340150, 340151),
            max_steps=600,
            rotation_steps=300,
        )
    )
    assert report["experiment"] == "0224"
    assert report["task"] == "world.drone.formation-convoy.v1"
    assert set(report["results"]) == {
        "independent",
        "separation_aware",
        "formation_teacher",
        "hover",
        "random",
    }
    assert report["gates"]["H7_replay_hash"] is True
    assert report["gates"]["H8_cost"] is True
    assert report["replay"]["state_hash"]
    cfg = DroneFormationConvoyConfig(seeds=(340150,))
    wc = _world_config(cfg)
    state = make_formation_convoy_state(340150, cfg, wc)
    assert len(state.drones) == 4
    assert len(state.targets) == 4
    for index, drone in enumerate(state.drones):
        assert drone.x != state.targets[index][0] or (
            drone.y != state.targets[index][1]
        )
