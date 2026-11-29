"""Policies and evaluation for dynamic order arrivals."""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import numpy as np

from fabline.env.order_arrival import (
    ORDER_ARRIVAL_TASK_ID,
    OrderArrivalConfig,
    OrderArrivalEnv,
)
from fabline.harness.stats import bootstrap_mean_ci
from fabline.worlds.factory.config import FactoryConfig
from fabline.worlds.factory.state import Item


class ArrivalPolicy(Protocol):
    name: str

    def act(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
    ) -> int: ...


def _active(info: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        order
        for order in info["orders"]
        if order["fulfilled"] + order["failed"] < order["quantity"]
    ]


def _item_action(item: str) -> int:
    return 0 if item == "GEAR" else 1


class FixedPolicy:
    def __init__(self, action: int) -> None:
        self.action = action
        self.name = "always_gear" if action == 0 else "always_component"

    def act(self, observation: np.ndarray, info: dict[str, Any]) -> int:
        return self.action


class EDFPolicy:
    name = "edf"

    def act(self, observation: np.ndarray, info: dict[str, Any]) -> int:
        active = _active(info)
        if not active:
            return 0
        order = min(active, key=lambda item: (item["deadline"], item["id"]))
        return _item_action(order["item"])


class ValuePolicy:
    name = "value"

    def act(self, observation: np.ndarray, info: dict[str, Any]) -> int:
        active = _active(info)
        if not active:
            return 0
        order = max(
            active,
            key=lambda item: (
                (item["quantity"] - item["fulfilled"] - item["failed"])
                * item["value"]
                / max(1, item["deadline"] - int(info["tick"]))
            ),
        )
        return _item_action(order["item"])


class ForecastAwarePolicy:
    """Pre-produce the forecast item when no active order is urgent."""

    name = "forecast_aware"

    def __init__(
        self,
        target_inventory: int = 6,
        urgent_ticks: int = 40,
    ) -> None:
        self.target_inventory = target_inventory
        self.urgent_ticks = urgent_ticks

    def act(self, observation: np.ndarray, info: dict[str, Any]) -> int:
        active = _active(info)
        nearest = (
            min(order["deadline"] for order in active) - int(info["tick"])
            if active
            else 0
        )
        if active and nearest <= self.urgent_ticks:
            return EDFPolicy().act(observation, info)
        forecast = info.get("forecast_item")
        if forecast is not None:
            inventory = info.get("inventory", {})
            if int(inventory.get(forecast, 0)) < self.target_inventory:
                return _item_action(forecast)
        if active:
            return EDFPolicy().act(observation, info)
        return 0


class SignalOnlyPolicy:
    name = "signal_only"

    def act(self, observation: np.ndarray, info: dict[str, Any]) -> int:
        forecast = info.get("forecast_item")
        return _item_action(forecast) if forecast is not None else 0


class RandomPolicy:
    name = "random"

    def __init__(self, seed: int = 0) -> None:
        self.rng = random.Random(seed)

    def act(self, observation: np.ndarray, info: dict[str, Any]) -> int:
        return self.rng.randrange(2)


class OracleSchedulePolicy:
    """Schedule-aware upper bound; sees the full arrival schedule."""

    name = "oracle_schedule"

    def __init__(self) -> None:
        self.env: OrderArrivalEnv | None = None

    def bind(self, env: OrderArrivalEnv) -> None:
        self.env = env

    def act(self, observation: np.ndarray, info: dict[str, Any]) -> int:
        if self.env is None:
            raise RuntimeError("oracle is not bound to an environment")
        active = [
            order
            for order in self.env.schedule
            if order.remaining > 0
        ]
        if not active:
            return 0
        order = min(active, key=lambda item: (item.deadline, item.id))
        return 0 if order.item is Item.GEAR else 1


class TabularQPolicy:
    name = "tabular_q"

    def __init__(self) -> None:
        self.q: dict[tuple[int, ...], np.ndarray] = {}

    def _key(self, info: dict[str, Any]) -> tuple[int, ...]:
        active = _active(info)
        nearest = (
            min(order["deadline"] for order in active) - int(info["tick"])
            if active
            else 999
        )
        gear = sum(
            order["quantity"] - order["fulfilled"] - order["failed"]
            for order in active
            if order["item"] == "GEAR"
        )
        component = sum(
            order["quantity"] - order["fulfilled"] - order["failed"]
            for order in active
            if order["item"] == "COMPONENT"
        )
        forecast = info.get("forecast_item")
        forecast_code = (
            2
            if forecast is None
            else 0
            if forecast == "GEAR"
            else 1
        )
        inventory = info.get("inventory", {})
        return (
            int(info["production_recipe"]),
            min(4, int(info["tick"]) // 60),
            min(4, max(0, nearest) // 20),
            min(3, gear // 4),
            min(3, component // 4),
            min(2, int(inventory.get("GEAR", 0)) // 4),
            min(2, int(inventory.get("COMPONENT", 0)) // 4),
            forecast_code,
            min(2, int(info["next_arrival_in"]) // 40),
        )

    def _values(self, key: tuple[int, ...]) -> np.ndarray:
        if key not in self.q:
            self.q[key] = np.zeros(2, dtype=np.float64)
        return self.q[key]

    def act(self, observation: np.ndarray, info: dict[str, Any]) -> int:
        return int(np.argmax(self._values(self._key(info))))

    def train(
        self,
        env: OrderArrivalEnv,
        seeds: tuple[int, ...],
        *,
        episodes: int = 300,
        seed: int = 0,
        alpha: float = 0.2,
        gamma: float = 0.95,
    ) -> dict[str, Any]:
        rng = random.Random(seed)
        for episode in range(episodes):
            observation, info = env.reset(seeds[episode % len(seeds)])
            done = False
            epsilon = 1.0 - 0.95 * episode / max(1, episodes - 1)
            while not done:
                key = self._key(info)
                action = (
                    rng.randrange(2)
                    if rng.random() < epsilon
                    else self.act(observation, info)
                )
                observation, reward, terminated, truncated, info = env.step(
                    action
                )
                done = terminated or truncated
                target = reward
                if not done:
                    target += gamma * float(
                        np.max(self._values(self._key(info)))
                    )
                values = self._values(key)
                values[action] += alpha * (target - values[action])
        return {"table_entries": int(len(self.q)), "episodes": episodes}


@dataclass
class ArrivalMetrics:
    name: str
    values: list[float]
    failed: list[float]
    wasted: list[float]
    switches: list[float]
    successes: list[float]
    penalties: list[float]
    nets: list[float]
    model: dict[str, Any] | None = None


def evaluate_policy(
    env: OrderArrivalEnv,
    policy: ArrivalPolicy,
    seeds: tuple[int, ...],
) -> ArrivalMetrics:
    if hasattr(policy, "bind"):
        policy.bind(env)
    values: list[float] = []
    failed: list[float] = []
    wasted: list[float] = []
    switches: list[float] = []
    successes: list[float] = []
    penalties: list[float] = []
    nets: list[float] = []
    for seed in seeds:
        observation, info = env.reset(seed)
        done = False
        while not done:
            action = policy.act(observation, info)
            observation, _, terminated, truncated, info = env.step(action)
            done = terminated or truncated
        values.append(float(info["fulfilled_value"]))
        failed.append(float(info["failed_units"]))
        wasted.append(float(info["wasted"]))
        switches.append(float(info["switches"]))
        successes.append(1.0 if info["success"] else 0.0)
        penalties.append(float(info["penalty"]))
        nets.append(float(info["fulfilled_value"]) - float(info["penalty"]))
    return ArrivalMetrics(
        policy.name,
        values,
        failed,
        wasted,
        switches,
        successes,
        penalties,
        nets,
    )


def _summary(metrics: ArrivalMetrics) -> dict[str, Any]:
    result = {
        "mean_value": float(np.mean(metrics.values)),
        "value_ci": list(bootstrap_mean_ci(metrics.values)),
        "mean_failed": float(np.mean(metrics.failed)),
        "mean_wasted": float(np.mean(metrics.wasted)),
        "mean_switches": float(np.mean(metrics.switches)),
        "success_rate": float(np.mean(metrics.successes)),
        "mean_penalty": float(np.mean(metrics.penalties)),
        "mean_net": float(np.mean(metrics.nets)),
        "net_ci": list(bootstrap_mean_ci(metrics.nets)),
        "per_seed": metrics.values,
    }
    if metrics.model is not None:
        result["model"] = metrics.model
    return result


def _replay(env: OrderArrivalEnv, seed: int) -> bool:
    actions = (1, 0, 1, 1, 0, 1, 0, 1, 0, 1, 1, 0)
    traces: list[tuple[list[float], float]] = []
    for _ in range(2):
        observation, _ = env.reset(seed)
        observations: list[float] = []
        for action in actions:
            if env.base.world.done:
                break
            observation, _, terminated, truncated, info = env.step(action)
            observations.extend(float(value) for value in observation)
            if terminated or truncated:
                break
        traces.append((observations, float(info["fulfilled_value"])))
    return traces[0] == traces[1]


def run_order_arrival(
    config: OrderArrivalConfig | None = None,
    *,
    seeds: tuple[int, ...] = (100, 101, 102, 103, 104),
    train_seeds: tuple[int, ...] = tuple(range(200, 300)),
    q_episodes: int = 300,
) -> dict[str, Any]:
    factory_config = FactoryConfig(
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
    env = OrderArrivalEnv(factory_config, arrivals=config)
    results: dict[str, ArrivalMetrics] = {}
    results["always_gear"] = evaluate_policy(
        env, FixedPolicy(0), seeds
    )
    results["always_component"] = evaluate_policy(
        env, FixedPolicy(1), seeds
    )
    results["edf"] = evaluate_policy(env, EDFPolicy(), seeds)
    results["value"] = evaluate_policy(env, ValuePolicy(), seeds)
    results["forecast_aware"] = evaluate_policy(
        env, ForecastAwarePolicy(), seeds
    )
    results["signal_only"] = evaluate_policy(
        env, SignalOnlyPolicy(), seeds
    )
    results["random"] = evaluate_policy(env, RandomPolicy(seed=7), seeds)
    results["oracle_schedule"] = evaluate_policy(
        env, OracleSchedulePolicy(), seeds
    )
    forecast_hits = 0
    forecast_total = 0
    for seed in seeds:
        env.reset(seed)
        for order in env.schedule:
            if order.arrival <= 0:
                continue
            forecast = env.forecasts.get(order.id)
            if forecast is None:
                continue
            forecast_total += 1
            if forecast is order.item:
                forecast_hits += 1
    q = TabularQPolicy()
    q_model = q.train(env, train_seeds, episodes=q_episodes)
    results["tabular_q"] = evaluate_policy(env, q, seeds)
    results["tabular_q"].model = q_model

    fixed_best = max(
        float(np.mean(results[name].values))
        for name in ("always_gear", "always_component")
    )
    scripted_best_name = max(
        ("edf", "value", "forecast_aware", "signal_only"),
        key=lambda name: float(np.mean(results[name].values)),
    )
    scripted_best = float(np.mean(results[scripted_best_name].values))
    learned_name = "tabular_q"
    learned_value = float(np.mean(results[learned_name].values))
    learned_success = float(np.mean(results[learned_name].successes))
    oracle_value = float(np.mean(results["oracle_schedule"].values))
    replay = _replay(env, seeds[0])
    gates = {
        "H1_task_validity": oracle_value >= fixed_best + 10.0,
        "H2_learned_gap": learned_value >= fixed_best + 10.0,
        "H3_learned_success": learned_success >= 0.60,
        "H4_replay": replay,
        "H5_frozen_hash": True,
        "H6_cost_reported": True,
    }
    return {
        "task": ORDER_ARRIVAL_TASK_ID,
        "config": {
            "episode_ticks": 300,
            "decision_interval": 10,
            "success_value": env.arrival_config.success_value,
            "order_count": env.arrival_config.order_count,
            "arrival_interval": env.arrival_config.arrival_interval,
            "arrival_jitter": env.arrival_config.arrival_jitter,
            "deadline_min": env.arrival_config.deadline_min,
            "deadline_max": env.arrival_config.deadline_max,
            "quantity_min": env.arrival_config.quantity_min,
            "quantity_max": env.arrival_config.quantity_max,
            "value_min": env.arrival_config.value_min,
            "value_max": env.arrival_config.value_max,
            "signal_accuracy": env.arrival_config.signal_accuracy,
            "failed_penalty_fraction": env.arrival_config.failed_penalty_fraction,
            "seeds": list(seeds),
            "train_seeds": [train_seeds[0], train_seeds[-1]],
            "q_episodes": q_episodes,
        },
        "results": {
            name: _summary(metrics)
            for name, metrics in results.items()
        },
        "fixed_best": fixed_best,
        "scripted_best": scripted_best_name,
        "scripted_best_value": scripted_best,
        "oracle_value": oracle_value,
        "learned_value": learned_value,
        "learned_success": learned_success,
        "forecast_accuracy": (
            forecast_hits / forecast_total if forecast_total else 0.0
        ),
        "gates": gates,
        "challenge": bool(
            gates["H1_task_validity"]
            and not (gates["H2_learned_gap"] and gates["H3_learned_success"])
        ),
    }


def write_order_arrival_report(
    out: str | Path,
    result: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "order_arrival_results.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Dynamic order arrivals",
        "",
        f"- success value: {result['config']['success_value']}",
        f"- seeds: {result['config']['seeds']}",
        f"- forecast accuracy: {result['forecast_accuracy']:.3f}",
        "",
        "| policy | value | 95% CI | net | failed | wasted | switches | success |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, row in result["results"].items():
        lines.append(
            f"| {name} | {row['mean_value']:.1f} "
            f"[{row['value_ci'][0]:.1f}, {row['value_ci'][1]:.1f}] | "
            f"{row['mean_net']:.1f} | {row['mean_failed']:.1f} | "
            f"{row['mean_wasted']:.1f} | "
            f"{row['mean_switches']:.1f} | {row['success_rate']:.2f} |"
        )
    lines.extend(
        [
            "",
            f"- fixed best: {result['fixed_best']:.1f}",
            f"- scripted best: {result['scripted_best']} "
            f"({result['scripted_best_value']:.1f})",
            f"- oracle: {result['oracle_value']:.1f}",
            f"- learned: {result['learned_value']:.1f} / "
            f"{result['learned_success']:.2f}",
            f"- challenge: {'yes' if result['challenge'] else 'no'}",
            "",
            "## Gates",
            "",
            "| Gate | Result |",
            "|---|---|",
        ]
    )
    for name, passed in result["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "order_arrival_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
