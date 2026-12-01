"""Learned target assignment with scripted control on sequential crews.

The 0114 joint-action BC collapsed on the frozen ``factory-v0.6`` challenge.
This follow-up decomposes the policy: a pairwise classifier learns which failed
target each crew should pursue, while the existing scripted ``_pursue``
controller handles movement and repair. It isolates assignment/coordination from
low-level control; it is not an end-to-end policy.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.env.sequential_crew import (
    N_CREWS,
    SequentialCrewConfig,
    SequentialCrewEnv,
)
from fabline.harness.sequential_crew import (
    AssignedCrewPolicy,
    BehaviorClonedPolicy,
    GreedyCrewPolicy,
    RandomCrewPolicy,
    SingleCrewPolicy,
    _distinct_pair,
    _pool,
    _pursue,
    evaluate_policy,
    validate_seeds,
)
from fabline.worlds.factory.config import FactoryConfig

CREW_ASSIGNMENT_BC_EXPERIMENT = "0142"
CREW_SEQUENTIAL_TASK_ID = "factory.power.crew-sequential.v1"


@dataclass(frozen=True)
class CrewAssignmentBCConfig:
    train_episodes: int = 300
    train_seed_start: int = 31_000
    eval_episodes: int = 5
    max_iter: int = 200
    bc_episodes: int = 50
    bc_seed: int = 20_000

    def __post_init__(self) -> None:
        if self.train_episodes <= 0:
            raise ValueError("train_episodes must be positive")
        if self.eval_episodes <= 0:
            raise ValueError("eval_episodes must be positive")
        if self.max_iter <= 0:
            raise ValueError("max_iter must be positive")
        if self.bc_episodes <= 0:
            raise ValueError("bc_episodes must be positive")


def _pair_features(
    observation: np.ndarray,
    crew_index: int,
    target_index: int,
    target_count: int,
) -> np.ndarray:
    crew = np.zeros(N_CREWS, dtype=np.float32)
    crew[crew_index] = 1.0
    target = np.zeros(target_count, dtype=np.float32)
    target[target_index] = 1.0
    return np.concatenate([observation, crew, target])


class AssignmentBCPolicy:
    """Pairwise target scorer with a distinct-assignment decoder."""

    name = "assignment_bc"

    def __init__(self, max_iter: int = 200) -> None:
        self.max_iter = max_iter
        self.model: Any | None = None
        self.rows = 0
        self.positives = 0
        self.episodes = 0

    def fit(
        self,
        env: SequentialCrewEnv,
        *,
        episodes: int,
        seed_start: int,
    ) -> dict[str, Any]:
        from sklearn.ensemble import HistGradientBoostingClassifier

        teacher = AssignedCrewPolicy()
        features: list[np.ndarray] = []
        labels: list[int] = []
        collected = 0
        attempt = 0
        started = time.perf_counter()
        while collected < episodes:
            try:
                env.reset(seed_start + attempt)
            except RuntimeError:
                attempt += 1
                if attempt > episodes * 10:
                    raise RuntimeError(
                        "too many invalid crew layouts"
                    ) from None
                continue
            done = False
            while not done:
                failed = [
                    index
                    for index, target in enumerate(env.targets)
                    if target.failed
                ]
                first, second = _distinct_pair(env, failed)
                observation = env.observe()
                target_count = len(env.targets)
                for crew_index, target_index in (
                    (0, first),
                    (1, second),
                ):
                    if target_index is None:
                        continue
                    for candidate in failed:
                        features.append(
                            _pair_features(
                                observation,
                                crew_index,
                                candidate,
                                target_count,
                            )
                        )
                        labels.append(
                            1 if candidate == target_index else 0
                        )
                _, _, terminated, truncated, _ = env.step(
                    teacher.act(env)
                )
                done = terminated or truncated
            collected += 1
            attempt += 1
        design = np.stack(features)
        target = np.asarray(labels, dtype=np.int64)
        if len(np.unique(target)) < 2:
            raise RuntimeError(
                "assignment BC needs both positive and negative pairs"
            )
        model = HistGradientBoostingClassifier(
            max_iter=self.max_iter,
            random_state=0,
        )
        model.fit(design, target)
        self.model = model
        self.rows = int(len(design))
        self.positives = int(target.sum())
        self.episodes = collected
        return {
            "kind": "hist_gradient_boosting",
            "rows": self.rows,
            "positives": self.positives,
            "episodes": collected,
            "classes": int(len(np.unique(target))),
            "max_iter": self.max_iter,
            "train_seconds": float(time.perf_counter() - started),
        }

    def _probabilities(
        self,
        env: SequentialCrewEnv,
        failed: list[int],
    ) -> np.ndarray:
        if self.model is None:
            raise RuntimeError("assignment BC policy is not fitted")
        observation = env.observe()
        target_count = len(env.targets)
        design = np.stack(
            [
                _pair_features(
                    observation,
                    crew_index,
                    target_index,
                    target_count,
                )
                for crew_index in range(N_CREWS)
                for target_index in failed
            ]
        )
        raw = self.model.predict_proba(design)
        positive = np.zeros(len(design), dtype=np.float64)
        for column, label in enumerate(self.model.classes_):
            if int(label) == 1:
                positive = raw[:, column]
                break
        return positive.reshape(N_CREWS, len(failed))

    def _assignment(
        self,
        probabilities: np.ndarray,
        failed: list[int],
    ) -> tuple[int, int]:
        if len(failed) == 1:
            return failed[0], failed[0]
        best = (-float("inf"), 0, 0)
        for first in range(len(failed)):
            for second in range(len(failed)):
                if first == second:
                    continue
                value = float(
                    probabilities[0, first] + probabilities[1, second]
                )
                if value > best[0]:
                    best = (value, first, second)
        return failed[best[1]], failed[best[2]]

    def act(self, env: SequentialCrewEnv) -> tuple[int, int]:
        failed = [
            index
            for index, target in enumerate(env.targets)
            if target.failed
        ]
        if not failed:
            return 4, 4
        probabilities = self._probabilities(env, failed)
        first, second = self._assignment(probabilities, failed)
        actions: list[int] = []
        for crew_index, target_index in ((0, first), (1, second)):
            action = _pursue(env, crew_index, target_index)
            if not env.action_mask(crew_index)[action]:
                action = 4
            actions.append(action)
        return actions[0], actions[1]


def run_crew_assignment_bc(
    config: FactoryConfig,
    crew: SequentialCrewConfig | None = None,
    *,
    seeds: tuple[int, ...] = (110150, 110151, 110152, 110153, 110154),
    cfg: CrewAssignmentBCConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or CrewAssignmentBCConfig()
    crew = crew or SequentialCrewConfig()
    env = SequentialCrewEnv(config, crew)
    validate_seeds(
        env,
        tuple(
            seed + episode
            for seed in seeds
            for episode in range(cfg.eval_episodes)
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
                    episodes=cfg.eval_episodes,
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
                episodes=cfg.eval_episodes,
                seed=seed,
            )
            for seed in seeds
        ]
    )
    bc = BehaviorClonedPolicy()
    bc_started = time.perf_counter()
    bc.fit(env, episodes=cfg.bc_episodes, seed=cfg.bc_seed)
    results["bc"] = _pool(
        [
            evaluate_policy(
                env,
                bc,
                episodes=cfg.eval_episodes,
                seed=seed,
            )
            for seed in seeds
        ]
    )
    results["bc"]["model"] = {
        "episodes": cfg.bc_episodes,
        "train_seconds": float(time.perf_counter() - bc_started),
    }
    policy = AssignmentBCPolicy(max_iter=cfg.max_iter)
    meta = policy.fit(
        env,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
    )
    results["assignment_bc"] = _pool(
        [
            evaluate_policy(
                env,
                policy,
                episodes=cfg.eval_episodes,
                seed=seed,
            )
            for seed in seeds
        ]
    )
    results["assignment_bc"]["model"] = meta
    random_score = float(results["random"]["mean_score"])
    bc_score = float(results["bc"]["mean_score"])
    learned_score = float(results["assignment_bc"]["mean_score"])
    learned_success = float(results["assignment_bc"]["success_rate"])
    gates = {
        "H1_teacher_success": float(
            results["assigned"]["success_rate"]
        )
        >= 0.60,
        "H2_learned_gap": learned_score >= random_score + 10.0,
        "H3_learned_success": learned_success >= 0.60,
        "H4_beats_bc": learned_score >= bc_score + 10.0,
        "H5_cost_reported": bool(
            meta["rows"] > 0
            and meta["episodes"] > 0
            and meta["train_seconds"] > 0.0
        ),
    }
    return {
        "experiment": CREW_ASSIGNMENT_BC_EXPERIMENT,
        "task": CREW_SEQUENTIAL_TASK_ID,
        "config": {
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "eval_episodes": cfg.eval_episodes,
            "max_iter": cfg.max_iter,
            "bc_episodes": cfg.bc_episodes,
            "seeds": list(seeds),
        },
        "results": results,
        "gates": gates,
        "negative": not all(gates.values()),
    }


def write_crew_assignment_bc_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "crew_assignment_bc_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Learned assignment with scripted control",
        "",
        f"- train episodes: {report['config']['train_episodes']}",
        f"- evaluation seeds: {report['config']['seeds']}",
        f"- evaluation episodes per seed: {report['config']['eval_episodes']}",
        "",
        "| policy | score | success | repairs |",
        "|---|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.2f} | "
            f"{row['success_rate']:.2f} | "
            f"{row['mean_repairs']:.2f} |"
        )
    lines.extend(
        [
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
    path = out / "crew_assignment_bc_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
