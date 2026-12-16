# mypy: ignore-errors
"""Interactive viewer and replay player for the 2D drone world."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import numpy as np
import pygame

from fabline.harness.drone_waypoint import PDPolicy
from fabline.record.drone_human import (
    record_drone_human_replay,
    write_drone_replay_dataset,
)
from fabline.render.drone_view import DroneView
from fabline.worlds.drone import (
    DroneConfig,
    DroneReplay,
    DroneWorld,
)

DRONE_WAYPOINT_TASK_ID = "world.drone.waypoint.v1"


def _init_pygame(screenshot: str | None) -> None:
    if screenshot:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    pygame.font.init()


def config_to_dict(config: DroneConfig) -> dict[str, Any]:
    """Serialize a DroneConfig for replay metadata."""

    return config.as_dict()


def config_from_metadata(
    metadata: dict[str, Any],
    fallback: DroneConfig | None = None,
) -> DroneConfig:
    """Rebuild a DroneConfig from replay metadata when present."""

    raw = metadata.get("world_config") or metadata.get("config")
    if not raw:
        return fallback or DroneConfig()
    return DroneConfig.from_dict(dict(raw))


def make_waypoint_replay(
    config: DroneConfig | None = None,
    seed: int = 0,
) -> tuple[DroneReplay, str]:
    """Run the scripted PD waypoint episode and return its replay record."""

    config = config or DroneConfig()
    world = DroneWorld(config)
    _, info = world.reset(seed)
    policy = PDPolicy()
    actions: list[tuple[tuple[float, float], ...]] = []
    while not info["done"]:
        action = policy.act(world)
        actions.append(
            tuple(
                (
                    float(action[index, 0]),
                    float(action[index, 1]),
                )
                for index in range(config.n_drones)
            )
        )
        _, _, _, _, info = world.step(action)
    replay = DroneReplay(
        seed=seed,
        actions=tuple(actions),
        metadata={
            "task": DRONE_WAYPOINT_TASK_ID,
            "source": "scripted",
            "policy": "pd",
            "world_config": config.as_dict(),
        },
    )
    return replay, world.state_hash()


def _replay_action(
    action: tuple[tuple[float, float], ...],
    n_drones: int,
) -> np.ndarray:
    array = np.asarray(action, dtype=np.float64)
    if array.shape != (n_drones, 2):
        raise ValueError(
            f"replay action shape {array.shape} does not match "
            f"({n_drones}, 2)"
        )
    return array


def _render_info(
    world: DroneWorld,
    replay: DroneReplay,
    *,
    index: int,
    paused: bool,
    speed: float,
    done: bool,
    message: str,
) -> dict[str, Any]:
    state = world.state
    assert state is not None
    return {
        "mode": "replay",
        "label": f"seed {replay.seed}",
        "policy": replay.metadata.get("policy", ""),
        "tick": state.tick,
        "paused": paused,
        "speed": speed,
        "position": (index, len(replay.actions)),
        "message": message,
    }


def run_drone_replay_viewer(
    replay: DroneReplay,
    config: DroneConfig | None = None,
    *,
    ticks_per_second: float = 20.0,
    screenshot: str | None = None,
    screenshot_ticks: int = 0,
    title: str | None = None,
) -> None:
    """Play a DroneReplay. With screenshot, draw one frame headlessly."""

    _init_pygame(screenshot)
    active_config = config or config_from_metadata(
        replay.metadata
    )
    world = DroneWorld(active_config)
    world.reset(replay.seed)
    view = DroneView(active_config.width, active_config.height)

    if screenshot:
        applied = 0
        for action in replay.actions:
            if applied >= max(0, int(screenshot_ticks)):
                break
            if world.state is None or world.state.done:
                break
            world.step(
                _replay_action(action, active_config.n_drones)
            )
            applied += 1
        surface = view.render(
            world.render_state(),
            _render_info(
                world,
                replay,
                index=applied,
                paused=True,
                speed=0.0,
                done=bool(world.state and world.state.done),
                message="screenshot",
            ),
        )
        path = Path(screenshot)
        path.parent.mkdir(parents=True, exist_ok=True)
        pygame.image.save(surface, str(path))
        print(f"saved {path}")
        pygame.quit()
        return

    screen = pygame.display.set_mode((view.width, view.height))
    pygame.display.set_caption(
        title or f"FABLINE — drone replay seed {replay.seed}"
    )
    clock = pygame.time.Clock()
    paused = False
    speed = ticks_per_second
    accumulator = 0.0
    index = 0
    done = False
    message = ""
    running = True

    while running:
        dt = clock.tick(60) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_n and not done:
                    if index < len(replay.actions):
                        if world.state is not None and not world.state.done:
                            world.step(
                                _replay_action(
                                    replay.actions[index],
                                    active_config.n_drones,
                                )
                            )
                        index += 1
                    if index >= len(replay.actions) or (
                        world.state is not None and world.state.done
                    ):
                        done = True
                        message = "replay complete — R to replay"
                elif event.key == pygame.K_r:
                    world.reset(replay.seed)
                    index = 0
                    accumulator = 0.0
                    done = False
                    message = ""
                elif event.key in (pygame.K_PLUS, pygame.K_EQUALS):
                    speed = min(240.0, speed * 1.5)
                elif event.key == pygame.K_MINUS:
                    speed = max(1.0, speed / 1.5)

        if not paused and not done:
            accumulator += dt * speed
            while accumulator >= 1.0 and not done:
                if index >= len(replay.actions):
                    done = True
                    message = "replay complete — R to replay"
                    break
                world.step(
                    _replay_action(
                        replay.actions[index],
                        active_config.n_drones,
                    )
                )
                index += 1
                accumulator -= 1.0
                if world.state is not None and world.state.done:
                    done = True
                    message = "replay complete — R to replay"

        info = _render_info(
            world,
            replay,
            index=index,
            paused=paused,
            speed=speed,
            done=done,
            message=message,
        )
        screen.blit(
            view.render(world.render_state(), info), (0, 0)
        )
        pygame.display.flip()

    pygame.quit()


def run_drone_viewer(
    config: DroneConfig | None = None,
    *,
    seed: int = 0,
    ticks_per_second: float = 20.0,
    screenshot: str | None = None,
    screenshot_ticks: int = 0,
) -> None:
    """Watch a scripted drone waypoint episode or save a screenshot."""

    active_config = config or DroneConfig()
    replay, _ = make_waypoint_replay(active_config, seed)
    run_drone_replay_viewer(
        replay,
        active_config,
        ticks_per_second=ticks_per_second,
        screenshot=screenshot,
        screenshot_ticks=screenshot_ticks,
        title="FABLINE — drone waypoint",
    )


def run_drone_play(
    config: DroneConfig,
    out_dir: str | Path,
    *,
    seed: int = 0,
    operator: str = "human",
    notes: str = "",
) -> None:
    """Fly a single drone with arrow keys and save DroneReplay demos."""

    if config.n_drones != 1:
        raise ValueError(
            "human play currently supports exactly one drone"
        )
    _init_pygame(None)
    world = DroneWorld(config)
    world.reset(seed)
    view = DroneView(config.width, config.height)
    screen = pygame.display.set_mode((view.width, view.height))
    pygame.display.set_caption("FABLINE — drone play")
    clock = pygame.time.Clock()
    actions: list[tuple[tuple[float, float], ...]] = []
    current_seed = seed
    message = (
        "Arrows thrust · S save + next · R retry · Esc quit"
    )
    running = True

    while running:
        clock.tick(30)
        skip_step = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    world.reset(current_seed)
                    actions.clear()
                    message = "reset"
                    skip_step = True
                elif event.key == pygame.K_s:
                    if not actions:
                        message = "nothing to save yet"
                    else:
                        replay, _ = (
                            record_drone_human_replay(
                                current_seed,
                                actions,
                                config,
                                operator=operator,
                                notes=notes,
                            )
                        )
                        manifest = (
                            write_drone_replay_dataset(
                                out_dir, replay
                            )
                        )
                        message = (
                            f"saved replay "
                            f"{manifest['replays']}"
                        )
                        current_seed += 1
                        world.reset(current_seed)
                        actions.clear()
                        message += (
                            f" — new episode seed "
                            f"{current_seed}"
                        )
                    skip_step = True

        if not running:
            break
        state = world.state
        assert state is not None
        if not state.done and not skip_step:
            keys = pygame.key.get_pressed()
            ax = (
                (1.0 if keys[pygame.K_RIGHT] else 0.0)
                - (1.0 if keys[pygame.K_LEFT] else 0.0)
            )
            ay = (
                (1.0 if keys[pygame.K_UP] else 0.0)
                - (1.0 if keys[pygame.K_DOWN] else 0.0)
            )
            magnitude = float(np.hypot(ax, ay))
            if magnitude > 1e-9:
                ax /= magnitude
                ay /= magnitude
            action = np.asarray(
                [[ax, ay]], dtype=np.float64
            )
            actions.append(
                ((float(ax), float(ay)),)
            )
            world.step(action)
            state = world.state
            assert state is not None
        info = {
            "mode": "human",
            "label": f"seed {current_seed}",
            "policy": "manual",
            "tick": state.tick,
            "paused": False,
            "position": (
                len(actions),
                config.max_steps,
            ),
            "message": message,
            "controls": (
                "Arrows thrust · S save + next",
                "R retry · Esc quit",
            ),
        }
        screen.blit(
            view.render(world.render_state(), info),
            (0, 0),
        )
        pygame.display.flip()

    pygame.quit()
