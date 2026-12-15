from __future__ import annotations

import pytest

from fabline.harness.drone_crossing_swap_sensor_sweep import (
    DroneCrossingSwapSensorSweepConfig,
    run_drone_crossing_swap_sensor_sweep,
)


def test_sensor_sweep_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneCrossingSwapSensorSweepConfig(eval_seeds=())
    with pytest.raises(ValueError, match="sensor_ranges must not"):
        DroneCrossingSwapSensorSweepConfig(sensor_ranges=())
    with pytest.raises(ValueError, match="sensor_ranges must be positive"):
        DroneCrossingSwapSensorSweepConfig(sensor_ranges=(0.0,))
    with pytest.raises(ValueError, match="sorted and unique"):
        DroneCrossingSwapSensorSweepConfig(
            sensor_ranges=(60.0, 20.0)
        )
    with pytest.raises(ValueError, match="transfer_source_range"):
        DroneCrossingSwapSensorSweepConfig(
            transfer_source_range=55.0
        )
    with pytest.raises(ValueError, match="width and height"):
        DroneCrossingSwapSensorSweepConfig(width=0.0)
    with pytest.raises(ValueError, match="max_steps"):
        DroneCrossingSwapSensorSweepConfig(max_steps=0)
    with pytest.raises(ValueError, match="target_radius"):
        DroneCrossingSwapSensorSweepConfig(target_radius=0.0)
    with pytest.raises(ValueError, match="separation_min"):
        DroneCrossingSwapSensorSweepConfig(separation_min=0.0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCrossingSwapSensorSweepConfig(train_episodes=0)
    with pytest.raises(ValueError, match="episode budgets"):
        DroneCrossingSwapSensorSweepConfig(dagger_episodes=0)
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneCrossingSwapSensorSweepConfig(dagger_rounds=-1)
    with pytest.raises(ValueError, match="model budgets"):
        DroneCrossingSwapSensorSweepConfig(hidden=0)


def test_sensor_sweep_smoke() -> None:
    report = run_drone_crossing_swap_sensor_sweep(
        DroneCrossingSwapSensorSweepConfig(
            eval_seeds=(140150, 140151),
            sensor_ranges=(20.0, 60.0),
            transfer_source_range=60.0,
            train_episodes=2,
            dagger_rounds=1,
            dagger_episodes=2,
            hidden=8,
            max_iter=20,
        )
    )
    assert report["experiment"] == "0213"
    assert report["task"] == "world.drone.crossing-swap.v1"
    assert len(report["sweep"]) == 2
    assert len(report["transfer"]) == 2
    assert set(report["baselines"]) == {
        "teacher",
        "independent",
    }
    assert report["gates"]["H7_replay_hash"] is True
    assert report["gates"]["H8_cost"] is True
    assert report["replay"]["state_hash"]
