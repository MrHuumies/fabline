from __future__ import annotations

import json
import os

import numpy as np
import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
pygame = pytest.importorskip("pygame")

from fabline.render.drone_app import (  # noqa: E402
    config_from_metadata,
    make_waypoint_replay,
    run_drone_play,
    run_drone_replay_viewer,
    run_drone_viewer,
)
from fabline.render.drone_view import (  # noqa: E402
    DroneView,
    render_drone_frame,
)
from fabline.worlds.drone import (  # noqa: E402
    DroneConfig,
    DroneReplay,
    DroneWorld,
)


def test_drone_view_is_read_only() -> None:
    config = DroneConfig(
        n_drones=2, max_steps=200
    )
    world = DroneWorld(config)
    world.reset(11)
    world.step([[0.2, 0.1], [-0.2, 0.0]])
    before_hash = world.state_hash()
    before_render = world.render_state()
    pygame.init()
    view = DroneView(config.width, config.height)
    surface = view.render(
        world.render_state(), {"mode": "test"}
    )
    assert surface.get_size() == (view.width, view.height)
    assert world.state_hash() == before_hash
    assert world.render_state() == before_render


def test_render_drone_frame_returns_surface() -> None:
    config = DroneConfig(n_drones=1, max_steps=100)
    world = DroneWorld(config)
    world.reset(7)
    surface = render_drone_frame(world.render_state())
    assert surface.get_width() > 0
    assert surface.get_height() > 0


def test_drone_screenshot_mode(tmp_path) -> None:
    target = tmp_path / "drone-shot.png"
    run_drone_viewer(
        DroneConfig(n_drones=1, max_steps=100),
        seed=7,
        screenshot=str(target),
        screenshot_ticks=15,
    )
    assert target.exists()
    assert target.stat().st_size > 0


def test_drone_replay_playback_screenshot(tmp_path) -> None:
    config = DroneConfig(
        n_drones=2,
        max_steps=200,
        wind=(0.1, -0.05),
    )
    replay, original_hash = make_waypoint_replay(
        config, 7
    )
    assert replay.run(config).state_hash() == original_hash
    path = tmp_path / "replay.json"
    replay.to_json(path)
    loaded = DroneReplay.from_json(path)
    assert loaded.actions == replay.actions
    assert config_from_metadata(loaded.metadata) == config
    target = tmp_path / "replay-shot.png"
    run_drone_replay_viewer(
        loaded,
        None,
        screenshot=str(target),
        screenshot_ticks=5,
    )
    assert target.exists()
    assert target.stat().st_size > 0
    assert np.asarray(loaded.actions[0]).shape == (2, 2)


def test_drone_play_records_and_saves_replay(
    tmp_path, monkeypatch
) -> None:
    class Keys:
        def __getitem__(self, key: int) -> bool:
            return key == pygame.K_RIGHT

    events = [
        [],
        [],
        [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_s)],
        [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)],
    ]

    def fake_get() -> list:
        return events.pop(0) if events else []

    monkeypatch.setattr(pygame.event, "get", fake_get)
    monkeypatch.setattr(
        pygame.key, "get_pressed", lambda: Keys()
    )
    config = DroneConfig(n_drones=1, max_steps=100)
    run_drone_play(
        config,
        tmp_path,
        seed=7,
        operator="tester",
    )
    stored = json.loads(
        (tmp_path / "manifest.json").read_text(
            encoding="utf-8"
        )
    )
    assert stored["replays"] == 1
    assert stored["entries"][0]["operator"] == "tester"
    assert stored["entries"][0]["actions"] == 2
    replay = DroneReplay.from_json(
        tmp_path / stored["entries"][0]["path"]
    )
    assert all(
        step == ((1.0, 0.0),)
        for step in replay.actions
    )
    assert replay.run(config).state_hash() == (
        replay.metadata["state_hash"]
    )
