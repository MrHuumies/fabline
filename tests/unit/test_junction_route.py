from __future__ import annotations

from fabline.env.junction_route import (
    OBSERVATION_FEATURES,
    JunctionRouteConfig,
    JunctionRouteEnv,
)
from fabline.worlds.factory.config import FactoryConfig


def _env() -> JunctionRouteEnv:
    return JunctionRouteEnv(
        FactoryConfig(
            width=16,
            height=12,
            ticks_per_episode=100,
            decision_interval=10,
            entity_budget=32,
            rock_density=0.0,
            ore_patches=1,
            starter_line=True,
            emit_events=True,
        ),
        JunctionRouteConfig(
            episode_ticks=100,
            decision_interval=10,
            success_score=0,
        ),
    )


def test_observation_shape_and_mask() -> None:
    env = _env()
    observation, info = env.reset(7)
    assert observation.shape == (len(OBSERVATION_FEATURES),)
    assert env.action_mask().tolist() == [True, True]
    assert info["route"] in ("route_a", "route_b")
    assert info["score"] == 0.0


def test_routes_change_and_score_replays() -> None:
    env = _env()
    actions = (0, 1, 1, 0, 1, 0)
    traces: list[tuple[list[float], list[float], float, list[str]]] = []
    for _ in range(2):
        observation, info = env.reset(7)
        observations: list[float] = []
        rewards: list[float] = []
        routes: list[str] = []
        for action in actions:
            if env.world.done:
                break
            observation, reward, terminated, truncated, info = env.step(
                action
            )
            observations.extend(float(value) for value in observation)
            rewards.append(float(reward))
            routes.append(str(info["route"]))
            if terminated or truncated:
                break
        traces.append(
            (observations, rewards, env.task_score, routes)
        )
    assert traces[0] == traces[1]
    assert traces[0][0][: len(observations)] == traces[1][0][: len(observations)]


def test_seed_changes_price_schedule() -> None:
    env = _env()
    env.reset(7)
    first = list(env.prices)
    env.reset(8)
    second = list(env.prices)
    assert first != second
    assert all(max(pair) == env.route.high_price for pair in second)
    assert all(min(pair) == env.route.low_price for pair in second)
