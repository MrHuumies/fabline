"""Search baselines for the free-form junction control task.

Cross-entropy search over masked build sequences is compared with uniform
random search. The audit asks whether search finds the 36-gear ceiling more
sample-efficiently than random and whether the final search distribution is a
reliable 36-gear policy.
"""

from __future__ import annotations

import json
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.env.junction_control import (
    BUILD_ACTIONS,
    COMMIT_INDEX,
    SITES,
    JunctionControlConfig,
    JunctionControlEnv,
)

JUNCTION_SEARCH_EXPERIMENT = "0132"
ACTIONS = COMMIT_INDEX + 1
HORIZON = 12


@dataclass(frozen=True)
class JunctionSearchConfig:
    population: int = 64
    iterations: int = 30
    elite: int = 8
    smoothing: float = 0.1
    random_episodes: int = 200
    seed: int = 0
    ticks: int = 500

    def __post_init__(self) -> None:
        if self.population <= 0 or self.iterations <= 0:
            raise ValueError("population and iterations must be positive")
        if not 1 <= self.elite <= self.population:
            raise ValueError("elite must be in [1, population]")
        if not 0.0 <= self.smoothing <= 1.0:
            raise ValueError("smoothing must be in [0, 1]")
        if self.random_episodes <= 0:
            raise ValueError("random_episodes must be positive")
        if self.ticks <= 0:
            raise ValueError("ticks must be positive")


def _env(config: JunctionSearchConfig) -> JunctionControlEnv:
    return JunctionControlEnv(JunctionControlConfig(ticks=config.ticks))


def sample_sequence(
    probabilities: np.ndarray,
    rng: random.Random,
    config: JunctionSearchConfig,
) -> tuple[list[int], float]:
    env = _env(config)
    env.reset()
    sequence: list[int] = []
    for step in range(HORIZON):
        mask = env.action_mask().copy()
        mask[COMMIT_INDEX] = False
        legal = np.flatnonzero(mask)
        if len(legal) == 0:
            break
        weights = np.maximum(
            probabilities[step, legal], 1e-9
        )
        weights = weights / weights.sum()
        action = int(
            rng.choices(legal.tolist(), weights=weights.tolist())[0]
        )
        env.step(action)
        sequence.append(action)
    _, reward, _, _ = env.step(COMMIT_INDEX)
    return sequence, reward


def evaluate_sequence(
    sequence: list[int],
    config: JunctionSearchConfig,
) -> float:
    env = _env(config)
    env.reset()
    for action in sequence:
        env.step(action)
    _, reward, _, _ = env.step(COMMIT_INDEX)
    return reward


def decode_sequence(sequence: list[int]) -> list[dict[str, Any]]:
    decoded = []
    for action in sequence:
        site_index, entity_type = BUILD_ACTIONS[action]
        site = SITES[site_index]
        decoded.append(
            {
                "site": site_index,
                "x": site.x,
                "y": site.y,
                "type": entity_type.name,
            }
        )
    return decoded


def _update_probabilities(
    elites: list[list[int]],
    config: JunctionSearchConfig,
) -> np.ndarray:
    counts = np.zeros((HORIZON, ACTIONS), dtype=np.float64)
    for sequence in elites:
        for step, action in enumerate(sequence):
            counts[step, action] += 1.0
    return (counts + config.smoothing) / (
        len(elites) + config.smoothing * ACTIONS
    )


def run_cem(config: JunctionSearchConfig | None = None) -> dict[str, Any]:
    config = config or JunctionSearchConfig()
    rng = random.Random(config.seed)
    probabilities = np.full(
        (HORIZON, ACTIONS), 1.0 / ACTIONS, dtype=np.float64
    )
    best_reward = -1.0
    best_sequence: list[int] = []
    first_hit_episode: int | None = None
    first_hit_iteration: int | None = None
    episode = 0
    final_rewards: list[float] = []
    for iteration in range(config.iterations):
        population: list[tuple[list[int], float]] = []
        for _ in range(config.population):
            episode += 1
            sequence, reward = sample_sequence(probabilities, rng, config)
            population.append((sequence, reward))
            if reward == 36.0 and first_hit_episode is None:
                first_hit_episode = episode
                first_hit_iteration = iteration
            if reward > best_reward:
                best_reward = reward
                best_sequence = sequence
        population.sort(key=lambda item: item[1], reverse=True)
        elites = [sequence for sequence, _ in population[: config.elite]]
        probabilities = _update_probabilities(elites, config)
        final_rewards = [reward for _, reward in population]
    return {
        "best_reward": best_reward,
        "best_sequence": best_sequence,
        "best_decoded": decode_sequence(best_sequence),
        "first_hit_episode": first_hit_episode,
        "first_hit_iteration": first_hit_iteration,
        "episodes_evaluated": config.population * config.iterations,
        "final_mean": float(np.mean(final_rewards)),
        "final_36_fraction": float(
            np.mean([reward == 36.0 for reward in final_rewards])
        ),
    }


def run_random_search(
    config: JunctionSearchConfig | None = None,
) -> dict[str, Any]:
    config = config or JunctionSearchConfig()
    rng = random.Random(config.seed)
    probabilities = np.full(
        (HORIZON, ACTIONS), 1.0 / ACTIONS, dtype=np.float64
    )
    rewards: list[float] = []
    first_hit: int | None = None
    for episode in range(1, config.random_episodes + 1):
        _, reward = sample_sequence(probabilities, rng, config)
        rewards.append(reward)
        if reward == 36.0 and first_hit is None:
            first_hit = episode
    return {
        "episodes": config.random_episodes,
        "first_hit_episode": first_hit,
        "mean": float(np.mean(rewards)),
        "max": float(np.max(rewards)),
        "nonzero": int(sum(1 for reward in rewards if reward > 0)),
    }


def run_junction_search_audit(
    config: JunctionSearchConfig | None = None,
) -> dict[str, Any]:
    config = config or JunctionSearchConfig()
    cem = run_cem(config)
    random_search = run_random_search(config)
    gates = {
        "H1_search_valid": (
            cem["best_reward"] == 36.0 and bool(cem["best_sequence"])
        ),
        "H2_random_finds_ceiling": random_search["first_hit_episode"] is not None,
        "H3_cem_sample_efficiency": (
            cem["first_hit_episode"] is not None
            and random_search["first_hit_episode"] is not None
            and cem["first_hit_episode"] < random_search["first_hit_episode"]
        ),
        "H4_cem_reliability": cem["final_36_fraction"] >= 0.50,
        "H5_reported": True,
    }
    return {
        "experiment": JUNCTION_SEARCH_EXPERIMENT,
        "task": "factory.junction.control.v1",
        "config": asdict(config),
        "cem": cem,
        "random": random_search,
        "gates": gates,
        "positive": all(gates.values()),
        "audit_complete": (
            gates["H1_search_valid"]
            and gates["H2_random_finds_ceiling"]
            and gates["H5_reported"]
        ),
        "benchmark": "none; search baseline audit",
    }


def write_junction_search_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "junction_search_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    cem = report["cem"]
    random_search = report["random"]
    lines = [
        "# Junction control search efficiency audit",
        "",
        f"- CEM episodes: {cem['episodes_evaluated']}",
        f"- CEM best: {cem['best_reward']}",
        f"- CEM first 36: episode {cem['first_hit_episode']}",
        f"- CEM final mean: {cem['final_mean']:.2f}",
        f"- CEM final 36 fraction: {cem['final_36_fraction']:.3f}",
        f"- random first 36: episode {random_search['first_hit_episode']}",
        f"- random mean: {random_search['mean']:.2f}",
        "",
        "## Gates",
        "",
        "| Gate | Result |",
        "|---|---|",
    ]
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "junction_search_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
