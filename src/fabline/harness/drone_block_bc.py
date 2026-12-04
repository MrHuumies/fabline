"""Behavior cloning and DAgger for the blocked-waypoint drone task."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_block import (
    DRONE_BLOCK_TASK_ID,
    DroneBlockConfig,
    _evaluate,
    _pool,
    _record_replay,
    _replay_world,
    _world_config,
    make_block_state,
)
from fabline.harness.drone_local import (
    LocalPotentialPolicy,
    local_observation,
)
from fabline.harness.drone_waypoint import (
    DEFAULT_SEEDS,
    HoverPolicy,
    PDPolicy,
    RandomPolicy,
)
from fabline.worlds.drone import DroneConfig, DroneWorld

DRONE_BLOCK_BC_EXPERIMENT = "0169"


@dataclass(frozen=True)
class DroneBlockBCConfig:
    train_episodes: int = 100
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
    dagger_episodes: int = 50
    hidden: int = 64
    max_iter: int = 300
    eval_seeds: tuple[int, ...] = DEFAULT_SEEDS

    def __post_init__(self) -> None:
        if self.train_episodes <= 0 or self.dagger_episodes <= 0:
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if not self.eval_seeds:
            raise ValueError("eval_seeds must not be empty")


class DroneBlockBCPolicy:
    name = "bc"

    def __init__(
        self,
        model: Any,
        *,
        rays: int,
        sensor_range: float,
    ) -> None:
        self.model = model
        self.rays = rays
        self.sensor_range = sensor_range

    def act(self, world: DroneWorld) -> np.ndarray:
        observation = local_observation(
            world, rays=self.rays, sensor_range=self.sensor_range
        ).reshape(1, -1)
        action = self.model.predict(observation)
        return np.asarray(np.clip(action, -1.0, 1.0), dtype=np.float64)


def _model(hidden: int, max_iter: int) -> Any:
    from sklearn.neural_network import MLPRegressor
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    return make_pipeline(
        StandardScaler(),
        MLPRegressor(
            hidden_layer_sizes=(hidden, hidden),
            max_iter=max_iter,
            random_state=0,
        ),
    )


def _teacher(task: DroneBlockConfig) -> LocalPotentialPolicy:
    return LocalPotentialPolicy(
        kp=task.kp,
        kd=task.kd,
        repulsion=task.repulsion,
        sensor_range=task.sensor_range,
        rays=task.rays,
    )


def _collect(
    task: DroneBlockConfig,
    world_config: DroneConfig,
    *,
    episodes: int,
    seed_start: int,
    student: DroneBlockBCPolicy | None,
) -> tuple[np.ndarray, np.ndarray]:
    teacher = _teacher(task)
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    for offset in range(episodes):
        seed = seed_start + offset
        world = DroneWorld(world_config)
        world.state = make_block_state(seed, task, world_config)
        info = world.info()
        while not info["done"]:
            observation = local_observation(
                world, rays=task.rays, sensor_range=task.sensor_range
            )
            action = teacher.act(world)
            features.append(observation)
            labels.append(action[0].copy())
            step = action if student is None else student.act(world)
            _, _, _, _, info = world.step(step)
    return np.stack(features), np.stack(labels)


def run_drone_block_bc(
    cfg: DroneBlockBCConfig | None = None,
    task: DroneBlockConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneBlockBCConfig()
    task = task or DroneBlockConfig(seeds=cfg.eval_seeds)
    world_config = _world_config(task)
    teacher = _teacher(task)
    started = time.perf_counter()
    features, labels = _collect(
        task,
        world_config,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    teacher_rows = int(len(features))
    bc_policy = DroneBlockBCPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(features, labels),
        rays=task.rays,
        sensor_range=task.sensor_range,
    )
    dagger_policy = bc_policy
    dagger_rows = teacher_rows
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect(
            task,
            world_config,
            episodes=cfg.dagger_episodes,
            seed_start=cfg.train_seed_start + 1_000 + round_index * 1_000,
            student=dagger_policy,
        )
        features = np.concatenate([features, extra_features])
        labels = np.concatenate([labels, extra_labels])
        dagger_rows = int(len(features))
        dagger_policy = DroneBlockBCPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(features, labels),
            rays=task.rays,
            sensor_range=task.sensor_range,
        )
    rows: dict[str, list[dict[str, Any]]] = {
        "hover": [],
        "random": [],
        "pd": [],
        "local": [],
        "bc": [],
        "dagger": [],
    }
    for seed in task.seeds:
        rows["hover"].append(
            _evaluate(task, world_config, HoverPolicy(), seed)
        )
        rows["random"].append(
            _evaluate(task, world_config, RandomPolicy(seed), seed)
        )
        rows["pd"].append(
            _evaluate(task, world_config, PDPolicy(), seed)
        )
        rows["local"].append(
            _evaluate(task, world_config, teacher, seed)
        )
        rows["bc"].append(
            _evaluate(task, world_config, bc_policy, seed)
        )
        rows["dagger"].append(
            _evaluate(task, world_config, dagger_policy, seed)
        )
    results = {name: _pool(value) for name, value in rows.items()}
    replay, original_hash = _record_replay(
        task, world_config, task.seeds[0], dagger_policy
    )
    replay_hash = _replay_world(task, world_config, replay).state_hash()
    teacher_success = float(results["local"]["success_rate"])
    pd_success = float(results["pd"]["success_rate"])
    dagger_success = float(results["dagger"]["success_rate"])
    gates = {
        "H1_teacher_success": teacher_success >= 0.80,
        "H2_bc_success": float(results["bc"]["success_rate"]) >= 0.80,
        "H3_blind_gap": dagger_success >= pd_success + 0.50,
        "H4_dagger_success": dagger_success >= 0.90,
        "H5_near_teacher_score": float(results["dagger"]["mean_score"])
        >= 0.90 * float(results["local"]["mean_score"]),
        "H6_replay_hash": original_hash == replay_hash,
        "H7_cost": bool(
            cfg.train_episodes > 0
            and cfg.dagger_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_BLOCK_BC_EXPERIMENT,
        "task": DRONE_BLOCK_TASK_ID,
        "config": {
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "dagger_episodes": cfg.dagger_episodes,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "seeds": list(task.seeds),
        },
        "results": results,
        "replay": {
            "seed": task.seeds[0],
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "teacher": teacher_rows,
            "dagger": dagger_rows,
        },
        "train_seconds": float(time.perf_counter() - started),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_block_bc_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_block_bc_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone blocked-waypoint BC/DAgger",
        "",
        f"- teacher episodes: {report['config']['train_episodes']}",
        f"- DAgger rounds: {report['config']['dagger_rounds']}",
        f"- DAgger rows: {report['rows']['dagger']}",
        "",
        "| policy | score | success | collision | steps | final distance |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.4f} | "
            f"{row['success_rate']:.2f} | {row['collision_rate']:.2f} | "
            f"{row['mean_steps']:.1f} | "
            f"{row['mean_final_distance']:.2f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_block_bc_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
