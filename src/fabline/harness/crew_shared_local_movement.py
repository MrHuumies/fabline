"""Learned movement on Phase 2a local views.

Assignment and slot/repair stay scripted; a terrain-aware move classifier is
trained on local observations.
"""

from __future__ import annotations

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
from fabline.harness.crew_shared_sequential import (
    AssignedCrewPolicy,
    RandomCrewPolicy,
    _assignment,
    _nearest_target,
    _pool,
    evaluate_policy,
    validate_seeds,
)
from fabline.harness.edge_recovery import _frozen_world_hash
from fabline.worlds.factory.config import FactoryConfig

SHARED_LOCAL_MOVEMENT_EXPERIMENT = "0160"


@dataclass(frozen=True)
class SharedLocalMovementConfig:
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


def _local_targets(
    env: LocalViewSharedCrewEnv,
) -> list[int | None]:
    known = env.known_targets()
    failed = [index for index in known if env.targets[index].failed]
    if failed:
        return _assignment(env, failed)
    unknown = [
        index
        for index in range(len(env.targets))
        if not env.known(index)
    ]
    assignment: list[int | None] = [None, None, None]
    used: set[int] = set()
    for crew_index in range(3):
        candidates = [
            index for index in unknown if index not in used
        ] or unknown
        if candidates:
            target = _nearest_target(env, crew_index, candidates)
            assignment[crew_index] = target
            if target is not None:
                used.add(target)
    return assignment


def _terrain(
    env: LocalViewSharedCrewEnv,
    crew_index: int,
    target_index: int,
) -> np.ndarray:
    x, y = env.positions[crew_index]
    walkability = [
        1.0 if env._walkable(x + dx, y + dy) else 0.0
        for dy in range(-3, 4)
        for dx in range(-3, 4)
    ]
    target = env.targets[target_index]
    endpoints = ((target.ax, target.ay), (target.bx, target.by))
    ex, ey = min(
        endpoints,
        key=lambda point: abs(point[0] - x) + abs(point[1] - y),
    )
    width = max(1, env.world.state.width - 1)
    height = max(1, env.world.state.height - 1)
    return np.asarray(
        walkability + [(ex - x) / width, (ey - y) / height],
        dtype=np.float32,
    )


def _features(
    env: LocalViewSharedCrewEnv,
    crew_index: int,
    target_index: int,
) -> np.ndarray:
    target = np.zeros(len(env.targets), dtype=np.float32)
    target[target_index] = 1.0
    crew = np.zeros(3, dtype=np.float32)
    crew[crew_index] = 1.0
    return np.concatenate(
        [
            env.observe(),
            target,
            crew,
            _terrain(env, crew_index, target_index),
        ]
    )


class LocalMovementPolicy:
    name = "local_movement"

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
                assignment = _local_targets(env)
                action = teacher.act(env)
                for crew_index, target_index in enumerate(assignment):
                    if target_index is None or action[crew_index] == 5:
                        continue
                    features.append(
                        _features(env, crew_index, target_index)
                    )
                    labels.append(action[crew_index])
                _, _, terminated, truncated, _ = env.step(action)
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
            "kind": "local_movement",
            "rows": int(len(design)),
            "episodes": collected,
            "classes": int(len(np.unique(target))),
            "max_iter": max_iter,
            "train_seconds": float(time.perf_counter() - started),
        }

    def act(
        self, env: LocalViewSharedCrewEnv
    ) -> tuple[int, int, int]:
        assignment = _local_targets(env)
        actions = [4, 4, 4]
        slot_used = False
        for crew_index, target_index in enumerate(assignment):
            if target_index is None:
                continue
            if env.adjacent(crew_index, target_index) and not slot_used:
                actions[crew_index] = 5
                slot_used = True
                continue
            legal = [
                action
                for action in range(5)
                if env.action_mask(crew_index)[action]
            ]
            if not legal:
                actions[crew_index] = 4
                continue
            design = _features(
                env, crew_index, target_index
            ).reshape(1, -1)
            raw = self.model.predict_proba(design)[0]
            scores = np.zeros(5, dtype=np.float64)
            for column, label in enumerate(self.model.classes_):
                scores[int(label)] = raw[column]
            actions[crew_index] = int(
                max(legal, key=lambda action: scores[action])
            )
        joint = actions[0] * 36 + actions[1] * 6 + actions[2]
        if not env.joint_mask()[joint]:
            return 4, 4, 4
        return actions[0], actions[1], actions[2]


def run_shared_local_movement(
    config: FactoryConfig,
    crew: SharedLocalCrewConfig | None = None,
    *,
    seeds: tuple[int, ...] = (110150, 110151, 110152, 110153, 110154),
    cfg: SharedLocalMovementConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or SharedLocalMovementConfig()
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
    policy: Any = LocalMovementPolicy(None)
    meta = policy.fit(
        env,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
        max_iter=cfg.max_iter,
    )
    after = _frozen_world_hash()
    results["local_movement"] = _pool(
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
    results["local_movement"]["model"] = meta
    learned = float(results["local_movement"]["mean_score"])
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
            results["local_movement"]["success_rate"]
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
        "experiment": SHARED_LOCAL_MOVEMENT_EXPERIMENT,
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


def write_shared_local_movement_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "shared_local_movement_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Learned local movement on the shared bay",
        "",
        f"- training episodes: {report['config']['train_episodes']}",
        f"- training rows: {report['results']['local_movement']['model']['rows']}",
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
    path = out / "shared_local_movement_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
