"""Centralized rollout critic over initial shared-bay assignments.

The critic ranks the 60 distinct initial three-crew assignments by predicted
final score. Movement, repair, and the slot clamp remain scripted.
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
    _nearest_target,
    _pool,
    _pursue,
    _slot_actions,
    evaluate_policy,
    validate_seeds,
)
from fabline.harness.edge_recovery import _frozen_world_hash
from fabline.worlds.factory.config import FactoryConfig

SHARED_CRITIC_EXPERIMENT = "0153"
ASSIGNMENT_HYBRID_REFERENCE = 46.0


@dataclass(frozen=True)
class SharedCriticConfig:
    train_seeds: int = 150
    train_seed_start: int = 31_000
    eval_episodes: int = 5
    max_iter: int = 200
    hybrid_reference: float = ASSIGNMENT_HYBRID_REFERENCE

    def __post_init__(self) -> None:
        if self.train_seeds <= 0:
            raise ValueError("train_seeds must be positive")
        if self.eval_episodes <= 0:
            raise ValueError("eval_episodes must be positive")
        if self.max_iter <= 0:
            raise ValueError("max_iter must be positive")
        if self.hybrid_reference < 0:
            raise ValueError("hybrid_reference must be non-negative")


def _assignments(target_count: int = 5) -> list[tuple[int, int, int]]:
    return [
        (int(item[0]), int(item[1]), int(item[2]))
        for item in itertools.permutations(range(target_count), N_CREWS)
    ]


def _features(
    env: SharedSequentialCrewEnv,
    assignment: tuple[int, int, int],
) -> np.ndarray:
    observation = env.observe()
    target_count = len(env.targets)
    one_hot = np.zeros((N_CREWS, target_count), dtype=np.float32)
    distances = []
    for crew_index, target_index in enumerate(assignment):
        one_hot[crew_index, target_index] = 1.0
        distances.append(
            env.distance(
                env.positions[crew_index],
                env.targets[target_index],
            )
            / max(1, env.world.state.width + env.world.state.height)
        )
    failed = np.asarray(
        [1.0 if target.failed else 0.0 for target in env.targets],
        dtype=np.float32,
    )
    return np.concatenate(
        [observation, one_hot.reshape(-1), np.asarray(distances), failed]
    )


class FixedAssignmentPolicy:
    name = "fixed_assignment"

    def __init__(self, assignment: tuple[int, int, int]) -> None:
        self.assignment: list[int | None] = list(assignment)

    def act(
        self, env: SharedSequentialCrewEnv
    ) -> tuple[int, int, int]:
        failed = [
            index
            for index, target in enumerate(env.targets)
            if target.failed
        ]
        for crew_index in range(N_CREWS):
            target = self.assignment[crew_index]
            if target is not None and env.targets[target].failed:
                continue
            used = {
                item
                for item in self.assignment
                if item is not None
            }
            candidates = [
                item for item in failed if item not in used
            ] or failed
            self.assignment[crew_index] = (
                _nearest_target(env, crew_index, candidates)
                if candidates
                else None
            )
        actions = [
            4
            if target is None
            else _pursue(env, crew_index, target)
            for crew_index, target in enumerate(self.assignment)
        ]
        actions = _slot_actions(env, actions)
        joint = actions[0] * 36 + actions[1] * 6 + actions[2]
        if not env.joint_mask()[joint]:
            return 4, 4, 4
        return actions[0], actions[1], actions[2]


class CriticPolicy:
    name = "assignment_critic"

    def __init__(self, model: Any) -> None:
        self.model = model
        self.inner: FixedAssignmentPolicy | None = None
        self.seed: int | None = None

    def _choose(
        self, env: SharedSequentialCrewEnv
    ) -> FixedAssignmentPolicy:
        assignments = _assignments(len(env.targets))
        features = np.stack(
            [_features(env, assignment) for assignment in assignments]
        )
        prediction = self.model.predict(features)
        assignment = assignments[int(np.argmax(prediction))]
        return FixedAssignmentPolicy(assignment)

    def act(
        self, env: SharedSequentialCrewEnv
    ) -> tuple[int, int, int]:
        if (
            self.inner is None
            or self.seed != env.seed
            or env.steps == 0
        ):
            self.inner = self._choose(env)
            self.seed = env.seed
        return self.inner.act(env)


def _run_assignment(
    env: SharedSequentialCrewEnv,
    assignment: tuple[int, int, int],
    seed: int,
) -> float:
    env.reset(seed)
    policy = FixedAssignmentPolicy(assignment)
    done = False
    info: dict[str, Any] = {}
    while not done:
        _, _, terminated, truncated, info = env.step(policy.act(env))
        done = terminated or truncated
    return float(info["score"])


def _train_critic(
    env: SharedSequentialCrewEnv,
    cfg: SharedCriticConfig,
) -> tuple[Any, dict[str, Any]]:
    from sklearn.ensemble import HistGradientBoostingRegressor

    assignments = _assignments(len(env.targets))
    features: list[np.ndarray] = []
    labels: list[float] = []
    used = 0
    attempt = 0
    started = time.perf_counter()
    while used < cfg.train_seeds:
        seed = cfg.train_seed_start + attempt
        try:
            env.reset(seed)
        except RuntimeError:
            attempt += 1
            if attempt > cfg.train_seeds * 10:
                raise RuntimeError(
                    "too many invalid shared-crew layouts"
                ) from None
            continue
        for assignment in assignments:
            features.append(_features(env, assignment))
            labels.append(_run_assignment(env, assignment, seed))
        used += 1
        attempt += 1
    design = np.stack(features)
    target = np.asarray(labels, dtype=np.float64)
    model = HistGradientBoostingRegressor(
        max_iter=cfg.max_iter,
        random_state=0,
    )
    model.fit(design, target)
    return model, {
        "rows": int(len(design)),
        "seeds": used,
        "assignments": len(assignments),
        "max_iter": cfg.max_iter,
        "label_mean": float(target.mean()),
        "train_seconds": float(time.perf_counter() - started),
    }


def run_shared_critic(
    config: FactoryConfig,
    crew: SharedSequentialCrewConfig | None = None,
    *,
    seeds: tuple[int, ...] = (110150, 110151, 110152, 110153, 110154),
    cfg: SharedCriticConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or SharedCriticConfig()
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
    model, meta = _train_critic(env, cfg)
    after = _frozen_world_hash()
    results["assignment_critic"] = _pool(
        [
            evaluate_policy(
                env,
                CriticPolicy(model),
                episodes=cfg.eval_episodes,
                seed=seed,
            )
            for seed in seeds
        ]
    )
    results["assignment_critic"]["model"] = meta
    learned = float(results["assignment_critic"]["mean_score"])
    random_score = float(results["random"]["mean_score"])
    assigned_score = float(results["assigned"]["mean_score"])
    gates = {
        "H1_teacher_success": float(
            results["assigned"]["success_rate"]
        )
        >= 0.60,
        "H2_critic_gap": learned >= random_score + 10.0,
        "H3_critic_success": float(
            results["assignment_critic"]["success_rate"]
        )
        >= 0.60,
        "H4_beats_assignment_hybrid": learned
        >= cfg.hybrid_reference + 10.0,
        "H5_approaches_assigned": learned >= 0.75 * assigned_score,
        "H6_cost_replay": bool(
            meta["rows"] > 0
            and meta["seeds"] > 0
            and meta["train_seconds"] > 0.0
            and before == after
        ),
    }
    return {
        "experiment": SHARED_CRITIC_EXPERIMENT,
        "task": "factory.power.crew-shared-sequential.v1",
        "config": {
            "train_seeds": cfg.train_seeds,
            "train_seed_start": cfg.train_seed_start,
            "eval_episodes": cfg.eval_episodes,
            "max_iter": cfg.max_iter,
            "hybrid_reference": cfg.hybrid_reference,
            "seeds": list(seeds),
        },
        "results": results,
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_shared_critic_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "shared_critic_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Centralized assignment critic on the shared bay",
        "",
        f"- training seeds: {report['config']['train_seeds']}",
        f"- training rows: {report['results']['assignment_critic']['model']['rows']}",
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
    path = out / "shared_critic_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
