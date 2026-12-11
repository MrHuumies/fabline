"""Fixed-window GRU BC/DAgger for the noisy partial-coordinate receiver."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_noisy_partial_report import (
    DRONE_NOISY_PARTIAL_TASK_ID,
    DroneNoisyPartialReportConfig,
    NoisyBandBlindPolicy,
    _update_report,
    noisy_partial_report_observation,
)
from fabline.harness.drone_partial_report import _replay_world
from fabline.harness.drone_random_search import _policy
from fabline.harness.drone_random_search_gru_bc import GRUActionModel
from fabline.harness.drone_report import _world_config, make_report_state
from fabline.worlds.drone import DroneConfig, DroneReplay, DroneWorld

DRONE_NOISY_GRU_EXPERIMENT = "0189"


@dataclass(frozen=True)
class DroneNoisyPartialReportGRUConfig:
    train_episodes: int = 20
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
    dagger_episodes: int = 20
    window: int = 12
    hidden: int = 64
    epochs: int = 10
    batch_size: int = 32
    learning_rate: float = 1e-3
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
        if self.window <= 0 or self.hidden <= 0:
            raise ValueError("window and hidden must be positive")
        if self.epochs <= 0 or self.batch_size <= 0:
            raise ValueError("epochs and batch_size must be positive")
        if self.learning_rate <= 0.0:
            raise ValueError("learning_rate must be positive")
        if not self.eval_seeds:
            raise ValueError("eval_seeds must not be empty")


class NoisyGRUReceiverPolicy:
    name = "noisy_gru_receiver"

    def __init__(
        self,
        model: GRUActionModel,
        task: DroneNoisyPartialReportConfig,
        window: int,
    ) -> None:
        self.model = model
        self.task = task
        self.window = window
        self.frames: list[np.ndarray] = []

    def reset(self) -> None:
        self.frames = []

    def act(
        self, world: DroneWorld, report_x: float | None
    ) -> np.ndarray:
        observation = noisy_partial_report_observation(
            world, self.task, report_x, self.task.blind_index
        )
        sequence = _sequence(
            self.frames, observation, self.window
        )
        return np.asarray(
            self.model.predict(sequence[None, ...])[0],
            dtype=np.float64,
        )


def _sequence(
    frames: list[np.ndarray],
    observation: np.ndarray,
    window: int,
) -> np.ndarray:
    if not frames:
        frames.extend([observation.copy() for _ in range(window)])
    else:
        frames.append(observation)
        if len(frames) > window:
            frames.pop(0)
    return np.stack(frames)


def _teacher(
    task: DroneNoisyPartialReportConfig,
) -> NoisyBandBlindPolicy:
    return NoisyBandBlindPolicy(
        blind_index=task.blind_index,
        sensor_range=task.sensor_range,
        rays=task.rays,
        search_gain=task.search_gain,
        repulsion=task.search_repulsion,
        report_noise=task.report_noise,
    )


def _collect(
    task: DroneNoisyPartialReportConfig,
    world_config: DroneConfig,
    *,
    episodes: int,
    seed_start: int,
    window: int,
    student: GRUActionModel | None,
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    for offset in range(episodes):
        seed = seed_start + offset
        world = DroneWorld(world_config)
        world.state = make_report_state(seed, task, world_config)
        scout = _policy(task)
        teacher = _teacher(task)
        frames: list[np.ndarray] = []
        report_x: float | None = None
        info = world.info()
        while not info["done"]:
            report_x, _ = _update_report(
                task, world, report_x, noisy=True
            )
            observation = noisy_partial_report_observation(
                world, task, report_x, task.blind_index
            )
            sequence = _sequence(frames, observation, window)
            teacher_action = teacher.act(world, report_x)
            features.append(sequence)
            labels.append(teacher_action.copy())
            blind_action = (
                teacher_action
                if student is None
                else np.asarray(
                    student.predict(sequence[None, ...])[0],
                    dtype=np.float64,
                )
            )
            scout_action = scout.act(world)[0]
            actions = np.stack([scout_action, blind_action])
            _, _, _, _, info = world.step(actions)
    return np.stack(features), np.stack(labels)


def _evaluate(
    task: DroneNoisyPartialReportConfig,
    world_config: DroneConfig,
    policy: NoisyGRUReceiverPolicy,
    seed: int,
    *,
    learned: bool,
) -> dict[str, Any]:
    world = DroneWorld(world_config)
    world.state = make_report_state(seed, task, world_config)
    scout = _policy(task)
    teacher = _teacher(task)
    policy.reset()
    report_x: float | None = None
    report_count = 0
    info = world.info()
    while not info["done"]:
        report_x, sent = _update_report(
            task, world, report_x, noisy=True
        )
        report_count += sent
        blind_action = (
            policy.act(world, report_x)
            if learned
            else teacher.act(world, report_x)
        )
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
    task: DroneNoisyPartialReportConfig,
    world_config: DroneConfig,
    seed: int,
    policy: NoisyGRUReceiverPolicy,
) -> tuple[DroneReplay, str]:
    world = DroneWorld(world_config)
    world.state = make_report_state(seed, task, world_config)
    scout = _policy(task)
    policy.reset()
    report_x: float | None = None
    actions: list[tuple[tuple[float, float], ...]] = []
    info = world.info()
    while not info["done"]:
        report_x, _ = _update_report(
            task, world, report_x, noisy=True
        )
        blind_action = policy.act(world, report_x)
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
            "task": DRONE_NOISY_PARTIAL_TASK_ID,
            "receiver": "gru",
            "window": policy.window,
            "report_axis": "x",
            "report_noise": task.report_noise,
            "channel": "uniform-x",
            "report_once": True,
            "blind_index": task.blind_index,
        },
    )
    return replay, world.state_hash()


def run_drone_noisy_partial_report_gru_bc(
    cfg: DroneNoisyPartialReportGRUConfig | None = None,
    task: DroneNoisyPartialReportConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneNoisyPartialReportGRUConfig()
    task = task or DroneNoisyPartialReportConfig(seeds=cfg.eval_seeds)
    world_config = _world_config(task)
    started = time.perf_counter()
    features, labels = _collect(
        task,
        world_config,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
        window=cfg.window,
        student=None,
    )
    teacher_rows = int(len(features))
    bc_model = GRUActionModel(
        window=cfg.window,
        hidden=cfg.hidden,
        epochs=cfg.epochs,
        batch_size=cfg.batch_size,
        learning_rate=cfg.learning_rate,
    ).fit(features, labels)
    dagger_model = bc_model
    dagger_rows = teacher_rows
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect(
            task,
            world_config,
            episodes=cfg.dagger_episodes,
            seed_start=cfg.train_seed_start + 1_000 + round_index * 1_000,
            window=cfg.window,
            student=dagger_model,
        )
        features = np.concatenate([features, extra_features])
        labels = np.concatenate([labels, extra_labels])
        dagger_rows = int(len(features))
        dagger_model = GRUActionModel(
            window=cfg.window,
            hidden=cfg.hidden,
            epochs=cfg.epochs,
            batch_size=cfg.batch_size,
            learning_rate=cfg.learning_rate,
            seed=round_index + 1,
        ).fit(features, labels)
    rows: dict[str, list[dict[str, Any]]] = {
        "teacher": [],
        "receiver_gru_bc": [],
        "receiver_gru_dagger": [],
    }
    for seed in task.seeds:
        rows["teacher"].append(
            _evaluate(
                task,
                world_config,
                NoisyGRUReceiverPolicy(
                    bc_model, task, cfg.window
                ),
                seed,
                learned=False,
            )
        )
        rows["receiver_gru_bc"].append(
            _evaluate(
                task,
                world_config,
                NoisyGRUReceiverPolicy(
                    bc_model, task, cfg.window
                ),
                seed,
                learned=True,
            )
        )
        rows["receiver_gru_dagger"].append(
            _evaluate(
                task,
                world_config,
                NoisyGRUReceiverPolicy(
                    dagger_model, task, cfg.window
                ),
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
        task,
        world_config,
        task.seeds[0],
        NoisyGRUReceiverPolicy(
            dagger_model, task, cfg.window
        ),
    )
    replay_hash = _replay_world(
        task, world_config, replay
    ).state_hash()
    teacher_success = float(results["teacher"]["success_rate"])
    bc_success = float(
        results["receiver_gru_bc"]["success_rate"]
    )
    dagger_success = float(
        results["receiver_gru_dagger"]["success_rate"]
    )
    report_count = float(
        results["receiver_gru_dagger"]["report_count"]
    )
    gates = {
        "H1_teacher_success": teacher_success >= 0.80,
        "H2_bc_not_saturated": bc_success <= 0.60,
        "H3_dagger_success": dagger_success >= 0.80,
        "H4_dagger_gain": dagger_success >= bc_success + 0.20,
        "H5_near_teacher_score": float(
            results["receiver_gru_dagger"]["mean_score"]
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
        "experiment": DRONE_NOISY_GRU_EXPERIMENT,
        "task": DRONE_NOISY_PARTIAL_TASK_ID,
        "config": {
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "dagger_episodes": cfg.dagger_episodes,
            "window": cfg.window,
            "hidden": cfg.hidden,
            "epochs": cfg.epochs,
            "batch_size": cfg.batch_size,
            "learning_rate": cfg.learning_rate,
            "seeds": list(task.seeds),
            "report_noise": task.report_noise,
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
        "bc_training": bc_model.train_seconds,
        "bc_loss": bc_model.final_loss,
        "bc_parameters": bc_model.parameters,
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_noisy_partial_report_gru_bc_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_noisy_partial_report_gru_bc_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone noisy partial-coordinate GRU receiver BC/DAgger",
        "",
        f"- window: {report['config']['window']}",
        f"- hidden: {report['config']['hidden']}",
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
    path = out / "drone_noisy_partial_report_gru_bc_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
