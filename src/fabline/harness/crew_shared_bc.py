"""Factored per-crew behavior cloning for the shared repair bay.

One shared six-action classifier is conditioned on a crew one-hot. Repair
actions are clamped to the shared slot at execution. This is a method baseline
on the Phase-1 task, not a new task.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.env.crew_shared_sequential import (
    N_CREW_ACTIONS,
    N_CREWS,
    SharedSequentialCrewConfig,
    SharedSequentialCrewEnv,
)
from fabline.harness.crew_shared_sequential import (
    AssignedCrewPolicy,
    GreedyCrewPolicy,
    RandomCrewPolicy,
    SingleCrewPolicy,
    _pool,
    evaluate_policy,
    validate_seeds,
)
from fabline.harness.edge_recovery import _frozen_world_hash
from fabline.worlds.factory.config import FactoryConfig

SHARED_BC_EXPERIMENT = "0150"


@dataclass(frozen=True)
class SharedBCConfig:
    train_episodes: int = 300
    train_seed_start: int = 31_000
    eval_episodes: int = 5
    max_iter: int = 200

    def __post_init__(self) -> None:
        if self.train_episodes <= 0:
            raise ValueError("train_episodes must be positive")
        if self.eval_episodes <= 0:
            raise ValueError("eval_episodes must be positive")
        if self.max_iter <= 0:
            raise ValueError("max_iter must be positive")


def _features(
    observation: np.ndarray,
    crew_index: int,
) -> np.ndarray:
    one_hot = np.zeros(N_CREWS, dtype=np.float32)
    one_hot[crew_index] = 1.0
    return np.concatenate([observation, one_hot])


class FactoredCrewBCPolicy:
    name = "factored_bc"

    def __init__(self, max_iter: int = 200) -> None:
        self.max_iter = max_iter
        self.model: Any | None = None
        self.rows = 0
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
                observation = env.observe()
                action = teacher.act(env)
                for crew_index in range(N_CREWS):
                    features.append(
                        _features(observation, crew_index)
                    )
                    labels.append(action[crew_index])
                _, _, terminated, truncated, _ = env.step(action)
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
        self.episodes = collected
        return {
            "kind": "factored_hist_gradient_boosting",
            "rows": self.rows,
            "episodes": collected,
            "classes": int(len(np.unique(target))),
            "max_iter": self.max_iter,
            "train_seconds": float(time.perf_counter() - started),
        }

    def act(
        self, env: SharedSequentialCrewEnv
    ) -> tuple[int, int, int]:
        if self.model is None:
            raise RuntimeError("factored BC policy is not fitted")
        observation = env.observe()
        actions: list[int] = []
        for crew_index in range(N_CREWS):
            design = _features(
                observation, crew_index
            ).reshape(1, -1)
            raw = self.model.predict_proba(design)[0]
            scores = np.zeros(N_CREW_ACTIONS, dtype=np.float64)
            for column, label in enumerate(self.model.classes_):
                scores[int(label)] = raw[column]
            legal = np.flatnonzero(env.action_mask(crew_index))
            actions.append(int(legal[int(np.argmax(scores[legal]))]))
        repairs = [
            index for index, action in enumerate(actions) if action == 5
        ]
        for index in repairs[env.crew.repair_slots :]:
            actions[index] = 4
        joint = actions[0] * 36 + actions[1] * 6 + actions[2]
        if not env.joint_mask()[joint]:
            return 4, 4, 4
        return actions[0], actions[1], actions[2]


def run_shared_bc(
    config: FactoryConfig,
    crew: SharedSequentialCrewConfig | None = None,
    *,
    seeds: tuple[int, ...] = (110150, 110151, 110152, 110153, 110154),
    cfg: SharedBCConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or SharedBCConfig()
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
    policy = FactoredCrewBCPolicy(max_iter=cfg.max_iter)
    meta = policy.fit(
        env,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
    )
    after = _frozen_world_hash()
    results["factored_bc"] = _pool(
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
    results["factored_bc"]["model"] = meta
    learned = float(results["factored_bc"]["mean_score"])
    random_score = float(results["random"]["mean_score"])
    single_score = float(results["single_crew"]["mean_score"])
    gates = {
        "H1_teacher_success": float(
            results["assigned"]["success_rate"]
        )
        >= 0.60,
        "H2_learned_gap": learned >= random_score + 10.0,
        "H3_learned_success": float(
            results["factored_bc"]["success_rate"]
        )
        >= 0.60,
        "H4_beats_single": learned >= single_score,
        "H5_cost_reported": bool(
            meta["rows"] > 0
            and meta["episodes"] > 0
            and meta["train_seconds"] > 0.0
        ),
        "H6_replay": before == after,
    }
    return {
        "experiment": SHARED_BC_EXPERIMENT,
        "task": "factory.power.crew-shared-sequential.v1",
        "config": {
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "eval_episodes": cfg.eval_episodes,
            "max_iter": cfg.max_iter,
            "seeds": list(seeds),
        },
        "results": results,
        "gates": gates,
        "negative": not all(gates.values()),
    }


def write_shared_bc_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "shared_bc_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Factored BC on the shared repair bay",
        "",
        f"- train episodes: {report['config']['train_episodes']}",
        f"- evaluation seeds: {report['config']['seeds']}",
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
    path = out / "shared_bc_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
