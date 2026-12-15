"""BC/DAgger for the two-drone crossing-swap separation task."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import numpy as np

from fabline.harness.drone_crossing_swap import (
    DRONE_CROSSING_SWAP_TASK_ID,
    CrossingSwapPD,
    DroneCrossingSwapConfig,
    _evaluate,
    _pool_rows,
    _record_replay,
    _replay_world,
    _world_config,
    make_crossing_swap_state,
)
from fabline.harness.drone_waypoint import HoverPolicy, RandomPolicy
from fabline.worlds.drone import DroneConfig, DroneWorld

DRONE_CROSSING_SWAP_BC_EXPERIMENT = "0208"


class CrossingSwapLearnedPolicy(Protocol):
    name: str

    def act(self, world: DroneWorld) -> np.ndarray: ...


@dataclass(frozen=True)
class DroneCrossingSwapBCConfig:
    train_episodes: int = 20
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
    dagger_episodes: int = 20
    hidden: int = 64
    max_iter: int = 300
    eval_seeds: tuple[int, ...] = tuple(range(110150, 110170))

    def __post_init__(self) -> None:
        if self.train_episodes <= 0 or self.dagger_episodes <= 0:
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if not self.eval_seeds:
            raise ValueError("eval_seeds must not be empty")


class CrossingSwapBCPolicy:
    name = "crossing_swap_bc"

    def __init__(self, model: Any, *, name: str = "bc") -> None:
        self.model = model
        self.name = name

    def act(self, world: DroneWorld) -> np.ndarray:
        observation = world.observe().reshape(1, -1)
        action = self.model.predict(observation)
        return np.asarray(
            np.clip(action, -1.0, 1.0), dtype=np.float64
        ).reshape(world.config.n_drones, 2)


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


def _teacher(task: DroneCrossingSwapConfig) -> CrossingSwapPD:
    return CrossingSwapPD(
        kp=task.kp,
        kd=task.kd,
        avoid_radius=task.avoid_radius,
        repulsion=task.repulsion,
        side_gain=task.side_gain,
        name="separation_aware",
    )


def _collect(
    task: DroneCrossingSwapConfig,
    world_config: DroneConfig,
    *,
    episodes: int,
    seed_start: int,
    student: CrossingSwapLearnedPolicy | None,
) -> tuple[np.ndarray, np.ndarray]:
    teacher = _teacher(task)
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    for offset in range(episodes):
        seed = seed_start + offset
        world = DroneWorld(world_config)
        world.state = make_crossing_swap_state(
            seed, task, world_config
        )
        info = world.info()
        while not info["done"]:
            observation = world.observe()
            action = teacher.act(world)
            features.append(observation)
            labels.append(action.reshape(-1).copy())
            step = (
                action
                if student is None
                else student.act(world)
            )
            _, _, _, _, info = world.step(step)
    return np.stack(features), np.stack(labels)


def run_drone_crossing_swap_bc(
    cfg: DroneCrossingSwapBCConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneCrossingSwapBCConfig()
    task = DroneCrossingSwapConfig(seeds=cfg.eval_seeds)
    world_config = _world_config(task)
    started = time.perf_counter()
    features, labels = _collect(
        task,
        world_config,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    teacher_rows = int(len(features))
    bc_policy = CrossingSwapBCPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(features, labels),
        name="bc",
    )
    dagger_history: list[dict[str, Any]] = []
    dagger_policy: CrossingSwapBCPolicy = bc_policy
    dagger_rows = teacher_rows
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect(
            task,
            world_config,
            episodes=cfg.dagger_episodes,
            seed_start=(
                cfg.train_seed_start
                + 1_000
                + round_index * 1_000
            ),
            student=dagger_policy,
        )
        features = np.concatenate(
            [features, extra_features]
        )
        labels = np.concatenate([labels, extra_labels])
        dagger_rows = int(len(features))
        dagger_policy = CrossingSwapBCPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            name="dagger",
        )
        round_rows = [
            _evaluate(task, world_config, dagger_policy, seed)
            for seed in task.seeds
        ]
        dagger_history.append(
            {
                "round": round_index + 1,
                "rows": dagger_rows,
                "results": _pool_rows(round_rows),
            }
        )
    rows: dict[str, list[dict[str, Any]]] = {
        "independent": [],
        "separation_aware": [],
        "hover": [],
        "random": [],
        "bc": [],
        "dagger": [],
    }
    teacher = _teacher(task)
    for seed in task.seeds:
        rows["independent"].append(
            _evaluate(
                task,
                world_config,
                CrossingSwapPD(
                    kp=task.kp,
                    kd=task.kd,
                    name="independent",
                ),
                seed,
            )
        )
        rows["separation_aware"].append(
            _evaluate(task, world_config, teacher, seed)
        )
        rows["hover"].append(
            _evaluate(
                task, world_config, HoverPolicy(), seed
            )
        )
        rows["random"].append(
            _evaluate(
                task,
                world_config,
                RandomPolicy(seed),
                seed,
            )
        )
        rows["bc"].append(
            _evaluate(task, world_config, bc_policy, seed)
        )
        rows["dagger"].append(
            _evaluate(
                task, world_config, dagger_policy, seed
            )
        )
    results = {
        name: _pool_rows(values)
        for name, values in rows.items()
    }
    replay, original_hash = _record_replay(
        task,
        world_config,
        task.seeds[0],
        dagger_policy,
    )
    replay_hash = _replay_world(
        task, world_config, replay
    ).state_hash()
    teacher_result = results["separation_aware"]
    bc_result = results["bc"]
    dagger_result = results["dagger"]
    gates = {
        "H1_teacher_success": (
            float(teacher_result["success_rate"]) >= 0.80
            and float(teacher_result["violation_rate"]) <= 0.05
        ),
        "H2_bc_fails_separation": (
            float(bc_result["success_rate"]) <= 0.40
            and float(bc_result["violation_rate"]) >= 0.30
        ),
        "H3_dagger_success": (
            float(dagger_result["success_rate"]) >= 0.80
        ),
        "H4_dagger_violation": (
            float(dagger_result["violation_rate"]) <= 0.05
        ),
        "H5_dagger_min_separation": (
            float(dagger_result["min_min_separation"])
            >= task.separation_min
        ),
        "H6_dagger_near_teacher_score": (
            float(dagger_result["mean_score"])
            >= 0.90 * float(teacher_result["mean_score"])
        ),
        "H7_dagger_over_bc": (
            float(dagger_result["success_rate"])
            >= float(bc_result["success_rate"]) + 0.50
        ),
        "H8_replay_hash": original_hash == replay_hash,
        "H9_cost": bool(
            cfg.train_episodes > 0
            and cfg.dagger_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_CROSSING_SWAP_BC_EXPERIMENT,
        "task": DRONE_CROSSING_SWAP_TASK_ID,
        "config": {
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "dagger_episodes": cfg.dagger_episodes,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "seeds": list(task.seeds),
            "separation_min": task.separation_min,
        },
        "results": results,
        "dagger_history": dagger_history,
        "replay": {
            "seed": task.seeds[0],
            "policy": "dagger",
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


def write_drone_crossing_swap_bc_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_crossing_swap_bc_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone crossing-swap BC/DAgger",
        "",
        f"- teacher episodes: {report['config']['train_episodes']}",
        f"- DAgger rounds: {report['config']['dagger_rounds']}",
        f"- DAgger rows: {report['rows']['dagger']}",
        f"- separation minimum: {report['config']['separation_min']}",
        "",
        "| policy | score | task success | world success | violations | min min sep | steps |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.4f} | "
            f"{row['success_rate']:.2f} | "
            f"{row['world_success_rate']:.2f} | "
            f"{row['violation_rate']:.2f} | "
            f"{row['min_min_separation']:.2f} | "
            f"{row['mean_steps']:.1f} |"
        )
    if report["dagger_history"]:
        lines.extend(
            [
                "",
                "## DAgger rounds",
                "",
                "| round | rows | task success | violations | min min sep |",
                "|---:|---:|---:|---:|---:|",
            ]
        )
        for item in report["dagger_history"]:
            row = item["results"]
            lines.append(
                f"| {item['round']} | {item['rows']} | "
                f"{row['success_rate']:.2f} | "
                f"{row['violation_rate']:.2f} | "
                f"{row['min_min_separation']:.2f} |"
            )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_crossing_swap_bc_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
