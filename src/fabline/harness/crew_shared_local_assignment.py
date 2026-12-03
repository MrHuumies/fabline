"""Learned local assignment for the Phase 2a shared repair bay."""

from __future__ import annotations

import itertools
import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.env.crew_shared_local import (
    LocalViewSharedCrewEnv,
    SharedLocalCrewConfig,
)
from fabline.harness.crew_shared_local import (
    LocalAssignedPolicy,
    LocalGreedyPolicy,
    LocalSinglePolicy,
)
from fabline.harness.crew_shared_local_movement import _local_targets
from fabline.harness.crew_shared_sequential import (
    AssignedCrewPolicy,
    RandomCrewPolicy,
    _assignment,
    _pool,
    _pursue,
    _slot_actions,
    evaluate_policy,
    validate_seeds,
)
from fabline.harness.edge_recovery import _frozen_world_hash
from fabline.worlds.factory.config import FactoryConfig

SHARED_LOCAL_ASSIGNMENT_EXPERIMENT = "0161"


@dataclass(frozen=True)
class SharedLocalAssignmentConfig:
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
    env: LocalViewSharedCrewEnv,
    crew_index: int,
    target_index: int,
) -> np.ndarray:
    crew = np.zeros(3, dtype=np.float32)
    crew[crew_index] = 1.0
    target = np.zeros(len(env.targets), dtype=np.float32)
    target[target_index] = 1.0
    return np.concatenate([env.observe(), crew, target])


class LocalAssignmentPolicy:
    name = "local_assignment"

    def __init__(self, model: Any) -> None:
        self.model = model

    def fit(
        self,
        env: LocalViewSharedCrewEnv,
        *,
        episodes: int,
        seed_start: int,
        max_iter: int,
    ) -> dict[str, Any]:
        from sklearn.ensemble import HistGradientBoostingClassifier

        teacher = LocalAssignedPolicy()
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
                        "too many invalid local-crew layouts"
                    ) from None
                continue
            done = False
            while not done:
                known = env.known_targets()
                failed = [
                    index for index in known if env.targets[index].failed
                ]
                if failed:
                    assignment = _assignment(env, failed)
                    for crew_index, target_index in enumerate(assignment):
                        if target_index is None:
                            continue
                        for candidate in failed:
                            features.append(
                                _features(
                                    env, crew_index, candidate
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
            max_iter=max_iter,
            random_state=0,
        )
        model.fit(design, target)
        self.model = model
        return {
            "kind": "local_assignment",
            "rows": int(len(design)),
            "positives": int(target.sum()),
            "episodes": collected,
            "max_iter": max_iter,
            "train_seconds": float(time.perf_counter() - started),
        }

    def _probabilities(
        self,
        env: LocalViewSharedCrewEnv,
        failed: list[int],
    ) -> np.ndarray:
        design = np.stack(
            [
                _features(env, crew_index, target_index)
                for crew_index in range(3)
                for target_index in failed
            ]
        )
        raw = self.model.predict_proba(design)
        positive = np.zeros(len(design), dtype=np.float64)
        for column, label in enumerate(self.model.classes_):
            if int(label) == 1:
                positive = raw[:, column]
                break
        return positive.reshape(3, len(failed))

    def _decode(
        self,
        probabilities: np.ndarray,
        failed: list[int],
    ) -> list[int | None]:
        choices: list[int | None] = [*failed, None]
        best: tuple[float, tuple[int | None, ...]] = (
            -float("inf"),
            (None, None, None),
        )
        for combination in itertools.product(choices, repeat=3):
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
        return list(best[1])

    def act(
        self, env: LocalViewSharedCrewEnv
    ) -> tuple[int, int, int]:
        known = env.known_targets()
        failed = [
            index for index in known if env.targets[index].failed
        ]
        if failed:
            assignment = self._decode(
                self._probabilities(env, failed), failed
            )
        else:
            assignment = _local_targets(env)
        actions = [
            4 if target is None else _pursue(env, crew_index, target)
            for crew_index, target in enumerate(assignment)
        ]
        actions = _slot_actions(env, actions)
        joint = actions[0] * 36 + actions[1] * 6 + actions[2]
        if not env.joint_mask()[joint]:
            return 4, 4, 4
        return actions[0], actions[1], actions[2]


def run_shared_local_assignment(
    config: FactoryConfig,
    crew: SharedLocalCrewConfig | None = None,
    *,
    seeds: tuple[int, ...] = (110150, 110151, 110152, 110153, 110154),
    cfg: SharedLocalAssignmentConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or SharedLocalAssignmentConfig()
    crew = crew or SharedLocalCrewConfig()
    before = _frozen_world_hash()
    env = LocalViewSharedCrewEnv(config, crew)
    validate_seeds(
        env,
        tuple(
            seed + episode
            for seed in seeds
            for episode in range(cfg.eval_episodes)
        ),
    )
    results: dict[str, dict[str, Any]] = {}
    local_policies: tuple[tuple[str, Any], ...] = (
        ("single_crew", LocalSinglePolicy),
        ("local_greedy", LocalGreedyPolicy),
        ("local_assigned", LocalAssignedPolicy),
    )
    for name, factory in local_policies:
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
    results["full_assigned"] = _pool(
        [
            evaluate_policy(
                env,
                AssignedCrewPolicy(),
                episodes=cfg.eval_episodes,
                seed=seed,
            )
            for seed in seeds
        ]
    )
    policy: Any = LocalAssignmentPolicy(None)
    meta = policy.fit(
        env,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
        max_iter=cfg.max_iter,
    )
    after = _frozen_world_hash()
    results["local_assignment"] = _pool(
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
    results["local_assignment"]["model"] = meta
    learned = float(results["local_assignment"]["mean_score"])
    random_score = float(results["random"]["mean_score"])
    assigned = float(results["local_assigned"]["mean_score"])
    greedy = float(results["local_greedy"]["mean_score"])
    gates = {
        "H1_local_teacher_success": float(
            results["local_assigned"]["success_rate"]
        )
        >= 0.60,
        "H2_learned_gap": learned >= random_score + 10.0,
        "H3_learned_success": float(
            results["local_assignment"]["success_rate"]
        )
        >= 0.60,
        "H4_beats_local_greedy": learned >= greedy + 10.0,
        "H5_near_local_assigned": learned >= 0.95 * assigned,
        "H6_cost_replay": bool(
            meta["rows"] > 0
            and meta["episodes"] > 0
            and meta["train_seconds"] > 0.0
            and before == after
        ),
    }
    return {
        "experiment": SHARED_LOCAL_ASSIGNMENT_EXPERIMENT,
        "task": "factory.power.crew-shared-local.v1",
        "config": {
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "eval_episodes": cfg.eval_episodes,
            "max_iter": cfg.max_iter,
            "radius": crew.radius,
            "seeds": list(seeds),
        },
        "results": results,
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_shared_local_assignment_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "shared_local_assignment_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Learned local assignment on the shared bay",
        "",
        f"- training episodes: {report['config']['train_episodes']}",
        f"- training rows: {report['results']['local_assignment']['model']['rows']}",
        f"- radius: {report['config']['radius']}",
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
    path = out / "shared_local_assignment_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
