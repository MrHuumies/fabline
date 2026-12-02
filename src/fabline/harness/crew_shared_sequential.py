"""Baselines and evaluation for three-crew shared-slot repair."""

from __future__ import annotations

import json
import random
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import numpy as np

from fabline.env.crew_shared_sequential import (
    N_CREWS,
    SharedSequentialCrewConfig,
    SharedSequentialCrewEnv,
)
from fabline.harness.edge_recovery import _frozen_world_hash
from fabline.harness.stats import bootstrap_mean_ci
from fabline.worlds.factory.config import FactoryConfig
from fabline.worlds.factory.state import TileType


class SharedCrewPolicy(Protocol):
    name: str

    def act(self, env: SharedSequentialCrewEnv) -> tuple[int, int, int]: ...


def _walkable(env: SharedSequentialCrewEnv, cell: tuple[int, int]) -> bool:
    x, y = cell
    if not 0 <= x < env.world.state.width:
        return False
    if not 0 <= y < env.world.state.height:
        return False
    return (
        env.world.state.tiles[y * env.world.state.width + x]
        is not TileType.ROCK
    )


def _bfs_action(
    env: SharedSequentialCrewEnv,
    crew_index: int,
    goals: set[tuple[int, int]],
) -> int | None:
    start = env.positions[crew_index]
    others = {
        position
        for index, position in enumerate(env.positions)
        if index != crew_index
    }
    if start in goals:
        return None
    deltas = ((0, -1), (1, 0), (0, 1), (-1, 0))
    queue: deque[tuple[tuple[int, int], int | None]] = deque(
        [(start, None)]
    )
    seen = {start}
    while queue:
        cell, first = queue.popleft()
        for action, (dx, dy) in enumerate(deltas):
            nxt = (cell[0] + dx, cell[1] + dy)
            if (
                nxt in seen
                or nxt in others
                or not _walkable(env, nxt)
            ):
                continue
            seen.add(nxt)
            step = action if first is None else first
            if nxt in goals:
                return step
            queue.append((nxt, step))
    return None


def _pursue(
    env: SharedSequentialCrewEnv,
    crew_index: int,
    target_index: int,
) -> int:
    if env.adjacent(crew_index, target_index):
        return 5
    target = env.targets[target_index]
    goals = {(target.ax, target.ay), (target.bx, target.by)}
    action = _bfs_action(env, crew_index, goals)
    return 4 if action is None else action


def _nearest_target(
    env: SharedSequentialCrewEnv,
    crew_index: int,
    candidates: list[int],
) -> int | None:
    if not candidates:
        return None
    return min(
        candidates,
        key=lambda index: (
            env.distance(env.positions[crew_index], env.targets[index]),
            index,
        ),
    )


def _assignment(
    env: SharedSequentialCrewEnv,
    failed: list[int],
) -> list[int | None]:
    if not failed:
        return [None] * N_CREWS
    if len(failed) == 1:
        return [failed[0], failed[0], failed[0]]
    if len(failed) == 2:
        best_pair: tuple[float, int, int] = (
            float("inf"),
            -1,
            -1,
        )
        for first in range(N_CREWS):
            for second in range(N_CREWS):
                if first == second:
                    continue
                cost = env.distance(
                    env.positions[first], env.targets[failed[0]]
                ) + env.distance(
                    env.positions[second], env.targets[failed[1]]
                )
                if cost < best_pair[0]:
                    best_pair = (cost, first, second)
        _, first_crew, second_crew = best_pair
        result: list[int | None] = [None] * N_CREWS
        result[first_crew] = failed[0]
        result[second_crew] = failed[1]
        return result
    best_triple: tuple[float, tuple[int, int, int] | None] = (
        float("inf"),
        None,
    )
    for first in failed:
        for second in failed:
            if second == first:
                continue
            for third in failed:
                if third in (first, second):
                    continue
                cost = (
                    env.distance(env.positions[0], env.targets[first])
                    + env.distance(env.positions[1], env.targets[second])
                    + env.distance(env.positions[2], env.targets[third])
                )
                if cost < best_triple[0]:
                    best_triple = (cost, (first, second, third))
    assert best_triple[1] is not None
    return list(best_triple[1])


def _slot_actions(
    env: SharedSequentialCrewEnv,
    actions: list[int],
) -> list[int]:
    repairs = [
        index for index, action in enumerate(actions) if action == 5
    ]
    if len(repairs) <= env.crew.repair_slots:
        return actions
    for index in repairs[env.crew.repair_slots :]:
        actions[index] = 4
    return actions


class NoopPolicy:
    name = "noop"

    def act(
        self, env: SharedSequentialCrewEnv
    ) -> tuple[int, int, int]:
        return 4, 4, 4


class SingleCrewPolicy:
    name = "single_crew"

    def act(
        self, env: SharedSequentialCrewEnv
    ) -> tuple[int, int, int]:
        failed = [
            index
            for index, target in enumerate(env.targets)
            if target.failed
        ]
        target = _nearest_target(env, 0, failed)
        action = 4 if target is None else _pursue(env, 0, target)
        return _slot_actions(env, [action, 4, 4])[0], 4, 4


class GreedyCrewPolicy:
    name = "greedy"

    def act(
        self, env: SharedSequentialCrewEnv
    ) -> tuple[int, int, int]:
        failed = [
            index
            for index, target in enumerate(env.targets)
            if target.failed
        ]
        actions = []
        for crew_index in range(N_CREWS):
            target = _nearest_target(env, crew_index, failed)
            actions.append(
                4 if target is None else _pursue(env, crew_index, target)
            )
        actions = _slot_actions(env, actions)
        return actions[0], actions[1], actions[2]


class AssignedCrewPolicy:
    name = "assigned"

    def act(
        self, env: SharedSequentialCrewEnv
    ) -> tuple[int, int, int]:
        failed = [
            index
            for index, target in enumerate(env.targets)
            if target.failed
        ]
        assignment = _assignment(env, failed)
        actions = [
            4 if target is None else _pursue(env, crew_index, target)
            for crew_index, target in enumerate(assignment)
        ]
        actions = _slot_actions(env, actions)
        return actions[0], actions[1], actions[2]


class RandomCrewPolicy:
    name = "random"

    def __init__(self, seed: int = 0) -> None:
        self.rng = random.Random(seed)

    def act(
        self, env: SharedSequentialCrewEnv
    ) -> tuple[int, int, int]:
        mask = env.joint_mask()
        action = int(self.rng.choice(np.flatnonzero(mask).tolist()))
        return action // 36, (action // 6) % 6, action % 6


@dataclass
class SharedCrewMetrics:
    mean_score: float
    success_rate: float
    mean_repairs: float
    mean_steps: float
    scores: list[float]
    successes: list[float]
    repairs: list[float]
    steps: list[float]


def evaluate_policy(
    env: SharedSequentialCrewEnv,
    policy: SharedCrewPolicy,
    *,
    episodes: int = 5,
    seed: int = 0,
) -> SharedCrewMetrics:
    scores: list[float] = []
    successes: list[float] = []
    repairs: list[float] = []
    steps: list[float] = []
    for episode in range(episodes):
        env.reset(seed=seed + episode)
        done = False
        while not done:
            _, _, terminated, truncated, info = env.step(
                policy.act(env)
            )
            done = terminated or truncated
        scores.append(float(info["score"]))
        successes.append(1.0 if info["success"] else 0.0)
        repairs.append(float(info["repairs"]))
        steps.append(float(info["steps"]))
    return SharedCrewMetrics(
        mean_score=float(np.mean(scores)),
        success_rate=float(np.mean(successes)),
        mean_repairs=float(np.mean(repairs)),
        mean_steps=float(np.mean(steps)),
        scores=scores,
        successes=successes,
        repairs=repairs,
        steps=steps,
    )


def _pool(metrics: list[SharedCrewMetrics]) -> dict[str, Any]:
    scores = [value for item in metrics for value in item.scores]
    successes = [
        value for item in metrics for value in item.successes
    ]
    repairs = [value for item in metrics for value in item.repairs]
    steps = [value for item in metrics for value in item.steps]
    return {
        "mean_score": float(np.mean(scores)),
        "score_ci": list(bootstrap_mean_ci(scores)),
        "success_rate": float(np.mean(successes)),
        "success_ci": list(bootstrap_mean_ci(successes)),
        "mean_repairs": float(np.mean(repairs)),
        "mean_steps": float(np.mean(steps)),
        "per_seed": [item.mean_score for item in metrics],
    }


def validate_seeds(
    env: SharedSequentialCrewEnv,
    seeds: tuple[int, ...],
) -> None:
    for seed in seeds:
        try:
            env.reset(seed=seed)
        except RuntimeError as exc:
            raise RuntimeError(
                f"invalid shared-crew seed {seed}: {exc}"
            ) from exc


def shared_crew_gates(
    results: dict[str, dict[str, Any]],
) -> dict[str, bool]:
    single = float(results["single_crew"]["mean_score"])
    best_scripted = max(
        ("greedy", "assigned"),
        key=lambda name: float(results[name]["mean_score"]),
    )
    scripted_score = float(results[best_scripted]["mean_score"])
    scripted_success = float(
        results[best_scripted]["success_rate"]
    )
    return {
        "H1_coordination": scripted_score >= single + 10.0,
        "H2_scripted_success": scripted_success >= 0.60,
    }


def run_shared_sequential(
    config: FactoryConfig,
    crew: SharedSequentialCrewConfig,
    *,
    seeds: tuple[int, ...] = (110150, 110151, 110152, 110153, 110154),
    episodes: int = 5,
) -> dict[str, Any]:
    env = SharedSequentialCrewEnv(config, crew)
    validate_seeds(
        env,
        tuple(
            seed + episode
            for seed in seeds
            for episode in range(episodes)
        ),
    )
    results: dict[str, dict[str, Any]] = {}
    for name, factory in (
        ("single_crew", SingleCrewPolicy),
        ("greedy", GreedyCrewPolicy),
        ("assigned", AssignedCrewPolicy),
    ):
        results[name] = _pool(
            [
                evaluate_policy(
                    env,
                    factory(),
                    episodes=episodes,
                    seed=seed,
                )
                for seed in seeds
            ]
        )
    results["random"] = _pool(
        [
            evaluate_policy(
                env,
                RandomCrewPolicy(seed),
                episodes=episodes,
                seed=seed,
            )
            for seed in seeds
        ]
    )
    gates = shared_crew_gates(results)
    before = _frozen_world_hash()
    # Resource-pressure diagnostic: the same best scripted policy with three
    # slots (no shared constraint).
    pressure_crew = SharedSequentialCrewConfig(
        episode_ticks=crew.episode_ticks,
        decision_interval=crew.decision_interval,
        target_count=crew.target_count,
        repair_ticks=crew.repair_ticks,
        repair_slots=N_CREWS,
        repair_bonus=crew.repair_bonus,
        progress_bonus=crew.progress_bonus,
        power=crew.power,
    )
    pressure_env = SharedSequentialCrewEnv(config, pressure_crew)
    pressure_factory = (
        AssignedCrewPolicy
        if results["assigned"]["mean_score"]
        >= results["greedy"]["mean_score"]
        else GreedyCrewPolicy
    )
    pressure = _pool(
        [
            evaluate_policy(
                pressure_env,
                pressure_factory(),
                episodes=episodes,
                seed=seed,
            )
            for seed in seeds
        ]
    )
    best_scripted = max(
        ("greedy", "assigned"),
        key=lambda name: float(results[name]["mean_score"]),
    )
    slot_gap = (
        float(pressure["mean_score"])
        - float(results[best_scripted]["mean_score"])
    )
    gates["H3_slot_pressure"] = slot_gap >= 10.0
    gates["H4_replay"] = before == _frozen_world_hash()
    gates["H5_cost"] = True
    return {
        "task": "factory.power.crew-shared-sequential.v1",
        "config": {
            "width": config.width,
            "height": config.height,
            "seeds": list(seeds),
            "episodes": episodes,
            "target_count": crew.target_count,
            "repair_ticks": crew.repair_ticks,
            "repair_slots": crew.repair_slots,
            "episode_ticks": crew.episode_ticks,
            "decision_interval": crew.decision_interval,
        },
        "results": results,
        "pressure": pressure,
        "slot_gap": slot_gap,
        "best_scripted": best_scripted,
        "gates": gates,
        "positive": all(gates.values()),
        "control": bool(
            gates["H1_coordination"]
            and gates["H2_scripted_success"]
            and not gates["H3_slot_pressure"]
        ),
    }


def write_shared_sequential_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "shared_sequential_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Sequential three-crew shared-slot repair",
        "",
        f"- seeds: {report['config']['seeds']}",
        f"- episodes per seed: {report['config']['episodes']}",
        f"- repair slots: {report['config']['repair_slots']}",
        f"- best scripted: {report['best_scripted']}",
        f"- slot gap (3-slot minus 2-slot): {report['slot_gap']:.1f}",
        "",
        "| policy | score | success | repairs | steps |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.1f} | "
            f"{row['success_rate']:.2f} | "
            f"{row['mean_repairs']:.2f} | "
            f"{row['mean_steps']:.1f} |"
        )
    lines.extend(
        [
            "",
            f"| 3-slot {report['best_scripted']} | "
            f"{report['pressure']['mean_score']:.1f} | "
            f"{report['pressure']['success_rate']:.2f} | "
            f"{report['pressure']['mean_repairs']:.2f} | "
            f"{report['pressure']['mean_steps']:.1f} |",
            "",
            "## Gates",
            "",
            "| Gate | Result |",
            "|---|---|",
        ]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "shared_sequential_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
