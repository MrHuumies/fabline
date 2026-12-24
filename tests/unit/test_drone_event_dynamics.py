from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_event_dynamics import (
    DroneEventDynamicsConfig,
    event_feature_count,
    event_features,
    run_drone_event_dynamics,
)
from fabline.worlds.drone import DroneConfig, DroneWorld


def test_event_dynamics_config_validation() -> None:
    with pytest.raises(ValueError, match="train_seeds"):
        DroneEventDynamicsConfig(train_seeds=())
    with pytest.raises(ValueError, match="test_seeds"):
        DroneEventDynamicsConfig(test_seeds=())
    with pytest.raises(ValueError, match="shift_wind_seeds"):
        DroneEventDynamicsConfig(
            shift_wind_seeds=()
        )
    with pytest.raises(ValueError, match="shift_speed_seeds"):
        DroneEventDynamicsConfig(
            shift_speed_seeds=()
        )
    with pytest.raises(ValueError, match="train_seeds.*unique"):
        DroneEventDynamicsConfig(
            train_seeds=(1, 1)
        )
    with pytest.raises(ValueError, match="test_seeds.*unique"):
        DroneEventDynamicsConfig(
            test_seeds=(1, 1)
        )
    with pytest.raises(ValueError, match="disjoint"):
        DroneEventDynamicsConfig(
            train_seeds=(1,), test_seeds=(1,)
        )
    with pytest.raises(ValueError, match="disjoint"):
        DroneEventDynamicsConfig(
            train_seeds=(1,),
            shift_wind_seeds=(1,),
        )
    with pytest.raises(ValueError, match="disjoint"):
        DroneEventDynamicsConfig(
            test_seeds=(1,),
            shift_speed_seeds=(1,),
        )
    with pytest.raises(ValueError, match="horizon"):
        DroneEventDynamicsConfig(horizon=0)
    with pytest.raises(ValueError, match="episode_ticks"):
        DroneEventDynamicsConfig(
            horizon=5, episode_ticks=5
        )
    with pytest.raises(ValueError, match="n_drones"):
        DroneEventDynamicsConfig(n_drones=0)
    with pytest.raises(ValueError, match="width and height"):
        DroneEventDynamicsConfig(width=0.0)
    with pytest.raises(ValueError, match="dt"):
        DroneEventDynamicsConfig(dt=0.0)
    with pytest.raises(ValueError, match="thrust or drag"):
        DroneEventDynamicsConfig(thrust_max=0.0)
    with pytest.raises(ValueError, match="battery"):
        DroneEventDynamicsConfig(
            battery_capacity=0.0
        )
    with pytest.raises(ValueError, match="radii"):
        DroneEventDynamicsConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="base_winds"):
        DroneEventDynamicsConfig(base_winds=())
    with pytest.raises(ValueError, match="shift_winds"):
        DroneEventDynamicsConfig(shift_winds=())
    with pytest.raises(
        ValueError, match="base_target_velocities"
    ):
        DroneEventDynamicsConfig(
            base_target_velocities=()
        )
    with pytest.raises(
        ValueError, match="shift_speed_target_velocities"
    ):
        DroneEventDynamicsConfig(
            shift_speed_target_velocities=()
        )
    with pytest.raises(ValueError, match="model budgets"):
        DroneEventDynamicsConfig(hidden=0)
    with pytest.raises(ValueError, match="model budgets"):
        DroneEventDynamicsConfig(max_iter=0)
    with pytest.raises(ValueError, match="forest budgets"):
        DroneEventDynamicsConfig(
            forest_estimators=0
        )
    with pytest.raises(ValueError, match="forest budgets"):
        DroneEventDynamicsConfig(
            forest_min_samples_leaf=0
        )
    with pytest.raises(
        ValueError, match="bootstrap_samples"
    ):
        DroneEventDynamicsConfig(
            bootstrap_samples=0
        )


def test_event_features_shape() -> None:
    cfg = DroneEventDynamicsConfig()
    world = DroneWorld(
        DroneConfig(
            width=cfg.width,
            height=cfg.height,
            n_drones=cfg.n_drones,
            dt=cfg.dt,
            max_steps=cfg.episode_ticks,
            thrust_max=cfg.thrust_max,
            drag=cfg.drag,
            target_velocities=cfg.base_target_velocities,
        )
    )
    world.reset(1)
    state = world.state
    assert state is not None
    actions = np.zeros(
        (cfg.horizon, cfg.n_drones, 2),
        dtype=np.float64,
    )
    features = event_features(
        state,
        actions,
        world.config,
        horizon=cfg.horizon,
    )
    assert features.shape == (
        event_feature_count(cfg.n_drones),
    )
    assert np.isfinite(features).all()


def test_event_dynamics_smoke() -> None:
    report = run_drone_event_dynamics(
        DroneEventDynamicsConfig(
            train_seeds=(830150, 830151),
            test_seeds=(830152,),
            shift_wind_seeds=(830153,),
            shift_speed_seeds=(830154,),
            horizon=2,
            episode_ticks=16,
            hidden=8,
            max_iter=10,
            forest_estimators=5,
            bootstrap_samples=10,
        )
    )
    assert report["experiment"] == "0248"
    assert report["task"] == (
        "world.drone.event-dynamics.v1"
    )
    assert report["features"]["state"] == 42
    assert report["features"]["action"] == 16
    assert report["features"]["base_input"] == 58
    assert report["features"]["event"] == 130
    assert set(report["results"]) == {
        "copy",
        "linear",
        "mlp",
        "event_hybrid",
    }
    assert report["rows"]["train"] > 0
    assert report["rows"]["test"] > 0
    assert report["rows"]["shift_wind"] > 0
    assert report["rows"]["shift_speed"] > 0
    assert (
        report["replay"]["state_hash"]
        == report["replay"]["original_hash"]
    )
    assert all(
        isinstance(value, bool)
        for value in report["gates"].values()
    )
    assert isinstance(report["positive"], bool)
