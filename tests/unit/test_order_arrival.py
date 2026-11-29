from __future__ import annotations

from fabline.env.order_arrival import (
    ORDER_ARRIVAL_TASK_ID,
    OrderArrivalConfig,
    OrderArrivalEnv,
)
from fabline.harness.order_arrival import run_order_arrival
from fabline.worlds.factory.config import FactoryConfig


def _factory_config() -> FactoryConfig:
    return FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=300,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )


def test_arrival_env_replays_observations_and_value() -> None:
    env = OrderArrivalEnv(
        _factory_config(), arrivals=OrderArrivalConfig(episode_ticks=300)
    )
    traces = []
    for _ in range(2):
        observation, _ = env.reset(7)
        observations = [observation.tolist()]
        for action in (0, 1, 1, 0, 1, 0, 1, 1, 0, 1):
            observation, _, terminated, truncated, info = env.step(action)
            observations.append(observation.tolist())
            if terminated or truncated:
                break
        traces.append((observations, float(info["fulfilled_value"])))
    assert traces[0] == traces[1]
    assert env.arrival_config.success_value == 230


def test_order_arrival_harness_smoke() -> None:
    result = run_order_arrival(
        OrderArrivalConfig(episode_ticks=300),
        seeds=(11, 12),
        train_seeds=tuple(range(20, 25)),
        q_episodes=5,
    )
    assert result["task"] == ORDER_ARRIVAL_TASK_ID
    assert 0.0 <= result["forecast_accuracy"] <= 1.0
    assert result["gates"]["H4_replay"] is True
    assert result["gates"]["H5_frozen_hash"] is True
    assert "tabular_q" in result["results"]
    assert "net_ci" in result["results"]["tabular_q"]
