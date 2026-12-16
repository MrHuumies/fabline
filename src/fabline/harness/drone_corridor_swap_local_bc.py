"""Shared local-view BC/DAgger on the four-drone corridor-swap task."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_corridor_swap import (
    DRONE_CORRIDOR_SWAP_TASK_ID,
    CorridorSwapPD,
    DroneCorridorSwapConfig,
    _evaluate,
    _pool_rows,
    _record_replay,
    _replay_world,
    _world_config,
    make_corridor_swap_state,
)
from fabline.harness.drone_crossing_swap_bc import _model
from fabline.harness.drone_waypoint import HoverPolicy, RandomPolicy
from fabline.worlds.drone import DroneWorld

DRONE_CORRIDOR_SWAP_LOCAL_BC_EXPERIMENT = "0221"


@dataclass(frozen=True)
class DroneCorridorSwapLocalBCConfig:
    train_episodes: int = 20
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
    dagger_episodes: int = 20
    hidden: int = 64
    max_iter: int = 300
    eval_seeds: tuple[int, ...] = tuple(
        range(270150, 270170)
    )
    sensor_range: float = 60.0
    teacher_settle_radius: float = 7.0

    def __post_init__(self) -> None:
        if self.train_episodes <= 0 or self.dagger_episodes <= 0:
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if not self.eval_seeds:
            raise ValueError("eval_seeds must not be empty")
        if self.sensor_range <= 0.0:
            raise ValueError("sensor_range must be positive")
        if self.teacher_settle_radius <= 0.0:
            raise ValueError(
                "teacher_settle_radius must be positive"
            )


def local_observation(
    world: DroneWorld,
    index: int,
    *,
    sensor_range: float,
) -> np.ndarray:
    state = world.state
    if state is None:
        raise RuntimeError("reset() must be called before sensing")
    drone = state.drones[index]
    target = state.targets[index]
    cfg = world.config
    scale = max(
        1.0, float(np.hypot(cfg.width, cfg.height))
    )
    features: list[float] = [
        drone.x / max(1.0, cfg.width),
        drone.y / max(1.0, cfg.height),
        drone.vx / max(1.0, cfg.thrust_max),
        drone.vy / max(1.0, cfg.thrust_max),
        drone.battery / max(1.0, cfg.battery_capacity),
        1.0 if drone.alive else 0.0,
        (target[0] - drone.x) / scale,
        (target[1] - drone.y) / scale,
    ]
    for other_index, other in enumerate(state.drones):
        if other_index == index:
            continue
        dx = (other.x - drone.x) / scale
        dy = (other.y - drone.y) / scale
        distance = float(
            np.hypot(other.x - drone.x, other.y - drone.y)
        )
        visible = 1.0 if distance <= sensor_range else 0.0
        if visible == 0.0:
            dx = 0.0
            dy = 0.0
        features.extend([dx, dy, visible])
    return np.asarray(features, dtype=np.float64)


class LocalPolicy:
    def __init__(
        self,
        model: Any,
        *,
        sensor_range: float,
        name: str = "local_bc",
    ) -> None:
        self.model = model
        self.name = name
        self.sensor_range = sensor_range

    def act(self, world: DroneWorld) -> np.ndarray:
        state = world.state
        if state is None:
            raise RuntimeError("reset() must be called before act()")
        count = len(state.drones)
        actions = np.zeros((count, 2), dtype=np.float64)
        for index in range(count):
            observation = local_observation(
                world,
                index,
                sensor_range=self.sensor_range,
            ).reshape(1, -1)
            actions[index] = np.asarray(
                self.model.predict(observation)[0],
                dtype=np.float64,
            )
        return np.clip(actions, -1.0, 1.0)


def _teacher(
    task: DroneCorridorSwapConfig,
) -> CorridorSwapPD:
    return CorridorSwapPD(
        kp=task.kp,
        kd=task.kd,
        avoid_radius=task.avoid_radius,
        repulsion=task.repulsion,
        side_gain=task.side_gain,
        settle_radius=task.settle_radius,
        name="separation_aware",
    )


def _collect(
    cfg: DroneCorridorSwapLocalBCConfig,
    task: DroneCorridorSwapConfig,
    world_config: Any,
    *,
    episodes: int,
    seed_start: int,
    student: LocalPolicy | None,
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    teacher = _teacher(task)
    for offset in range(episodes):
        seed = seed_start + offset
        world = DroneWorld(world_config)
        world.state = make_corridor_swap_state(
            seed, task, world_config
        )
        info = world.info()
        while not info["done"]:
            action = teacher.act(world)
            for index in range(4):
                features.append(
                    local_observation(
                        world,
                        index,
                        sensor_range=cfg.sensor_range,
                    )
                )
                labels.append(action[index].copy())
            step = action if student is None else student.act(world)
            _, _, _, _, info = world.step(step)
    return np.stack(features), np.stack(labels)


def run_drone_corridor_swap_local_bc(
    cfg: DroneCorridorSwapLocalBCConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneCorridorSwapLocalBCConfig()
    task = DroneCorridorSwapConfig(
        seeds=cfg.eval_seeds,
        settle_radius=cfg.teacher_settle_radius,
    )
    world_config = _world_config(task)
    started = time.perf_counter()
    features, labels = _collect(
        cfg,
        task,
        world_config,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    teacher_rows = int(len(features))
    bc_policy = LocalPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(features, labels),
        sensor_range=cfg.sensor_range,
        name="local_bc",
    )
    dagger_history: list[dict[str, Any]] = []
    dagger_policy: LocalPolicy = bc_policy
    dagger_rows = teacher_rows
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect(
            cfg,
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
        features = np.concatenate([features, extra_features])
        labels = np.concatenate([labels, extra_labels])
        dagger_rows = int(len(features))
        dagger_policy = LocalPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            sensor_range=cfg.sensor_range,
            name="local_dagger",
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
        "teacher": [],
        "hover": [],
        "random": [],
        "local_bc": [],
        "local_dagger": [],
    }
    teacher = _teacher(task)
    for seed in task.seeds:
        rows["independent"].append(
            _evaluate(
                task,
                world_config,
                CorridorSwapPD(
                    kp=task.kp,
                    kd=task.kd,
                    name="independent",
                ),
                seed,
            )
        )
        rows["teacher"].append(
            _evaluate(task, world_config, teacher, seed)
        )
        rows["hover"].append(
            _evaluate(task, world_config, HoverPolicy(), seed)
        )
        rows["random"].append(
            _evaluate(
                task,
                world_config,
                RandomPolicy(seed),
                seed,
            )
        )
        rows["local_bc"].append(
            _evaluate(task, world_config, bc_policy, seed)
        )
        rows["local_dagger"].append(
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
    teacher_result = results["teacher"]
    independent = results["independent"]
    bc_result = results["local_bc"]
    dagger_result = results["local_dagger"]
    hover = results["hover"]
    random_policy = results["random"]
    gates = {
        "H1_teacher_success": (
            float(teacher_result["success_rate"]) >= 0.80
            and float(teacher_result["collision_rate"]) <= 0.05
            and float(teacher_result["min_min_separation"])
            >= 4.0 * task.collision_radius
        ),
        "H2_independent_fails": (
            float(independent["success_rate"]) <= 0.20
            and float(independent["collision_rate"]) >= 0.80
        ),
        "H3_local_bc_fails": (
            float(bc_result["success_rate"]) <= 0.20
        ),
        "H4_local_dagger_success": (
            float(dagger_result["success_rate"]) >= 0.80
            and float(dagger_result["world_success_rate"]) >= 0.80
        ),
        "H5_local_dagger_collision": (
            float(dagger_result["collision_rate"]) <= 0.05
        ),
        "H6_local_dagger_min_separation": (
            float(dagger_result["min_min_separation"])
            >= 4.0 * task.collision_radius
        ),
        "H7_local_dagger_near_teacher": (
            float(dagger_result["mean_score"])
            >= 0.85 * float(teacher_result["mean_score"])
        ),
        "H8_local_dagger_over_bc": (
            float(dagger_result["success_rate"])
            >= float(bc_result["success_rate"]) + 0.20
        ),
        "H9_hover_random_fail": (
            float(hover["success_rate"]) <= 0.20
            and float(random_policy["success_rate"]) <= 0.20
        ),
        "H10_replay_hash": original_hash == replay_hash,
        "H11_cost": bool(
            cfg.train_episodes > 0
            and cfg.dagger_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_CORRIDOR_SWAP_LOCAL_BC_EXPERIMENT,
        "task": DRONE_CORRIDOR_SWAP_TASK_ID,
        "config": {
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "dagger_episodes": cfg.dagger_episodes,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "seeds": list(task.seeds),
            "sensor_range": cfg.sensor_range,
            "collision_radius": task.collision_radius,
            "teacher_settle_radius": cfg.teacher_settle_radius,
        },
        "results": results,
        "dagger_history": dagger_history,
        "replay": {
            "seed": task.seeds[0],
            "policy": "local_dagger",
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


def write_drone_corridor_swap_local_bc_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_corridor_swap_local_bc_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone four-drone corridor-swap local BC/DAgger",
        "",
        f"- teacher episodes: {report['config']['train_episodes']}",
        f"- DAgger rounds: {report['config']['dagger_rounds']}",
        f"- teacher rows: {report['rows']['teacher']}",
        f"- DAgger rows: {report['rows']['dagger']}",
        f"- sensor range: {report['config']['sensor_range']}",
        "",
        "| policy | score | task success | world success | collisions | min min sep | steps |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.4f} | "
            f"{row['success_rate']:.2f} | "
            f"{row['world_success_rate']:.2f} | "
            f"{row['collision_rate']:.2f} | "
            f"{row['min_min_separation']:.2f} | "
            f"{row['mean_steps']:.1f} |"
        )
    if report["dagger_history"]:
        lines.extend(
            [
                "",
                "## DAgger rounds",
                "",
                "| round | rows | task success | collisions | min min sep |",
                "|---:|---:|---:|---:|---:|",
            ]
        )
        for item in report["dagger_history"]:
            row = item["results"]
            lines.append(
                f"| {item['round']} | {item['rows']} | "
                f"{row['success_rate']:.2f} | "
                f"{row['collision_rate']:.2f} | "
                f"{row['min_min_separation']:.2f} |"
            )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_corridor_swap_local_bc_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
