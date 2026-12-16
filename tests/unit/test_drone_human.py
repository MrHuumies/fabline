from __future__ import annotations

import json

import numpy as np
import pytest

from fabline.record.drone_human import (
    record_drone_human_replay,
    write_drone_replay_dataset,
)
from fabline.worlds.drone import (
    DroneConfig,
    DroneReplay,
)


def test_drone_config_round_trip() -> None:
    config = DroneConfig(
        n_drones=2,
        wind=(0.2, -0.1),
        target_velocities=((0.3, 0.0), (0.0, -0.2)),
        drone_collision_radius=1.0,
    )
    data = json.loads(json.dumps(config.as_dict()))
    assert DroneConfig.from_dict(data) == config


def test_record_drone_human_replay_and_dataset(
    tmp_path,
) -> None:
    config = DroneConfig(
        n_drones=1, max_steps=200
    )
    actions = [
        ((0.5, 0.0),),
        ((0.5, 0.0),),
        ((0.0, 0.5),),
    ]
    replay, metadata = record_drone_human_replay(
        7,
        actions,
        config,
        operator="tester",
        notes="unit test",
    )
    assert replay.seed == 7
    assert replay.actions == tuple(actions)
    assert metadata["source"] == "human"
    assert metadata["policy"] == "manual"
    assert metadata["operator"] == "tester"
    assert metadata["steps"] == 3
    assert metadata["state_hash"] == (
        replay.run(config).state_hash()
    )
    manifest = write_drone_replay_dataset(
        tmp_path, replay, demo_id="demo0"
    )
    replay_path = tmp_path / "replays" / "demo0.json"
    assert replay_path.exists()
    assert (tmp_path / "manifest.json").exists()
    assert (tmp_path / "dataset_card.md").exists()
    assert manifest["replays"] == 1
    assert manifest["transitions"] == 3
    assert manifest["sources"] == {"human": 1}
    assert manifest["entries"][0]["demo_id"] == "demo0"
    assert manifest["entries"][0]["operator"] == "tester"
    loaded = DroneReplay.from_json(replay_path)
    assert loaded.actions == replay.actions
    assert loaded.metadata["state_hash"] == metadata["state_hash"]
    assert np.asarray(loaded.actions[0]).shape == (1, 2)
    stored = json.loads(
        (tmp_path / "manifest.json").read_text(
            encoding="utf-8"
        )
    )
    assert stored["entries"][0]["demo_id"] == "demo0"


def test_write_drone_replay_dataset_generates_ids(
    tmp_path,
) -> None:
    config = DroneConfig(
        n_drones=1, max_steps=100
    )
    actions = [((0.2, 0.0),)]
    replay, _ = record_drone_human_replay(
        11, actions, config
    )
    manifest_one = write_drone_replay_dataset(
        tmp_path, replay
    )
    manifest_two = write_drone_replay_dataset(
        tmp_path, replay
    )
    assert manifest_one["replays"] == 1
    assert manifest_two["replays"] == 2
    ids = [
        entry["demo_id"]
        for entry in manifest_two["entries"]
    ]
    assert ids == [
        "human_000011_001",
        "human_000011_002",
    ]


def test_record_rejects_empty_or_bad_shape() -> None:
    config = DroneConfig(
        n_drones=2, max_steps=100
    )
    with pytest.raises(ValueError, match="empty"):
        record_drone_human_replay(1, [], config)
    with pytest.raises(ValueError, match="shape"):
        record_drone_human_replay(
            1, [((0.0, 0.0),)], config
        )


def test_write_rejects_bad_demo_id(tmp_path) -> None:
    config = DroneConfig(
        n_drones=1, max_steps=100
    )
    replay, _ = record_drone_human_replay(
        1, [((0.0, 0.0),)], config
    )
    with pytest.raises(ValueError, match="demo_id"):
        write_drone_replay_dataset(
            tmp_path, replay, demo_id="bad/name"
        )
