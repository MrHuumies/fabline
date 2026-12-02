"""Learned target assignment with scripted slot-aware control.

The 0150 factored BC failed to coordinate the shared repair bay. This hybrid
learns only which target each crew pursues; movement, repair, and the slot
clamp stay scripted. It is not end-to-end control.
"""

from __future__ import annotations

import itertools
import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.env.crew_shared_sequential import (
    N_CREWS,
    SharedSequentialCrewConfig,
    SharedSequentialCrewEnv,
)
from fabline.harness.crew_shared_sequential import (
    AssignedCrewPolicy,
    GreedyCrewPolicy,
    RandomCrewPolicy,
    SingleCrewPolicy,
    _assignment,
    _pool,
    _pursue,
    _slot_actions,
    evaluate_policy,
    validate_seeds,
)
from fabline.harness.edge_recovery import _frozen_world_hash
from fabline.worlds.factory.config import FactoryConfig

SHARED_ASSIGNMENT_EXPERIMENT = "0151"
FACTORED_BC_REFERENCE = 23.6


@dataclass(frozen=True)
class SharedAssignmentConfig:
    train_episodes: int = 300
    train_seed_start: int = 31_000
    eval_episodes: int = 5
    max_iter: int = 200
    factored_reference: float = FACTORED_BC_REFERENCE

    def __post_init__(self) -> None:
        if self.train_episodes <= 0:
            raise ValueError("train_episodes must be positive")
        if self.eval_episodes <= 0:
            raise ValueError("eval_episodes must be positive")
        if self.max_iter <= 0:
            raise ValueError("max_iter must be positive")
        if self.factored_reference < 0:
            raise ValueError("factored_reference must be non-negative")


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


class SharedAssignmentPolicy:
    name = "assignment_bc"

    def __init__(self, max_iter: int = 200) -> None:
        self.max_iter = max_iter
        self.model: Any | None = None
        self.rows = 0
        self.positives = 0
        self.episodes = 0

    def fit(
        self,
        env: SharedSequentialCrewEnv,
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
                        "too many invalid shared-crew layouts"
                    ) from None
                continue
            done = False
            while not done:
                failed = [
                    index
                    for index, target in enumerate(env.targets)
                    if target.failed
                ]
                assignment = _assignment(env, failed)
                observation = env.observe()
                target_count = len(env.targets)
                for crew_index, target_index in enumerate(assignment):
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
            "kind": "pairwise_shared_assignment",
            "rows": self.rows,
            "positives": self.positives,
            "episodes": collected,
            "max_iter": self.max_iter,
            "train_seconds": float(time.perf_counter() - started),
        }

    def _probabilities(
        self,
        env: SharedSequentialCrewEnv,
        failed: list[int],
    ) -> np.ndarray:
        if self.model is None:
            raise RuntimeError("assignment policy is not fitted")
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

    def _decode(
        self,
        probabilities: np.ndarray,
        failed: list[int],
    ) -> tuple[int | None, ...]:
        choices: list[int | None] = [*failed, None]
        best: tuple[float, tuple[int | None, ...]] = (
            -float("inf"),
            (None, None, None),
        )
        for combination in itertools.product(choices, repeat=N_CREWS):
            assigned = [
                target for target in combination if target is not None
            ]
            if len(failed) >= 3 and len(set(assigned)) != len(assigned):
                continue
            if len(failed) == 2 and (
                len(assigned) > 2
                or len(set(assigned)) != len(assigned)
            ):
                continue
            score = 0.0
            for crew_index, target_index in enumerate(combination):
                if target_index is None:
                    continue
                score += float(
                    probabilities[
                        crew_index, failed.index(target_index)
                    ]
                )
            if score > best[0]:
                best = (score, combination)
        return best[1]

    def act(
        self, env: SharedSequentialCrewEnv
    ) -> tuple[int, int, int]:
        failed = [
            index
            for index, target in enumerate(env.targets)
            if target.failed
        ]
        if not failed:
            return 4, 4, 4
        probabilities = self._probabilities(env, failed)
        assignment = self._decode(probabilities, failed)
        actions = [
            4 if target is None else _pursue(env, crew_index, target)
            for crew_index, target in enumerate(assignment)
        ]
        actions = _slot_actions(env, actions)
        joint = actions[0] * 36 + actions[1] * 6 + actions[2]
        if not env.joint_mask()[joint]:
            return 4, 4, 4
        return actions[0], actions[1], actions[2]


def run_shared_assignment(
    config: FactoryConfig,
    crew: SharedSequentialCrewConfig | None = None,
    *,
    seeds: tuple[int, ...] = (110150, 110151, 110152, 110153, 110154),
    cfg: SharedAssignmentConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or SharedAssignmentConfig()
    crew = crew or SharedSequentialCrewConfig()
    env = SharedSequentialCrewEnv(config, crew)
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
    before = _frozen_world_hash()
    policy = SharedAssignmentPolicy(max_iter=cfg.max_iter)
    meta = policy.fit(
        env,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
    )
    after = _frozen_world_hash()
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
    learned = float(results["assignment_bc"]["mean_score"])
    random_score = float(results["random"]["mean_score"])
    single_score = float(results["single_crew"]["mean_score"])
    gates = {
        "H1_teacher_success": float(
            results["assigned"]["success_rate"]
        )
        >= 0.60,
        "H2_learned_gap": learned >= random_score + 10.0,
        "H3_learned_success": float(
            results["assignment_bc"]["success_rate"]
        )
        >= 0.60,
        "H4_beats_single": learned >= single_score + 10.0,
        "H5_beats_factored_bc": learned
        >= cfg.factored_reference + 10.0,
        "H6_cost_replay": bool(
            meta["rows"] > 0
            and meta["episodes"] > 0
            and meta["train_seconds"] > 0.0
            and before == after
        ),
    }
    return {
        "experiment": SHARED_ASSIGNMENT_EXPERIMENT,
        "task": "factory.power.crew-shared-sequential.v1",
        "config": {
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "eval_episodes": cfg.eval_episodes,
            "max_iter": cfg.max_iter,
            "factored_reference": cfg.factored_reference,
            "seeds": list(seeds),
        },
        "results": results,
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_shared_assignment_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "shared_assignment_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Learned assignment on the shared repair bay",
        "",
        f"- train episodes: {report['config']['train_episodes']}",
        f"- evaluation seeds: {report['config']['seeds']}",
        f"- factored BC reference: {report['config']['factored_reference']}",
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
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "shared_assignment_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
