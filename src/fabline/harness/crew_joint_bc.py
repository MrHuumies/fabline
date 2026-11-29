"""Centralized joint-action behavior cloning for sequential crews.

This is a method follow-up to the `factory-v0.6` challenge, not a new task. It
collects demonstrations from the scripted assigned policy on training seeds,
trains a joint-action classifier, and evaluates the learned policy on the
frozen test seeds.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.env.sequential_crew import (
    N_CREW_ACTIONS,
    SequentialCrewConfig,
    SequentialCrewEnv,
)
from fabline.harness.sequential_crew import (
    AssignedCrewPolicy,
    GreedyCrewPolicy,
    RandomCrewPolicy,
    SingleCrewPolicy,
    evaluate_policy,
)
from fabline.harness.stats import bootstrap_mean_ci
from fabline.worlds.factory.config import FactoryConfig

CREW_JOINT_BC_EXPERIMENT = "0114"


class JointActionBCPolicy:
    name = "joint_bc"

    def __init__(
        self,
        *,
        kind: str = "mlp",
        max_iter: int = 300,
        hidden: tuple[int, int] = (128, 128),
    ) -> None:
        self.kind = kind
        self.max_iter = max_iter
        self.hidden = hidden
        self.model: Any | None = None

    def fit(
        self,
        env: SequentialCrewEnv,
        *,
        episodes: int,
        seed_start: int,
    ) -> dict[str, Any]:
        teacher = AssignedCrewPolicy()
        features: list[np.ndarray] = []
        labels: list[int] = []
        collected = 0
        attempts = 0
        while collected < episodes:
            seed = seed_start + attempts
            attempts += 1
            if attempts > episodes * 10:
                raise RuntimeError("too many invalid crew layouts")
            try:
                env.reset(seed)
            except RuntimeError:
                continue
            done = False
            while not done:
                features.append(env.observe())
                first, second = teacher.act(env)
                labels.append(first * N_CREW_ACTIONS + second)
                _, _, terminated, truncated, _ = env.step((first, second))
                done = terminated or truncated
            collected += 1
        design = np.stack(features)
        target = np.asarray(labels, dtype=np.int64)
        if self.kind == "mlp":
            from sklearn.neural_network import MLPClassifier

            model = MLPClassifier(
                hidden_layer_sizes=self.hidden,
                max_iter=self.max_iter,
                random_state=0,
            )
        elif self.kind == "gbdt":
            from sklearn.ensemble import HistGradientBoostingClassifier

            model = HistGradientBoostingClassifier(
                max_iter=self.max_iter,
                random_state=0,
            )
        else:
            raise ValueError(f"unknown model kind {self.kind!r}")
        started = time.perf_counter()
        self.model = model.fit(design, target)
        return {
            "kind": self.kind,
            "rows": int(len(design)),
            "episodes": collected,
            "classes": int(len(np.unique(target))),
            "train_seconds": float(time.perf_counter() - started),
        }

    def act(self, env: SequentialCrewEnv) -> tuple[int, int]:
        if self.model is None:
            raise RuntimeError("joint BC policy is not fitted")
        probabilities = np.zeros(env.n_actions, dtype=np.float64)
        prediction = self.model.predict_proba(
            env.observe().reshape(1, -1)
        )[0]
        for label, probability in zip(
            self.model.classes_, prediction, strict=False
        ):
            probabilities[int(label)] = float(probability)
        legal = np.flatnonzero(env.joint_mask())
        action = int(legal[int(np.argmax(probabilities[legal]))])
        return divmod(action, N_CREW_ACTIONS)


@dataclass(frozen=True)
class CrewJointBCConfig:
    train_episodes: int = 300
    train_seed_start: int = 31_000
    eval_episodes: int = 5
    max_iter: int = 300
    hidden: tuple[int, int] = (128, 128)

    def __post_init__(self) -> None:
        if self.train_episodes <= 0 or self.eval_episodes <= 0:
            raise ValueError("episodes must be positive")
        if self.max_iter <= 0:
            raise ValueError("max_iter must be positive")


def _metrics(
    env: SequentialCrewEnv,
    policy: Any,
    seeds: tuple[int, ...],
    episodes: int,
) -> dict[str, Any]:
    rows = [
        evaluate_policy(env, policy, episodes=episodes, seed=seed)
        for seed in seeds
    ]
    scores = [value for row in rows for value in row.scores]
    successes = [value for row in rows for value in row.successes]
    repairs = [value for row in rows for value in row.repairs]
    steps = [value for row in rows for value in row.steps]
    return {
        "mean_score": float(np.mean(scores)),
        "score_ci": list(bootstrap_mean_ci(scores)),
        "success_rate": float(np.mean(successes)),
        "mean_repairs": float(np.mean(repairs)),
        "mean_steps": float(np.mean(steps)),
        "per_seed": [float(row.mean_score) for row in rows],
    }


def run_crew_joint_bc(
    config: FactoryConfig,
    crew: SequentialCrewConfig,
    *,
    seeds: tuple[int, ...] = (110150, 110151, 110152, 110153, 110154),
    cfg: CrewJointBCConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or CrewJointBCConfig()
    env = SequentialCrewEnv(config, crew)
    for seed in seeds:
        try:
            env.reset(seed)
        except RuntimeError as exc:
            raise RuntimeError(f"invalid crew seed {seed}: {exc}") from exc
    policy = JointActionBCPolicy(
        kind="mlp", max_iter=cfg.max_iter, hidden=cfg.hidden
    )
    model = policy.fit(
        env,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
    )
    results: dict[str, Any] = {}
    for name, factory in (
        ("single_crew", SingleCrewPolicy),
        ("greedy", GreedyCrewPolicy),
        ("assigned", AssignedCrewPolicy),
        ("random", lambda: RandomCrewPolicy(1)),
        ("joint_bc", lambda: policy),
    ):
        results[name] = _metrics(
            env, factory(), seeds, cfg.eval_episodes
        )
    results["joint_bc"]["model"] = model
    random_score = float(results["random"]["mean_score"])
    learned = results["joint_bc"]
    gates = {
        "H1_teacher_success": float(results["assigned"]["success_rate"])
        >= 0.60,
        "H2_learned_gap": float(learned["mean_score"])
        >= random_score + 10.0,
        "H3_learned_success": float(learned["success_rate"]) >= 0.60,
        "H4_cost_reported": "model" in learned,
    }
    return {
        "experiment": CREW_JOINT_BC_EXPERIMENT,
        "task": "factory.power.crew-sequential.v1",
        "benchmark": "factory-v0.6",
        "config": {
            "seeds": list(seeds),
            "eval_episodes": cfg.eval_episodes,
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "max_iter": cfg.max_iter,
            "hidden": list(cfg.hidden),
            "target_count": crew.target_count,
            "repair_ticks": crew.repair_ticks,
        },
        "results": results,
        "gates": gates,
        "negative": not (gates["H2_learned_gap"] and gates["H3_learned_success"]),
    }


def write_crew_joint_bc_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "crew_joint_bc_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Joint-action BC on sequential crews",
        "",
        f"- benchmark: `{report['benchmark']}`",
        f"- train episodes: {report['config']['train_episodes']} "
        f"(seed start {report['config']['train_seed_start']})",
        f"- eval seeds: {report['config']['seeds']}",
        f"- model: MLP {report['config']['hidden']}, "
        f"max_iter {report['config']['max_iter']}",
        "",
        "| policy | score | 95% CI | success | repairs |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.1f} "
            f"[{row['score_ci'][0]:.1f}, {row['score_ci'][1]:.1f}] | "
            f"{row['success_rate']:.2f} | {row['mean_repairs']:.2f} |"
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
    path = out / "crew_joint_bc_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
