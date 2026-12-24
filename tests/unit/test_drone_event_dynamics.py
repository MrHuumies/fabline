from __future__ import annotations

import math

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


def _derived_event_gates(report: dict) -> dict[str, bool]:
    summary = report["summary"]
    subsets = report["subsets"]
    test_flags = report["splits"]["test"][
        "window_flag_counts"
    ]
    h1 = (
        summary["test_event_fraction"] >= 0.30
        and all(
            test_flags[name] > 0
            for name in (
                "target_reflect",
                "wall_clamp",
                "death",
            )
        )
    )
    h2 = (
        subsets["copy"]["test"]["event"]["mse"]
        >= 0.10
    )
    h3 = (
        subsets["event_hybrid"]["test"]["event"][
            "mse"
        ]
        <= 0.25
        * subsets["linear"]["test"]["event"]["mse"]
    )
    h4 = (
        summary["test_hybrid_mse"]
        <= 0.25 * summary["test_copy_mse"]
        and summary["test_hybrid_mse"]
        <= 0.25 * summary["test_linear_mse"]
    )
    h5 = (
        subsets["event_hybrid"]["test"]["nonevent"][
            "mse"
        ]
        <= subsets["copy"]["test"]["nonevent"]["mse"]
    )
    h6 = (
        report["results"]["linear"][
            "action_sensitivity"
        ]
        >= 1e-5
        and report["results"]["event_hybrid"][
            "action_sensitivity"
        ]
        >= 1e-5
    )
    h7 = (
        summary["shift_wind_hybrid_mse"]
        <= 0.25 * summary["shift_wind_copy_mse"]
        and summary["shift_wind_hybrid_mse"]
        <= 0.25
        * summary["shift_wind_linear_mse"]
        and subsets["event_hybrid"]["shift_wind"][
            "event"
        ]["mse"]
        <= 0.25
        * subsets["linear"]["shift_wind"]["event"][
            "mse"
        ]
    )
    h8 = (
        summary["shift_speed_hybrid_mse"]
        <= 0.95 * summary["shift_speed_copy_mse"]
        and summary["shift_speed_hybrid_mse"]
        <= 0.95
        * summary["shift_speed_linear_mse"]
    )
    h9 = all(
        math.isfinite(
            float(
                report["results"][name][split][
                    "metrics"
                ][metric]
            )
        )
        for name in report["results"]
        for split in (
            "test",
            "shift_wind",
            "shift_speed",
        )
        for metric in ("mse", "mae", "cosine")
    )
    h10 = (
        report["replay"]["state_hash"]
        == report["replay"]["original_hash"]
    )
    h11 = (
        all(
            report["rows"][split] > 0
            for split in (
                "train",
                "test",
                "shift_wind",
                "shift_speed",
            )
        )
        and report["train_seconds"] > 0
    )
    return {
        "H1_event_rich_test": h1,
        "H2_copy_fails_events": h2,
        "H3_hybrid_beats_linear_events": h3,
        "H4_hybrid_beats_copy_linear_test": h4,
        "H5_hybrid_smooth_nonevent": h5,
        "H6_action_conditioning": h6,
        "H7_unseen_wind_shift": h7,
        "H8_unseen_speed_shift_overall": h8,
        "H9_baselines_finite": h9,
        "H10_replay_hash": h10,
        "H11_cost": h11,
    }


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
    assert report["gates"] == _derived_event_gates(
        report
    )
    assert report["positive"] == all(
        report["gates"].values()
    )
    assert (
        report["results"]["event_hybrid"][
            "action_sensitivity"
        ]
        > 0.0
    )
