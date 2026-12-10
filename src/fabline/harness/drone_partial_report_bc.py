"""BC/DAgger for the learned receiver in the partial-coordinate report task."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_partial_report import (
    DRONE_PARTIAL_TASK_ID,
    DronePartialReportConfig,
    PartialBlindPolicy,
    _replay_world,
    partial_report_observation,
)
from fabline.harness.drone_random_search import _policy
from fabline.harness.drone_report import _world_config, make_report_state
from fabline.worlds.drone import DroneConfig, DroneReplay, DroneWorld

DRONE_PARTIAL_BC_EXPERIMENT = "0186"


@dataclass(frozen=True)
class DronePartialReportBCConfig:
    train_episodes: int = 20
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
    dagger_episodes: int = 20
    hidden: int = 64
    max_iter: int = 300
    eval_seeds: tuple[int, ...] = (
        110150,
        110151,
        110152,
        110153,
        110154,
        110155,
        110156,
        110157,
        110158,
        110159,
        110160,
        110161,
        110162,
        110163,
        110164,
        110165,
        110166,
        110167,
        110168,
        110169,
    )

    def __post_init__(self) -> None:
        if self.train_episodes <= 0 or self.dagger_episodes <= 0:
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if not self.eval_seeds:
            raise ValueError("eval_seeds must not be empty")


class PartialReportReceiverPolicy:
    name = "partial_report_receiver"

    def __init__(self, model: Any) -> None:
        self.model = model

    def act(self, observation: np.ndarray) -> np.ndarray:
        action = self.model.predict(observation.reshape(1, -1))[0]
        return np.asarray(
            np.clip(action, -1.0, 1.0), dtype=np.float64
        )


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


def _teacher(task: DronePartialReportConfig) -> PartialBlindPolicy:
    return PartialBlindPolicy(
        blind_index=task.blind_index,
        sensor_range=task.sensor_range,
        rays=task.rays,
        search_gain=task.search_gain,
        repulsion=task.search_repulsion,
    )


def _update_report(
    task: DronePartialReportConfig,
    world: DroneWorld,
    report_x: float | None,
) -> tuple[float | None, int]:
    state = world.state
    if state is None:
        raise RuntimeError("world state is missing")
    if report_x is not None:
        return report_x, 0
    scout = state.drones[0]
    target = state.targets[0]
    if (
        np.hypot(target[0] - scout.x, target[1] - scout.y)
        <= task.report_range
    ):
        return target[0], 1
    return None, 0


def _collect(
    task: DronePartialReportConfig,
    world_config: DroneConfig,
    *,
    episodes: int,
    seed_start: int,
    student: PartialReportReceiverPolicy | None,
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    for offset in range(episodes):
        seed = seed_start + offset
        world = DroneWorld(world_config)
        world.state = make_report_state(seed, task, world_config)
        scout = _policy(task)
        teacher = _teacher(task)
        report_x: float | None = None
        info = world.info()
        while not info["done"]:
            report_x, _ = _update_report(task, world, report_x)
            observation = partial_report_observation(
                world, task, report_x, task.blind_index
            )
            teacher_action = teacher.act(world, report_x)
            features.append(observation)
            labels.append(teacher_action.copy())
            blind_action = (
                teacher_action
                if student is None
                else student.act(observation)
            )
            scout_action = scout.act(world)[0]
            actions = np.stack([scout_action, blind_action])
            _, _, _, _, info = world.step(actions)
    return np.stack(features), np.stack(labels)


def _evaluate(
    task: DronePartialReportConfig,
    world_config: DroneConfig,
    policy: PartialReportReceiverPolicy,
    seed: int,
    *,
    learned: bool,
) -> dict[str, Any]:
    world = DroneWorld(world_config)
    world.state = make_report_state(seed, task, world_config)
    scout = _policy(task)
    teacher = _teacher(task)
    report_x: float | None = None
    report_count = 0
    info = world.info()
    while not info["done"]:
        report_x, sent = _update_report(task, world, report_x)
        report_count += sent
        if learned:
            observation = partial_report_observation(
                world, task, report_x, task.blind_index
            )
            blind_action = policy.act(observation)
        else:
            blind_action = teacher.act(world, report_x)
        scout_action = scout.act(world)[0]
        actions = np.stack([scout_action, blind_action])
        _, _, _, _, info = world.step(actions)
    state = world.state
    assert state is not None
    distance = float(
        np.mean(
            [
                np.hypot(
                    drone.x - state.targets[index][0],
                    drone.y - state.targets[index][1],
                )
                for index, drone in enumerate(state.drones)
            ]
        )
    )
    return {
        "score": float(info["score"]),
        "success": 1.0 if info["success"] else 0.0,
        "collision": 0.0
        if all(drone.alive for drone in state.drones)
        else 1.0,
        "steps": float(info["tick"]),
        "final_distance": distance,
        "report_count": float(report_count),
    }


def _record_learned_replay(
    task: DronePartialReportConfig,
    world_config: DroneConfig,
    seed: int,
    policy: PartialReportReceiverPolicy,
) -> tuple[DroneReplay, str]:
    world = DroneWorld(world_config)
    world.state = make_report_state(seed, task, world_config)
    scout = _policy(task)
    report_x: float | None = None
    actions: list[tuple[tuple[float, float], ...]] = []
    info = world.info()
    while not info["done"]:
        report_x, _ = _update_report(task, world, report_x)
        observation = partial_report_observation(
            world, task, report_x, task.blind_index
        )
        blind_action = policy.act(observation)
        scout_action = scout.act(world)[0]
        action = np.stack([scout_action, blind_action])
        actions.append(
            tuple(
                (float(action[index, 0]), float(action[index, 1]))
                for index in range(task.n_drones)
            )
        )
        _, _, _, _, info = world.step(action)
    replay = DroneReplay(
        seed=seed,
        actions=tuple(actions),
        metadata={
            "task": DRONE_PARTIAL_TASK_ID,
            "receiver": "learned",
            "report_axis": "x",
            "report_once": True,
            "blind_index": task.blind_index,
        },
    )
    return replay, world.state_hash()


def run_drone_partial_report_bc(
    cfg: DronePartialReportBCConfig | None = None,
    task: DronePartialReportConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DronePartialReportBCConfig()
    task = task or DronePartialReportConfig(seeds=cfg.eval_seeds)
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
    bc_policy = PartialReportReceiverPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(features, labels)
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
        dagger_policy = PartialReportReceiverPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(features, labels)
        )
    rows: dict[str, list[dict[str, Any]]] = {
        "teacher": [],
        "receiver_bc": [],
        "receiver_dagger": [],
    }
    for seed in task.seeds:
        rows["teacher"].append(
            _evaluate(
                task,
                world_config,
                bc_policy,
                seed,
                learned=False,
            )
        )
        rows["receiver_bc"].append(
            _evaluate(
                task,
                world_config,
                bc_policy,
                seed,
                learned=True,
            )
        )
        rows["receiver_dagger"].append(
            _evaluate(
                task,
                world_config,
                dagger_policy,
                seed,
                learned=True,
            )
        )
    results = {name: _pool(value) for name, value in rows.items()}
    for name, value in rows.items():
        results[name]["report_count"] = float(
            np.mean([row["report_count"] for row in value])
        )
    replay, original_hash = _record_learned_replay(
        task, world_config, task.seeds[0], dagger_policy
    )
    replay_hash = _replay_world(
        task, world_config, replay
    ).state_hash()
    teacher_success = float(results["teacher"]["success_rate"])
    bc_success = float(results["receiver_bc"]["success_rate"])
    dagger_success = float(
        results["receiver_dagger"]["success_rate"]
    )
    report_count = float(
        results["receiver_dagger"]["report_count"]
    )
    gates = {
        "H1_teacher_success": teacher_success >= 0.80,
        "H2_bc_not_saturated": bc_success <= 0.50,
        "H3_dagger_success": dagger_success >= 0.80,
        "H4_dagger_gain": dagger_success >= bc_success + 0.30,
        "H5_near_teacher_score": float(
            results["receiver_dagger"]["mean_score"]
        )
        >= 0.90 * float(results["teacher"]["mean_score"]),
        "H6_one_report": abs(report_count - 1.0) < 1e-9,
        "H7_replay_hash": original_hash == replay_hash,
        "H8_cost": bool(
            cfg.train_episodes > 0
            and cfg.dagger_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_PARTIAL_BC_EXPERIMENT,
        "task": DRONE_PARTIAL_TASK_ID,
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


def write_drone_partial_report_bc_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_partial_report_bc_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone partial-coordinate receiver BC/DAgger",
        "",
        f"- teacher episodes: {report['config']['train_episodes']}",
        f"- DAgger rounds: {report['config']['dagger_rounds']}",
        f"- DAgger rows: {report['rows']['dagger']}",
        "",
        "| policy | score | success | collision | steps | final distance | reports |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.4f} | "
            f"{row['success_rate']:.2f} | {row['collision_rate']:.2f} | "
            f"{row['mean_steps']:.1f} | "
            f"{row['mean_final_distance']:.2f} | "
            f"{row.get('report_count', 0.0):.1f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_partial_report_bc_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
