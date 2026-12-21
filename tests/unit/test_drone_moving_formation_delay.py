from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.drone_moving_formation_delay import (
    DroneMovingFormationDelayConfig,
    _delay_action,
    run_drone_moving_formation_delay,
)


def test_moving_delay_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneMovingFormationDelayConfig(eval_seeds=())
    with pytest.raises(ValueError, match="delays must not"):
        DroneMovingFormationDelayConfig(delays=())
    with pytest.raises(ValueError, match="non-negative integers"):
        DroneMovingFormationDelayConfig(delays=(-1, 0))
    with pytest.raises(ValueError, match="sorted and unique"):
        DroneMovingFormationDelayConfig(delays=(0, 2, 1))
    with pytest.raises(ValueError, match="sorted and unique"):
        DroneMovingFormationDelayConfig(delays=(0, 0, 1))
    with pytest.raises(ValueError, match="max_steps must exceed"):
        DroneMovingFormationDelayConfig(
            delays=(0, 10), max_steps=5
        )
    with pytest.raises(ValueError, match="replay_delay"):
        DroneMovingFormationDelayConfig(replay_delay=-1)
    with pytest.raises(ValueError, match="max_steps must exceed"):
        DroneMovingFormationDelayConfig(
            max_steps=10, replay_delay=10
        )
    with pytest.raises(ValueError, match="width and height"):
        DroneMovingFormationDelayConfig(width=0.0)
    with pytest.raises(ValueError, match="train_episodes"):
        DroneMovingFormationDelayConfig(train_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneMovingFormationDelayConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneMovingFormationDelayConfig(hidden=0)
    with pytest.raises(ValueError, match="sensor_range"):
        DroneMovingFormationDelayConfig(sensor_range=0.0)


def test_moving_delay_queue_semantics_and_smoke() -> None:
    from collections import deque

    queue: deque[np.ndarray] = deque(
        [np.zeros((4, 2)), np.zeros((4, 2))]
    )
    first = _delay_action(
        queue, np.ones((4, 2))
    )
    second = _delay_action(
        queue, np.full((4, 2), 2.0)
    )
    third = _delay_action(
        queue, np.full((4, 2), 3.0)
    )
    assert np.all(first == 0.0)
    assert np.all(second == 0.0)
    assert np.all(third == 1.0)
    assert np.all(_delay_action(None, np.ones((4, 2))) == 1.0)
    report = run_drone_moving_formation_delay(
        DroneMovingFormationDelayConfig(
            eval_seeds=(590150, 590151),
            delays=(0, 1, 5),
            train_episodes=1,
            dagger_rounds=0,
            hidden=8,
            max_iter=10,
            max_steps=600,
            rotation_steps=300,
            replay_delay=1,
        )
    )
    assert report["experiment"] == "0236"
    assert report["task"] == "world.drone.moving-formation.v1"
    assert len(report["levels"]) == 3
    assert set(report["levels"][0]["results"]) == {
        "teacher",
        "independent",
        "hover",
        "random",
        "local_bc",
        "local_dagger",
    }
    assert report["gates"]["H8_replay_hash"] is True
    assert report["gates"]["H9_cost"] is True
    assert report["replay"]["state_hash"]
