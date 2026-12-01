"""Terrain-aware end-to-end control for sequential crews.

The frozen sequential-crew observation has no terrain, so a learned movement
controller cannot reproduce the scripted BFS pathfinder. This variant adds a
local walkability window and a relative target endpoint to the movement model.
Assignment and movement are both learned; no scripted pathfinder is used at
execution.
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
    N_CREWS,
    SequentialCrewConfig,
    SequentialCrewEnv,
)
from fabline.harness.crew_assignment_bc import _pair_features
from fabline.harness.sequential_crew import (
    AssignedCrewPolicy,
    BehaviorClonedPolicy,
    GreedyCrewPolicy,
    RandomCrewPolicy,
    SingleCrewPolicy,
    _distinct_pair,
    _pool,
    evaluate_policy,
    validate_seeds,
)
from fabline.worlds.factory.config import FactoryConfig

CREW_TERRAIN_EXPERIMENT = "0143"
CREW_TERRAIN_TASK_ID = "factory.power.crew-terrain.v1"


@dataclass(frozen=True)
class CrewTerrainConfig:
    train_episodes: int = 300
    train_seed_start: int = 31_000
    eval_episodes: int = 5
    assign_max_iter: int = 200
    move_max_iter: int = 200
    bc_episodes: int = 50
    bc_seed: int = 20_000
    grid_radius: int = 3

    def __post_init__(self) -> None:
        if self.train_episodes <= 0:
            raise ValueError("train_episodes must be positive")
        if self.eval_episodes <= 0:
            raise ValueError("eval_episodes must be positive")
        if self.assign_max_iter <= 0 or self.move_max_iter <= 0:
            raise ValueError("model max_iter must be positive")
        if self.bc_episodes <= 0:
            raise ValueError("bc_episodes must be positive")
        if self.grid_radius < 1:
            raise ValueError("grid_radius must be positive")


def _terrain_features(
    env: SequentialCrewEnv,
    crew_index: int,
    target_index: int,
    radius: int,
) -> np.ndarray:
    x, y = env.positions[crew_index]
    walkability = [
        1.0 if env._walkable(x + dx, y + dy) else 0.0
        for dy in range(-radius, radius + 1)
        for dx in range(-radius, radius + 1)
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


class TerrainCrewPolicy:
    """Learned assignment plus learned movement; optional terrain features."""

    name = "terrain_end_to_end"

    def __init__(
        self,
        assignment: Any,
        movement: Any,
        *,
        terrain: bool,
        grid_radius: int,
    ) -> None:
        self.assignment = assignment
        self.movement = movement
        self.terrain = terrain
        self.grid_radius = grid_radius

    def _assignment_probabilities(
        self,
        env: SequentialCrewEnv,
        failed: list[int],
    ) -> np.ndarray:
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
        raw = self.assignment.predict_proba(design)
        positive = np.zeros(len(design), dtype=np.float64)
        for column, label in enumerate(self.assignment.classes_):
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

    def _movement_features(
        self,
        env: SequentialCrewEnv,
        crew_index: int,
        target_index: int,
    ) -> np.ndarray:
        observation = env.observe()
        features = _pair_features(
            observation,
            crew_index,
            target_index,
            len(env.targets),
        )
        if self.terrain:
            features = np.concatenate(
                [
                    features,
                    _terrain_features(
                        env,
                        crew_index,
                        target_index,
                        self.grid_radius,
                    ),
                ]
            )
        return features

    def act(self, env: SequentialCrewEnv) -> tuple[int, int]:
        failed = [
            index
            for index, target in enumerate(env.targets)
            if target.failed
        ]
        if not failed:
            return 4, 4
        probabilities = self._assignment_probabilities(env, failed)
        first, second = self._assignment(probabilities, failed)
        actions: list[int] = []
        for crew_index, target_index in ((0, first), (1, second)):
            design = self._movement_features(
                env, crew_index, target_index
            ).reshape(1, -1)
            raw = self.movement.predict_proba(design)[0]
            scores = np.zeros(N_CREW_ACTIONS, dtype=np.float64)
            for column, label in enumerate(self.movement.classes_):
                scores[int(label)] = raw[column]
            legal = np.flatnonzero(env.action_mask(crew_index))
            actions.append(int(legal[int(np.argmax(scores[legal]))]))
        return actions[0], actions[1]


def _fit_classifier(
    features: list[np.ndarray],
    labels: list[int],
    max_iter: int,
) -> Any:
    from sklearn.ensemble import HistGradientBoostingClassifier

    design = np.stack(features)
    target = np.asarray(labels, dtype=np.int64)
    if len(np.unique(target)) < 2:
        raise RuntimeError("model needs at least two classes")
    model = HistGradientBoostingClassifier(
        max_iter=max_iter,
        random_state=0,
    )
    model.fit(design, target)
    return model


def _train_policy(
    env: SequentialCrewEnv,
    cfg: CrewTerrainConfig,
) -> tuple[TerrainCrewPolicy, TerrainCrewPolicy, dict[str, Any]]:
    teacher = AssignedCrewPolicy()
    pair_features: list[np.ndarray] = []
    pair_labels: list[int] = []
    frozen_features: list[np.ndarray] = []
    terrain_features: list[np.ndarray] = []
    movement_labels: list[int] = []
    collected = 0
    attempt = 0
    started = time.perf_counter()
    while collected < cfg.train_episodes:
        try:
            env.reset(cfg.train_seed_start + attempt)
        except RuntimeError:
            attempt += 1
            if attempt > cfg.train_episodes * 10:
                raise RuntimeError("too many invalid crew layouts") from None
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
            action = teacher.act(env)
            for crew_index, target_index in ((0, first), (1, second)):
                if target_index is None:
                    continue
                for candidate in failed:
                    pair_features.append(
                        _pair_features(
                            observation,
                            crew_index,
                            candidate,
                            target_count,
                        )
                    )
                    pair_labels.append(
                        1 if candidate == target_index else 0
                    )
                frozen_row = _pair_features(
                    observation,
                    crew_index,
                    target_index,
                    target_count,
                )
                frozen_features.append(frozen_row)
                terrain_features.append(
                    np.concatenate(
                        [
                            frozen_row,
                            _terrain_features(
                                env,
                                crew_index,
                                target_index,
                                cfg.grid_radius,
                            ),
                        ]
                    )
                )
                movement_labels.append(action[crew_index])
            _, _, terminated, truncated, _ = env.step(action)
            done = terminated or truncated
        collected += 1
        attempt += 1
    assignment = _fit_classifier(
        pair_features, pair_labels, cfg.assign_max_iter
    )
    frozen_model = _fit_classifier(
        frozen_features, movement_labels, cfg.move_max_iter
    )
    terrain_model = _fit_classifier(
        terrain_features, movement_labels, cfg.move_max_iter
    )
    meta = {
        "pair_rows": len(pair_features),
        "movement_rows": len(movement_labels),
        "episodes": collected,
        "assign_max_iter": cfg.assign_max_iter,
        "move_max_iter": cfg.move_max_iter,
        "train_seconds": float(time.perf_counter() - started),
    }
    frozen_policy = TerrainCrewPolicy(
        assignment,
        frozen_model,
        terrain=False,
        grid_radius=cfg.grid_radius,
    )
    terrain_policy = TerrainCrewPolicy(
        assignment,
        terrain_model,
        terrain=True,
        grid_radius=cfg.grid_radius,
    )
    return frozen_policy, terrain_policy, meta


def run_crew_terrain(
    config: FactoryConfig,
    crew: SequentialCrewConfig | None = None,
    *,
    seeds: tuple[int, ...] = (110150, 110151, 110152, 110153, 110154),
    cfg: CrewTerrainConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or CrewTerrainConfig()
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
    frozen, terrain, meta = _train_policy(env, cfg)
    for name, policy in (
        ("frozen_end_to_end", frozen),
        ("terrain_end_to_end", terrain),
    ):
        results[name] = _pool(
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
        results[name]["model"] = dict(meta)
    random_score = float(results["random"]["mean_score"])
    frozen_score = float(results["frozen_end_to_end"]["mean_score"])
    terrain_score = float(results["terrain_end_to_end"]["mean_score"])
    gates = {
        "H1_teacher_success": float(
            results["assigned"]["success_rate"]
        )
        >= 0.60,
        "H2_frozen_gap": frozen_score >= random_score + 10.0,
        "H3_frozen_success": float(
            results["frozen_end_to_end"]["success_rate"]
        )
        >= 0.60,
        "H4_terrain_gap": terrain_score >= random_score + 10.0,
        "H5_terrain_success": float(
            results["terrain_end_to_end"]["success_rate"]
        )
        >= 0.60,
        "H6_terrain_beats_frozen": terrain_score >= frozen_score + 10.0,
        "H7_cost_reported": bool(
            meta["pair_rows"] > 0
            and meta["movement_rows"] > 0
            and meta["train_seconds"] > 0.0
        ),
    }
    terrain_positive = bool(
        gates["H1_teacher_success"]
        and gates["H4_terrain_gap"]
        and gates["H5_terrain_success"]
        and gates["H6_terrain_beats_frozen"]
        and gates["H7_cost_reported"]
    )
    return {
        "experiment": CREW_TERRAIN_EXPERIMENT,
        "task": CREW_TERRAIN_TASK_ID,
        "config": {
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "eval_episodes": cfg.eval_episodes,
            "assign_max_iter": cfg.assign_max_iter,
            "move_max_iter": cfg.move_max_iter,
            "bc_episodes": cfg.bc_episodes,
            "grid_radius": cfg.grid_radius,
            "seeds": list(seeds),
        },
        "results": results,
        "gates": gates,
        "terrain_positive": terrain_positive,
    }


def write_crew_terrain_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "crew_terrain_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Terrain-aware sequential crews",
        "",
        f"- train episodes: {report['config']['train_episodes']}",
        f"- grid radius: {report['config']['grid_radius']}",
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
    path = out / "crew_terrain_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
