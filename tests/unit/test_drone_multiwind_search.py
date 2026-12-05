from __future__ import annotations

import pytest

pytest.importorskip("torch")

from fabline.harness.drone_multiwind_search import (
    DroneMultiWindConfig,
    run_drone_multiwind_search,
)


def test_drone_multiwind_config_validation() -> None:
    with pytest.raises(ValueError, match="wind sets"):
        DroneMultiWindConfig(train_winds=())
    with pytest.raises(ValueError, match="episode budgets"):
        DroneMultiWindConfig(episodes_per_wind=0)
    with pytest.raises(ValueError, match="seeds"):
        DroneMultiWindConfig(seeds=())


def test_drone_multiwind_smoke() -> None:
    report = run_drone_multiwind_search(
        DroneMultiWindConfig(
            seeds=(110150,),
            train_winds=((0.2, 0.0), (-0.2, 0.0)),
            eval_winds=((0.3, 0.0),),
            direction_challenge=((0.1, 0.1),),
            gate_direction_challenge=True,
            multi_bc_gate=0.50,
            episodes_per_wind=1,
            single_episodes=1,
            dagger_rounds=1,
            dagger_episodes_per_wind=1,
            window=4,
            hidden=8,
            epochs=1,
            batch_size=8,
            max_steps=300,
        )
    )
    assert report["task"] == "world.drone.random-search.v1"
    assert report["experiment"] == "0178"
    assert report["gates"]["H5_target_hidden_at_reset"] is True
    assert report["gates"]["H6_replay_hash"] is True
    assert report["gates"]["H7_cost"] is True
    assert "H8_challenge_teacher_success" in report["gates"]
    assert "challenge_summary" in report
    assert report["rows"]["dagger"] > 0
