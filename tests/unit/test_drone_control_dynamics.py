from __future__ import annotations

import pytest

from fabline.harness.drone_control_dynamics import (
    DroneControlDynamicsConfig,
    run_drone_control_dynamics,
    state_feature_names,
)


def test_control_dynamics_config_validation() -> None:
    with pytest.raises(ValueError, match="train_seeds"):
        DroneControlDynamicsConfig(train_seeds=())
    with pytest.raises(ValueError, match="test_seeds"):
        DroneControlDynamicsConfig(test_seeds=())
    with pytest.raises(ValueError, match="shift_seeds"):
        DroneControlDynamicsConfig(shift_seeds=())
    with pytest.raises(ValueError, match="train_seeds.*unique"):
        DroneControlDynamicsConfig(
            train_seeds=(1, 1)
        )
    with pytest.raises(ValueError, match="test_seeds.*unique"):
        DroneControlDynamicsConfig(
            test_seeds=(1, 1)
        )
    with pytest.raises(ValueError, match="shift_seeds.*unique"):
        DroneControlDynamicsConfig(
            shift_seeds=(1, 1)
        )
    with pytest.raises(ValueError, match="disjoint"):
        DroneControlDynamicsConfig(
            train_seeds=(1,), test_seeds=(1,)
        )
    with pytest.raises(ValueError, match="disjoint"):
        DroneControlDynamicsConfig(
            train_seeds=(1,), shift_seeds=(1,)
        )
    with pytest.raises(ValueError, match="disjoint"):
        DroneControlDynamicsConfig(
            test_seeds=(1,), shift_seeds=(1,)
        )
    with pytest.raises(ValueError, match="horizon"):
        DroneControlDynamicsConfig(horizon=0)
    with pytest.raises(ValueError, match="episode_ticks"):
        DroneControlDynamicsConfig(
            horizon=5, episode_ticks=5
        )
    with pytest.raises(ValueError, match="n_drones"):
        DroneControlDynamicsConfig(n_drones=0)
    with pytest.raises(ValueError, match="width and height"):
        DroneControlDynamicsConfig(width=0.0)
    with pytest.raises(ValueError, match="dt"):
        DroneControlDynamicsConfig(dt=0.0)
    with pytest.raises(ValueError, match="thrust or drag"):
        DroneControlDynamicsConfig(thrust_max=0.0)
    with pytest.raises(ValueError, match="battery"):
        DroneControlDynamicsConfig(
            battery_capacity=0.0
        )
    with pytest.raises(ValueError, match="radii"):
        DroneControlDynamicsConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="train_winds"):
        DroneControlDynamicsConfig(train_winds=())
    with pytest.raises(
        ValueError, match="train_target_velocities"
    ):
        DroneControlDynamicsConfig(
            train_target_velocities=()
        )
    with pytest.raises(ValueError, match="shift_winds"):
        DroneControlDynamicsConfig(shift_winds=())
    with pytest.raises(
        ValueError, match="shift_target_velocities"
    ):
        DroneControlDynamicsConfig(
            shift_target_velocities=()
        )
    with pytest.raises(ValueError, match="model budgets"):
        DroneControlDynamicsConfig(hidden=0)
    with pytest.raises(ValueError, match="model budgets"):
        DroneControlDynamicsConfig(max_iter=0)
    with pytest.raises(
        ValueError, match="bootstrap_samples"
    ):
        DroneControlDynamicsConfig(
            bootstrap_samples=0
        )


def test_control_dynamics_feature_names_and_smoke() -> None:
    names = state_feature_names(4)
    assert len(names) == 42
    report = run_drone_control_dynamics(
        DroneControlDynamicsConfig(
            train_seeds=(710150, 710151),
            test_seeds=(710152,),
            shift_seeds=(710153,),
            horizon=2,
            episode_ticks=8,
            hidden=8,
            max_iter=10,
            bootstrap_samples=10,
        )
    )
    assert report["experiment"] == "0242"
    assert report["task"] == (
        "world.drone.control-dynamics.v1"
    )
    assert report["features"]["state"] == 42
    assert report["features"]["action"] == 16
    assert report["features"]["input"] == 58
    assert report["rows"]["train"] > 0
    assert report["rows"]["test"] > 0
    assert report["rows"]["shift"] > 0
    assert set(report["results"]) == {
        "copy",
        "linear",
        "mlp",
    }
    assert report["gates"]["H6_replay_hash"] is True
    assert report["gates"]["H7_cost"] is True
    assert report["replay"]["state_hash"] == (
        report["replay"]["original_hash"]
    )
