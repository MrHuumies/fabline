from __future__ import annotations

import numpy as np
import pytest

from fabline.worlds.drone import (
    DroneConfig,
    DroneReplay,
    DroneWorld,
)


def make_world(**kwargs: object) -> DroneWorld:
    return DroneWorld(DroneConfig(**kwargs))  # type: ignore[arg-type]


def test_drone_config_validation() -> None:
    with pytest.raises(ValueError, match="width and height"):
        DroneConfig(width=0)
    with pytest.raises(ValueError, match="n_drones"):
        DroneConfig(n_drones=0)
    with pytest.raises(ValueError, match="dt and max_steps"):
        DroneConfig(dt=0)
    with pytest.raises(ValueError, match="obstacle_count"):
        DroneConfig(obstacle_count=-1)
    with pytest.raises(ValueError, match="obstacle_clearance"):
        DroneConfig(obstacle_clearance=-1)
    with pytest.raises(ValueError, match="drone_collision_radius"):
        DroneConfig(drone_collision_radius=-1)
    with pytest.raises(ValueError, match="target_velocities"):
        DroneConfig(n_drones=2, target_velocities=((1.0, 0.0),))


def test_moving_target_advances_and_hashes() -> None:
    config = DroneConfig(
        n_drones=1,
        target_velocities=((0.5, 0.0),),
    )
    world = DroneWorld(config)
    world.reset(11)
    state = world.state
    assert state is not None
    before = state.targets[0]
    before_hash = state.state_hash()
    assert state.target_velocities == ((0.5, 0.0),)
    world.step([[0.0, 0.0]])
    after_state = world.state
    assert after_state is not None
    assert after_state.targets[0][0] == pytest.approx(
        before[0] + 0.5 * config.dt
    )
    assert after_state.targets[0][1] == pytest.approx(before[1])
    assert after_state.state_hash() != before_hash
    assert "target_velocities" in after_state.canonical()


def test_moving_target_reflects_at_boundary() -> None:
    config = DroneConfig(
        n_drones=1,
        target_velocities=((1.0, 0.0),),
    )
    world = DroneWorld(config)
    world.reset(12)
    state = world.state
    assert state is not None
    state.targets = ((99.99, 50.0),)
    state.target_velocities = ((1.0, 0.0),)
    world.step([[0.0, 0.0]])
    reflected = world.state
    assert reflected is not None
    assert reflected.targets[0][0] == pytest.approx(config.width)
    assert reflected.target_velocities[0][0] == -1.0
    world.step([[0.0, 0.0]])
    after = world.state
    assert after is not None
    assert after.targets[0][0] < config.width
    assert after.target_velocities[0][0] == -1.0


def test_static_targets_keep_canonical_shape() -> None:
    world = make_world(n_drones=2)
    world.reset(3)
    state = world.state
    assert state is not None
    assert state.target_velocities == ()
    assert "target_velocities" not in state.canonical()


def test_obstacle_clearance_keeps_spawns_clear() -> None:
    config = DroneConfig(
        n_drones=3,
        obstacle_count=4,
        obstacle_radius=3.0,
        obstacle_clearance=8.0,
    )
    world = DroneWorld(config)
    world.reset(110150)
    state = world.state
    assert state is not None
    assert len(state.obstacles) == config.obstacle_count
    for ox, oy, radius in state.obstacles:
        for drone in state.drones:
            assert np.hypot(ox - drone.x, oy - drone.y) > 8.0 + radius
        for tx, ty in state.targets:
            assert np.hypot(ox - tx, oy - ty) > 8.0 + radius


def test_reset_is_deterministic() -> None:
    config = DroneConfig(n_drones=3, obstacle_count=4)
    first = DroneWorld(config)
    second = DroneWorld(config)
    obs_a, info_a = first.reset(1234)
    obs_b, info_b = second.reset(1234)
    assert np.array_equal(obs_a, obs_b)
    assert info_a == info_b
    assert first.state_hash() == second.state_hash()
    assert obs_a.shape == (first.observation_size,)
    assert len(first.feature_names) == first.observation_size


def test_step_is_deterministic_and_isolated() -> None:
    config = DroneConfig(n_drones=2, obstacle_count=2)
    first = DroneWorld(config)
    second = DroneWorld(config)
    first.reset(99)
    second.reset(99)
    actions = [
        [[0.1, -0.2], [0.0, 0.3]],
        [[-0.4, 0.2], [0.3, -0.1]],
        [[0.0, 0.0], [0.2, 0.2]],
    ]
    for step in actions:
        first.step(step)
        second.step(step)
        assert first.state_hash() == second.state_hash()
    assert first.state_hash() == second.state_hash()


def test_replay_reproduces_state_hash() -> None:
    config = DroneConfig(n_drones=2, obstacle_count=1)
    world = DroneWorld(config)
    world.reset(7)
    actions: list[tuple[tuple[float, float], ...]] = []
    for index in range(20):
        step = (
            (0.1, -0.05 if index % 2 else 0.05),
            (-0.1, 0.0),
        )
        actions.append(step)
        world.step([[x, y] for x, y in step])
    replay = DroneReplay(seed=7, actions=tuple(actions))
    replayed = replay.run(config)
    assert replayed.state_hash() == world.state_hash()


def test_replay_json_round_trip(tmp_path: object) -> None:
    import pathlib

    path = pathlib.Path(str(tmp_path)) / "replay.json"
    replay = DroneReplay(
        seed=5,
        actions=(((0.0, 0.0),), (((0.1, 0.0),))),
        metadata={"source": "test"},
    )
    replay.to_json(path)
    loaded = DroneReplay.from_json(path)
    assert loaded.seed == replay.seed
    assert loaded.actions == replay.actions
    assert loaded.metadata == replay.metadata


def test_render_state_does_not_mutate() -> None:
    world = make_world(n_drones=2)
    world.reset(3)
    before = world.state_hash()
    rendered = world.render_state()
    assert rendered["drones"]
    assert world.state_hash() == before


def test_large_target_radius_succeeds() -> None:
    world = make_world(target_radius=1_000.0)
    world.reset(11)
    _, _, done, _, info = world.step([[0.0, 0.0]])
    assert done is True
    assert info["success"] is True


def test_action_shape_and_clipping() -> None:
    world = make_world(n_drones=2)
    world.reset(1)
    with pytest.raises(ValueError, match="shape"):
        world.step([[0.0, 0.0]])
    world.step([[10.0, -10.0], [0.0, 0.0]])
    assert world.state is not None
    assert all(drone.alive for drone in world.state.drones)


def test_battery_exhaustion_terminates() -> None:
    world = make_world(
        battery_capacity=0.001,
        battery_drain=10.0,
        max_steps=100,
    )
    world.reset(2)
    _, _, done, _, info = world.step([[0.0, 0.0]])
    assert done is True
    assert info["success"] is False
    assert info["drones"][0]["alive"] is False


def test_drone_collision_opt_in_marks_both_dead() -> None:
    from fabline.worlds.drone import DroneBody, DroneState

    config = DroneConfig(
        n_drones=2,
        max_steps=100,
        target_radius=1.0,
        drone_collision_radius=2.0,
    )
    world = DroneWorld(config)
    state = DroneState(
        seed=1,
        tick=0,
        width=100.0,
        height=100.0,
        drones=(
            DroneBody(0, 50.0, 50.0, 0.0, 0.0, 100.0),
            DroneBody(1, 50.0, 51.0, 0.0, 0.0, 100.0),
        ),
        targets=((90.0, 90.0), (10.0, 10.0)),
        obstacles=(),
        wind=(0.0, 0.0),
    )
    world.state = state
    _, _, done, _, info = world.step([[0.0, 0.0], [0.0, 0.0]])
    after = world.state
    assert after is not None
    assert all(not drone.alive for drone in after.drones)
    assert done is True
    assert info["success"] is False


def test_drone_collision_default_off_keeps_overlap_alive() -> None:
    from fabline.worlds.drone import DroneBody, DroneState

    config = DroneConfig(
        n_drones=2, max_steps=100, target_radius=1.0
    )
    world = DroneWorld(config)
    world.state = DroneState(
        seed=1,
        tick=0,
        width=100.0,
        height=100.0,
        drones=(
            DroneBody(0, 50.0, 50.0, 0.0, 0.0, 100.0),
            DroneBody(1, 50.0, 50.5, 0.0, 0.0, 100.0),
        ),
        targets=((90.0, 90.0), (10.0, 10.0)),
        obstacles=(),
        wind=(0.0, 0.0),
    )
    world.step([[0.0, 0.0], [0.0, 0.0]])
    after = world.state
    assert after is not None
    assert all(drone.alive for drone in after.drones)
