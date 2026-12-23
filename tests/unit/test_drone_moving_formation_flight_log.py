from __future__ import annotations

import pytest

from fabline.harness.drone_moving_formation_flight_log import (
    DroneMovingFormationFlightLogConfig,
    run_drone_moving_formation_flight_log,
)


def test_moving_flight_log_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneMovingFormationFlightLogConfig(
            eval_seeds=()
        )
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationFlightLogConfig(
            clean_episodes=0
        )
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationFlightLogConfig(
            matched_clean_episodes=0
        )
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMovingFormationFlightLogConfig(
            recovery_episodes=0
        )
    with pytest.raises(
        ValueError, match="perturbation_levels"
    ):
        DroneMovingFormationFlightLogConfig(
            perturbation_levels=()
        )
    with pytest.raises(
        ValueError, match="perturbation_levels.*non-negative"
    ):
        DroneMovingFormationFlightLogConfig(
            perturbation_levels=(-0.1,)
        )
    with pytest.raises(ValueError, match="model budgets"):
        DroneMovingFormationFlightLogConfig(
            hidden=0
        )
    with pytest.raises(ValueError, match="model budgets"):
        DroneMovingFormationFlightLogConfig(
            max_iter=0
        )
    with pytest.raises(ValueError, match="sensor_range"):
        DroneMovingFormationFlightLogConfig(
            sensor_range=0.0
        )


def test_moving_flight_log_smoke() -> None:
    report = run_drone_moving_formation_flight_log(
        DroneMovingFormationFlightLogConfig(
            eval_seeds=(730150, 730151),
            clean_episodes=1,
            matched_clean_episodes=2,
            recovery_episodes=2,
            perturbation_levels=(0.0, 0.5),
            hidden=8,
            max_iter=10,
            max_steps=600,
            rotation_steps=300,
        )
    )
    assert report["experiment"] == "0243"
    assert report["task"] == (
        "world.drone.moving-formation.v1"
    )
    assert report["collection"]["student_queries"] == 0
    assert set(report["results"]) == {
        "teacher",
        "independent",
        "clean_log_bc",
        "clean_matched_bc",
        "recovery_log_bc",
    }
    assert report["rows"]["clean_log_bc"] > 0
    assert report["rows"]["clean_matched_bc"] > 0
    assert report["rows"]["recovery_log_bc"] > 0
    assert report["gates"]["H9_replay_hash"] is True
    assert report["gates"]["H10_cost"] is True
    assert report["replay"]["state_hash"]
