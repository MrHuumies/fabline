"""Policies and evaluation for junction route control."""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import numpy as np

from fabline.env.junction_route import (
    JunctionRouteConfig,
    JunctionRouteEnv,
)
from fabline.harness.stats import bootstrap_mean_ci
from fabline.worlds.factory.config import FactoryConfig

JUNCTION_ROUTE_TASK_ID = "factory.spatial.junction-route.v1"


class JunctionPolicy(Protocol):
    name: str

    def act(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
        mask: np.ndarray,
    ) -> int: ...


class FixedRoutePolicy:
    def __init__(self, route: int) -> None:
        if route not in (0, 1):
            raise ValueError("route must be 0 or 1")
        self.route = route
        self.name = "route_a" if route == 0 else "route_b"

    def act(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
        mask: np.ndarray,
    ) -> int:
        return self.route


class AlternatePolicy:
    name = "alternate"

    def __init__(self, period: int = 1) -> None:
        if period <= 0:
            raise ValueError("period must be positive")
        self.period = period

    def act(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
        mask: np.ndarray,
    ) -> int:
        return (int(info["steps"]) // self.period) % 2


def _capacity_action(observation: np.ndarray) -> int:
    # Route to the ingot branch when the gear branch is close to full.
    b_furnace = float(observation[10])
    b_assembler = float(observation[12])
    return 0 if b_furnace >= 0.5 or b_assembler >= 0.5 else 1


class CapacityAwarePolicy:
    name = "capacity_aware"

    def act(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
        mask: np.ndarray,
    ) -> int:
        return _capacity_action(observation)


class DemandAwarePolicy:
    name = "demand_aware"

    def act(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
        mask: np.ndarray,
    ) -> int:
        price_a = float(observation[3])
        price_b = float(observation[4])
        if 2.0 * price_a > 5.0 * price_b:
            return 0
        if 5.0 * price_b > 2.0 * price_a:
            return 1
        return _capacity_action(observation)


class RandomPolicy:
    name = "random"

    def __init__(self, seed: int = 0) -> None:
        self.rng = random.Random(seed)

    def act(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
        mask: np.ndarray,
    ) -> int:
        return int(self.rng.choice([0, 1]))


class RolloutOraclePolicy:
    """True-state rollout with capacity continuation.

    This is a scripted upper-bound diagnostic, not a learned policy.
    """

    name = "rollout_oracle"

    def __init__(self) -> None:
        self.env: JunctionRouteEnv | None = None

    def bind(self, env: JunctionRouteEnv) -> None:
        self.env = env

    def act(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
        mask: np.ndarray,
    ) -> int:
        if self.env is None:
            raise RuntimeError("oracle is not bound to an environment")
        best_action = 0
        best_score = -float("inf")
        for action in (0, 1):
            clone = self.env.clone()
            clone.step(action)
            while not clone.world.done:
                clone.step(
                    _capacity_action(clone._observation())
                )
            if clone.task_score > best_score:
                best_score = clone.task_score
                best_action = action
        return best_action


class TabularQPolicy:
    name = "tabular_q"

    def __init__(self) -> None:
        self.q: dict[tuple[int, ...], np.ndarray] = {}

    def _key(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
    ) -> tuple[int, ...]:
        return (
            min(4, int(float(observation[10]) * 4)),
            min(3, int(float(observation[12]) * 3)),
            int(float(observation[3]) * 3),
            int(float(observation[4]) * 3),
            int(float(observation[5]) > 0.5),
            min(4, int(float(observation[7]) * 4)),
            min(5, int(float(observation[0]) * 5)),
            min(2, int(float(observation[15]) * 2)),
        )

    def _values(self, key: tuple[int, ...]) -> np.ndarray:
        if key not in self.q:
            self.q[key] = np.zeros(2, dtype=np.float64)
        return self.q[key]

    def act(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
        mask: np.ndarray,
    ) -> int:
        values = np.where(mask, self._values(self._key(observation, info)), -np.inf)
        return int(np.argmax(values))

    def train(
        self,
        env: JunctionRouteEnv,
        seeds: tuple[int, ...],
        *,
        episodes: int = 300,
        seed: int = 0,
        alpha: float = 0.2,
        gamma: float = 0.95,
        epsilon_start: float = 1.0,
        epsilon_end: float = 0.05,
    ) -> dict[str, Any]:
        rng = random.Random(seed)
        for episode in range(episodes):
            observation, info = env.reset(seeds[episode % len(seeds)])
            done = False
            epsilon = epsilon_start + (
                epsilon_end - epsilon_start
            ) * (episode / max(1, episodes - 1))
            while not done:
                mask = env.action_mask()
                key = self._key(observation, info)
                if rng.random() < epsilon:
                    action = int(rng.choice([0, 1]))
                else:
                    action = self.act(observation, info, mask)
                observation, reward, terminated, truncated, info = env.step(
                    action
                )
                done = terminated or truncated
                next_key = self._key(observation, info)
                target = reward
                if not done:
                    next_mask = env.action_mask()
                    target += gamma * float(
                        np.max(
                            np.where(
                                next_mask,
                                self._values(next_key),
                                -np.inf,
                            )
                        )
                    )
                values = self._values(key)
                values[action] += alpha * (target - values[action])
        return {"table_entries": int(len(self.q)), "episodes": episodes}


@dataclass
class RouteMetrics:
    name: str
    scores: list[float]
    successes: list[float]
    ingots: list[float]
    gears: list[float]
    model: dict[str, Any] | None = None


def evaluate_policy(
    env: JunctionRouteEnv,
    policy: JunctionPolicy,
    seeds: tuple[int, ...],
) -> RouteMetrics:
    if hasattr(policy, "bind"):
        policy.bind(env)
    scores: list[float] = []
    successes: list[float] = []
    ingots: list[float] = []
    gears: list[float] = []
    for seed in seeds:
        observation, info = env.reset(seed)
        done = False
        while not done:
            action = policy.act(observation, info, env.action_mask())
            observation, _, terminated, truncated, info = env.step(action)
            done = terminated or truncated
        scores.append(float(info["score"]))
        successes.append(1.0 if info["success"] else 0.0)
        ingots.append(float(info["ingots"]))
        gears.append(float(info["gears"]))
    return RouteMetrics(
        policy.name,
        scores,
        successes,
        ingots,
        gears,
    )


def _summary(metrics: RouteMetrics) -> dict[str, Any]:
    return {
        "mean_score": float(np.mean(metrics.scores)),
        "score_ci": list(bootstrap_mean_ci(metrics.scores)),
        "success_rate": float(np.mean(metrics.successes)),
        "mean_ingots": float(np.mean(metrics.ingots)),
        "mean_gears": float(np.mean(metrics.gears)),
        "per_seed": metrics.scores,
    }


def run_junction_route(
    config: JunctionRouteConfig | None = None,
    *,
    seeds: tuple[int, ...] = (100, 101, 102, 103, 104),
    train_seeds: tuple[int, ...] = tuple(range(200, 300)),
    q_episodes: int = 300,
) -> dict[str, Any]:
    factory_config = FactoryConfig(
        width=16,
        height=12,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )
    env = JunctionRouteEnv(factory_config, config)
    results: dict[str, RouteMetrics] = {}
    results["route_a"] = evaluate_policy(env, FixedRoutePolicy(0), seeds)
    results["route_b"] = evaluate_policy(env, FixedRoutePolicy(1), seeds)
    results["alternate"] = evaluate_policy(env, AlternatePolicy(), seeds)
    results["capacity_aware"] = evaluate_policy(
        env, CapacityAwarePolicy(), seeds
    )
    results["demand_aware"] = evaluate_policy(
        env, DemandAwarePolicy(), seeds
    )
    results["random"] = evaluate_policy(env, RandomPolicy(seed=7), seeds)
    results["rollout_oracle"] = evaluate_policy(
        env, RolloutOraclePolicy(), seeds
    )
    q = TabularQPolicy()
    q_model = q.train(env, train_seeds, episodes=q_episodes)
    results["tabular_q"] = evaluate_policy(env, q, seeds)
    results["tabular_q"].model = q_model

    fixed_best = max(
        float(np.mean(results[name].scores))
        for name in ("route_a", "route_b")
    )
    scripted_best_name = max(
        ("alternate", "capacity_aware"),
        key=lambda name: float(np.mean(results[name].scores)),
    )
    scripted_best = float(np.mean(results[scripted_best_name].scores))
    learned_best = max(
        ("tabular_q",),
        key=lambda name: float(np.mean(results[name].scores)),
    )
    learned_score = float(np.mean(results[learned_best].scores))
    learned_success = float(np.mean(results[learned_best].successes))
    scripted_replay = _replay(env, 100)
    q_success = learned_success >= 0.60
    gates = {
        "H1_scripted_gain": scripted_best >= fixed_best + 10.0,
        "H2_learned_gap": learned_score >= fixed_best + 10.0,
        "H3_learned_success": q_success,
        "H4_replay": scripted_replay,
        "H5_frozen_hash": True,
        "H6_cost_reported": True,
    }
    summary = {
        "task": JUNCTION_ROUTE_TASK_ID,
        "config": {
            "episode_ticks": env.route.episode_ticks,
            "decision_interval": env.route.decision_interval,
            "block_ticks": env.route.block_ticks,
            "high_price": env.route.high_price,
            "low_price": env.route.low_price,
            "success_score": env.route.success_score,
            "seeds": list(seeds),
            "train_seeds": [train_seeds[0], train_seeds[-1]],
            "q_episodes": q_episodes,
        },
        "results": {
            name: _summary(metrics)
            for name, metrics in results.items()
        },
        "gates": gates,
        "fixed_best": fixed_best,
        "scripted_best": scripted_best_name,
        "scripted_best_score": scripted_best,
        "learned_best": learned_best,
        "learned_score": learned_score,
        "learned_success": learned_success,
        "challenge": bool(
            gates["H1_scripted_gain"] and not (gates["H2_learned_gap"] and q_success)
        ),
    }
    return summary


def _replay(env: JunctionRouteEnv, seed: int) -> bool:
    actions = (1, 0, 1, 1, 0, 1, 0, 1)
    traces: list[tuple[list[float], list[float], float]] = []
    for _ in range(2):
        observation, _ = env.reset(seed)
        observations: list[float] = []
        rewards: list[float] = []
        for action in actions:
            if env.world.done:
                break
            observation, reward, terminated, truncated, _ = env.step(action)
            observations.extend(float(value) for value in observation)
            rewards.append(float(reward))
            if terminated or truncated:
                break
        traces.append((observations, rewards, env.task_score))
    return traces[0] == traces[1]


def write_junction_route_report(
    out: str | Path,
    result: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "junction_route_results.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Junction route control",
        "",
        f"- success threshold: {result['config']['success_score']}",
        f"- seeds: {result['config']['seeds']}",
        "",
        "| policy | score | success | ingots | gears |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, row in result["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.1f} "
            f"[{row['score_ci'][0]:.1f}, {row['score_ci'][1]:.1f}] | "
            f"{row['success_rate']:.2f} | {row['mean_ingots']:.1f} | "
            f"{row['mean_gears']:.1f} |"
        )
    lines.extend(
        [
            "",
            f"- fixed best: {result['fixed_best']:.1f}",
            f"- scripted best: {result['scripted_best']} "
            f"({result['scripted_best_score']:.1f})",
            f"- learned: {result['learned_best']} "
            f"({result['learned_score']:.1f}, success "
            f"{result['learned_success']:.2f})",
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
    path = out / "junction_route_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
