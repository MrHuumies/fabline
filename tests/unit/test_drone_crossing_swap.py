from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_crossing_swap import (
    CrossingSwapPD,
    DroneCrossingSwapConfig,
    _record_replay,
    _replay_world,
    _world_config,
    make_crossing_swap_state,
    run_drone_crossing_swap,
)
from fabline.worlds.drone import DroneWorld


def test_crossing_swap_config_validation() -> None:
    with pytest.raises(ValueError, match="seeds"):
        DroneCrossingSwapConfig(seeds=())
    with pytest.raises(ValueError, match="width and height"):
        DroneCrossingSwapConfig(width=0.0)
    with pytest.raises(ValueError, match="max_steps"):
        DroneCrossingSwapConfig(max_steps=0)
    with pytest.raises(ValueError, match="target_radius"):
        DroneCrossingSwapConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="separation_min"):
        DroneCrossingSwapConfig(separation_min=0.0)
    with pytest.raises(ValueError, match="lane_y"):
        DroneCrossingSwapConfig(lane_y=(80.0, 20.0))
    with pytest.raises(ValueError, match="start_x_left"):
        DroneCrossingSwapConfig(start_x_left=(25.0, 10.0))
    with pytest.raises(ValueError, match="start_x_right"):
        DroneCrossingSwapConfig(start_x_right=(90.0, 75.0))
    with pytest.raises(ValueError, match="start x ranges"):
        DroneCrossingSwapConfig(start_x_left=(10.0, 80.0))
    with pytest.raises(ValueError, match="kp"):
        DroneCrossingSwapConfig(kp=0.0)
    with pytest.raises(ValueError, match="avoid_radius"):
        DroneCrossingSwapConfig(avoid_radius=-1.0)
    with pytest.raises(ValueError, match="avoidance gains"):
        DroneCrossingSwapConfig(side_gain=-1.0)


def test_crossing_swap_state_and_policy_geometry() -> None:
    cfg = DroneCrossingSwapConfig(seeds=(110150, 110151))
    world_config = _world_config(cfg)
    state = make_crossing_swap_state(110150, cfg, world_config)
    assert len(state.drones) == 2
    assert state.targets[0] == (state.drones[1].x, state.drones[1].y)
    assert state.targets[1] == (state.drones[0].x, state.drones[0].y)
    assert (
        np.hypot(
            state.drones[0].x - state.drones[1].x,
            state.drones[0].y - state.drones[1].y,
        )
        > cfg.separation_min
    )
    world = DroneWorld(world_config)
    world.state = state
    independent = CrossingSwapPD(
        kp=cfg.kp, kd=cfg.kd, name="independent"
    )
    separating = CrossingSwapPD(
        kp=cfg.kp,
        kd=cfg.kd,
        avoid_radius=cfg.avoid_radius,
        repulsion=cfg.repulsion,
        side_gain=cfg.side_gain,
        name="separation_aware",
    )
    for policy in (independent, separating):
        action = policy.act(world)
        assert action.shape == (2, 2)
        assert np.all(np.abs(action) <= 1.0)


def test_crossing_swap_replay_and_smoke() -> None:
    cfg = DroneCrossingSwapConfig(
        seeds=(110150, 110151),
        max_steps=800,
    )
    report = run_drone_crossing_swap(cfg)
    assert report["experiment"] == "0207"
    assert report["task"] == "world.drone.crossing-swap.v1"
    assert set(report["results"]) == {
        "independent",
        "separation_aware",
        "hover",
        "random",
    }
    assert report["rows"]["seeds"] == 2
    assert report["gates"]["H9_replay_hash"] is True
    assert report["gates"]["H10_cost"] is True
    world_config = _world_config(cfg)
    policy = CrossingSwapPD(
        kp=cfg.kp,
        kd=cfg.kd,
        avoid_radius=cfg.avoid_radius,
        repulsion=cfg.repulsion,
        side_gain=cfg.side_gain,
        name="separation_aware",
    )
    replay, original_hash = _record_replay(
        cfg, world_config, cfg.seeds[0], policy
    )
    assert original_hash
    assert _replay_world(
        cfg, world_config, replay
    ).state_hash() == original_hash
