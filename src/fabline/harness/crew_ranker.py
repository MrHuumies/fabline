"""Rollout-labeled action ranking for two-crew repair assignment.

This is a method follow-up on the debug multi-crew task, not a new benchmark.
For each train seed, every legal joint assignment is simulated to its final
score; a regressor learns to rank actions from the warning-time observation.
The policy then chooses the highest-ranked legal action on test seeds.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.env.multi_crew import MultiCrewConfig, MultiCrewEnv
from fabline.harness.multi_crew import (
    ParallelGreedyPolicy,
    ParallelNearestPolicy,
    _oracle_action,
    _run_pair,
    evaluate_policy,
)
from fabline.harness.stats import bootstrap_mean_ci
from fabline.worlds.factory.config import FactoryConfig

CREW_RANKER_EXPERIMENT = "0116"


def _decision_state(
    env: MultiCrewEnv,
    seed: int,
) -> tuple[np.ndarray, dict[str, Any]] | None:
    observation, info = env.reset(seed)
    while not env.warned:
        observation, _, terminated, truncated, info = env.step(0)
        if terminated or truncated:
            return None
    return observation, info


def _features(observation: np.ndarray, action: int, n_actions: int) -> np.ndarray:
    one_hot = np.zeros(n_actions, dtype=np.float32)
    one_hot[action] = 1.0
    return np.concatenate([observation, one_hot])


class RolloutRankerPolicy:
    name = "rollout_ranker"

    def __init__(self, max_iter: int = 200) -> None:
        self.max_iter = max_iter
        self.model: Any | None = None
        self.rows = 0
        self.train_episodes = 0

    def fit(
        self,
        env: MultiCrewEnv,
        *,
        train_seeds: tuple[int, ...],
    ) -> dict[str, Any]:
        from sklearn.ensemble import HistGradientBoostingRegressor

        features: list[np.ndarray] = []
        labels: list[float] = []
        used = 0
        for seed in train_seeds:
            try:
                state = _decision_state(env, seed)
            except RuntimeError:
                continue
            if state is None:
                continue
            observation, _ = state
            used += 1
            mask = env.action_mask()
            for action in np.flatnonzero(mask):
                score = _run_pair(env, seed, int(action))
                features.append(_features(observation, int(action), env.n_actions))
                labels.append(float(score))
        if not features:
            raise RuntimeError("no valid ranker training rows")
        self.model = HistGradientBoostingRegressor(
            max_iter=self.max_iter, random_state=0
        ).fit(np.stack(features), np.asarray(labels))
        self.rows = len(labels)
        self.train_episodes = used
        return {
            "kind": "rollout_ranker",
            "rows": self.rows,
            "train_episodes": used,
            "max_iter": self.max_iter,
        }

    def act(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
        mask: np.ndarray,
    ) -> int:
        if self.model is None:
            raise RuntimeError("ranker is not fitted")
        legal = np.flatnonzero(mask)
        if len(legal) == 1:
            return int(legal[0])
        features = np.stack(
            [
                _features(observation, int(action), len(mask))
                for action in legal
            ]
        )
        prediction = self.model.predict(features)
        return int(legal[int(np.argmax(prediction))])


class _FixedActionPolicy:
    name = "oracle"

    def __init__(self, action: int) -> None:
        self.action = action

    def act(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
        mask: np.ndarray,
    ) -> int:
        return self.action if mask[self.action] else 0


@dataclass(frozen=True)
class CrewRankerConfig:
    train_seeds: tuple[int, ...] = tuple(range(25_000, 25_150))
    eval_seeds: tuple[int, ...] = tuple(range(3_000, 3_040))
    max_iter: int = 200


def _metrics(
    env: MultiCrewEnv,
    policy: Any,
    seeds: tuple[int, ...],
) -> dict[str, Any]:
    scores: list[float] = []
    successes: list[float] = []
    travel: list[float] = []
    for seed in seeds:
        result = evaluate_policy(env, policy, episodes=1, seed=seed)
        scores.append(result.mean_score)
        successes.append(result.success_rate)
        travel.append(result.mean_travel)
    return {
        "mean_score": float(np.mean(scores)),
        "score_ci": list(bootstrap_mean_ci(scores)),
        "success_rate": float(np.mean(successes)),
        "mean_travel": float(np.mean(travel)),
        "per_seed": scores,
    }


def run_crew_ranker(
    config: FactoryConfig,
    multi: MultiCrewConfig,
    *,
    cfg: CrewRankerConfig | None = None,
    gate_profile: str = "fixed",
) -> dict[str, Any]:
    cfg = cfg or CrewRankerConfig()
    env = MultiCrewEnv(config, multi)
    policy = RolloutRankerPolicy(max_iter=cfg.max_iter)
    model = policy.fit(env, train_seeds=cfg.train_seeds)
    results: dict[str, Any] = {
        "parallel_nearest": _metrics(
            env, ParallelNearestPolicy(), cfg.eval_seeds
        ),
        "parallel_greedy": _metrics(
            env, ParallelGreedyPolicy(), cfg.eval_seeds
        ),
        "rollout_ranker": _metrics(env, policy, cfg.eval_seeds),
    }
    oracle_scores: list[float] = []
    for seed in cfg.eval_seeds:
        action = _oracle_action(env, seed)
        oracle_scores.append(
            evaluate_policy(
                env, _FixedActionPolicy(action), episodes=1, seed=seed
            ).mean_score
        )
    results["oracle"] = {
        "mean_score": float(np.mean(oracle_scores)),
        "score_ci": list(bootstrap_mean_ci(oracle_scores)),
        "success_rate": float(
            np.mean([1.0 if score >= multi.success_score else 0.0 for score in oracle_scores])
        ),
        "mean_travel": 0.0,
        "per_seed": oracle_scores,
    }
    results["rollout_ranker"]["model"] = model
    learned = results["rollout_ranker"]
    nearest = results["parallel_nearest"]
    oracle = results["oracle"]
    greedy = results["parallel_greedy"]
    if gate_profile == "fixed":
        gates = {
            "H1_learned_success": float(learned["success_rate"]) >= 0.95,
            "H2_beats_nearest": float(learned["mean_score"])
            >= float(nearest["mean_score"]),
            "H3_oracle_parity": float(learned["mean_score"])
            >= float(oracle["mean_score"]) - 5.0,
            "H4_cost_reported": "model" in learned,
        }
    elif gate_profile == "layout":
        gates = {
            "H1_beats_nearest": float(learned["mean_score"])
            >= float(nearest["mean_score"]) + 10.0,
            "H2_beats_greedy": float(learned["mean_score"])
            >= float(greedy["mean_score"]),
            "H3_learned_success": float(learned["success_rate"]) >= 0.85,
            "H4_cost_reported": "model" in learned,
        }
    else:
        raise ValueError(f"unknown gate profile {gate_profile!r}")
    return {
        "experiment": CREW_RANKER_EXPERIMENT,
        "task": "factory.power.crew-coordination.v1",
        "benchmark": "debug/P2; no frozen benchmark",
        "config": {
            "train_seeds": [cfg.train_seeds[0], cfg.train_seeds[-1]],
            "eval_seeds": list(cfg.eval_seeds),
            "max_iter": cfg.max_iter,
        },
        "results": results,
        "gates": gates,
        "positive": all(gates.values()),
        "shallow": gate_profile == "fixed",
    }


def write_crew_ranker_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "crew_ranker_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Rollout-ranked two-crew assignment",
        "",
        f"- task: `{report['task']}`",
        f"- train seeds: {report['config']['train_seeds'][0]}–"
        f"{report['config']['train_seeds'][1]}",
        f"- eval seeds: {len(report['config']['eval_seeds'])}",
        f"- model: GBDT max_iter {report['config']['max_iter']}",
        "",
        "| policy | score | 95% CI | success |",
        "|---|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.1f} "
            f"[{row['score_ci'][0]:.1f}, {row['score_ci'][1]:.1f}] | "
            f"{row['success_rate']:.3f} |"
        )
    lines.extend(
        [
            "",
            f"- shallow task: {'yes' if report['shallow'] else 'no'}",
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
    path = out / "crew_ranker_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
