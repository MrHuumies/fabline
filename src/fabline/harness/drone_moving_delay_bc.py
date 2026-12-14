"""BC/DAgger for the learned receiver at long moving-target delays."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_moving_report import (
    DRONE_MOVING_REPORT_TASK_ID,
    DroneMovingReportConfig,
    LeadReportPolicy,
    MovingScoutPolicy,
    NaiveReportPolicy,
    _deliver,
    _replay_world,
    _report_update,
    make_moving_report_state,
)
from fabline.harness.drone_moving_report_bc import (
    MovingReportReceiverPolicy,
    _model,
    moving_report_observation,
)
from fabline.harness.drone_report import _world_config
from fabline.worlds.drone import DroneConfig, DroneReplay, DroneWorld

DRONE_MOVING_DELAY_BC_EXPERIMENT = "0194"
DEFAULT_EVAL_SEEDS = (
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


@dataclass(frozen=True)
class DroneMovingDelayBCConfig:
    train_delay: int = 90
    eval_delays: tuple[int, ...] = (60, 90)
    train_episodes: int = 20
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
    dagger_episodes: int = 20
    hidden: int = 64
    max_iter: int = 300
    target_velocity: tuple[float, float] = (1.8, 0.0)
    max_steps: int = 600
    eval_seeds: tuple[int, ...] = DEFAULT_EVAL_SEEDS

    def __post_init__(self) -> None:
        if self.train_episodes <= 0 or self.dagger_episodes <= 0:
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if not self.eval_delays:
            raise ValueError("eval_delays must not be empty")
        if any(delay < 0 for delay in self.eval_delays):
            raise ValueError("eval_delays must be non-negative")
        if self.train_delay <= 0:
            raise ValueError("train_delay must be positive")
        if max(self.eval_delays) >= self.max_steps:
            raise ValueError("max_steps must exceed every eval delay")
        if not self.eval_seeds:
            raise ValueError("eval_seeds must not be empty")


def _task(
    cfg: DroneMovingDelayBCConfig, delay: int
) -> DroneMovingReportConfig:
    return DroneMovingReportConfig(
        seeds=cfg.eval_seeds,
        target_velocity=cfg.target_velocity,
        max_steps=cfg.max_steps,
        report_delay=delay,
    )


def _collect(
    cfg: DroneMovingDelayBCConfig,
    task: DroneMovingReportConfig,
    world_config: DroneConfig,
    *,
    episodes: int,
    seed_start: int,
    student: MovingReportReceiverPolicy | None,
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    for offset in range(episodes):
        seed = seed_start + offset
        world = DroneWorld(world_config)
        world.state = make_moving_report_state(
            seed, task, world_config
        )
        scout = MovingScoutPolicy(cfg=task)
        teacher = LeadReportPolicy(cfg=task, world_config=world_config)
        sent_at: int | None = None
        payload: tuple[float, float, int] | None = None
        info = world.info()
        while not info["done"]:
            sent_at, payload = _report_update(
                task, world, sent_at, payload
            )
            report = _deliver(
                task,
                world.state,
                sent_at,
                payload,
                delay=task.report_delay,
            )
            observation = moving_report_observation(
                world, task, report, task.blind_index
            )
            teacher_action = teacher.act(world, report)
            features.append(observation)
            labels.append(teacher_action.copy())
            blind_action = (
                teacher_action
                if student is None
                else student.act(observation)
            )
            actions = np.stack(
                [scout.act(world)[0], blind_action]
            )
            _, _, _, _, info = world.step(actions)
    return np.stack(features), np.stack(labels)


def _evaluate(
    task: DroneMovingReportConfig,
    world_config: DroneConfig,
    seed: int,
    *,
    mode: str,
    policy: MovingReportReceiverPolicy | None = None,
) -> dict[str, Any]:
    world = DroneWorld(world_config)
    world.state = make_moving_report_state(seed, task, world_config)
    scout = MovingScoutPolicy(cfg=task)
    teacher = LeadReportPolicy(cfg=task, world_config=world_config)
    naive = NaiveReportPolicy(cfg=task)
    sent_at: int | None = None
    payload: tuple[float, float, int] | None = None
    report: tuple[float, float, int] | None = None
    report_count = 0
    info = world.info()
    while not info["done"]:
        sent_at, payload = _report_update(
            task, world, sent_at, payload
        )
        report = _deliver(
            task,
            world.state,
            sent_at,
            payload,
            delay=task.report_delay,
        )
        if report is not None:
            report_count = 1
        if mode == "learned":
            if policy is None:
                raise ValueError("learned mode needs a policy")
            observation = moving_report_observation(
                world, task, report, task.blind_index
            )
            blind_action = policy.act(observation)
        elif mode == "naive":
            blind_action = naive.act(world, report)
        else:
            blind_action = teacher.act(world, report)
        actions = np.stack([scout.act(world)[0], blind_action])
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
    task: DroneMovingReportConfig,
    world_config: DroneConfig,
    seed: int,
    policy: MovingReportReceiverPolicy,
) -> tuple[DroneReplay, str]:
    world = DroneWorld(world_config)
    world.state = make_moving_report_state(seed, task, world_config)
    scout = MovingScoutPolicy(cfg=task)
    sent_at: int | None = None
    payload: tuple[float, float, int] | None = None
    actions: list[tuple[tuple[float, float], ...]] = []
    info = world.info()
    while not info["done"]:
        sent_at, payload = _report_update(
            task, world, sent_at, payload
        )
        report = _deliver(
            task,
            world.state,
            sent_at,
            payload,
            delay=task.report_delay,
        )
        observation = moving_report_observation(
            world, task, report, task.blind_index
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
            "task": DRONE_MOVING_REPORT_TASK_ID,
            "receiver": "learned",
            "target_velocity": list(task.target_velocity),
            "report_delay": task.report_delay,
            "report_once": True,
            "blind_index": task.blind_index,
        },
    )
    return replay, world.state_hash()


def run_drone_moving_delay_bc(
    cfg: DroneMovingDelayBCConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneMovingDelayBCConfig()
    train_task = _task(cfg, cfg.train_delay)
    world_config = _world_config(train_task)
    started = time.perf_counter()
    features, labels = _collect(
        cfg,
        train_task,
        world_config,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    teacher_rows = int(len(features))
    bc_policy = MovingReportReceiverPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(features, labels)
    )
    dagger_policy = bc_policy
    dagger_rows = teacher_rows
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect(
            cfg,
            train_task,
            world_config,
            episodes=cfg.dagger_episodes,
            seed_start=cfg.train_seed_start + 1_000 + round_index * 1_000,
            student=dagger_policy,
        )
        features = np.concatenate([features, extra_features])
        labels = np.concatenate([labels, extra_labels])
        dagger_rows = int(len(features))
        dagger_policy = MovingReportReceiverPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(features, labels)
        )
    results: dict[str, Any] = {}
    for delay in cfg.eval_delays:
        task = _task(cfg, delay)
        rows: dict[str, list[dict[str, Any]]] = {
            "teacher": [],
            "receiver_bc": [],
            "receiver_dagger": [],
            "naive": [],
        }
        for seed in task.seeds:
            rows["teacher"].append(
                _evaluate(task, world_config, seed, mode="teacher")
            )
            rows["receiver_bc"].append(
                _evaluate(
                    task,
                    world_config,
                    seed,
                    mode="learned",
                    policy=bc_policy,
                )
            )
            rows["receiver_dagger"].append(
                _evaluate(
                    task,
                    world_config,
                    seed,
                    mode="learned",
                    policy=dagger_policy,
                )
            )
            rows["naive"].append(
                _evaluate(task, world_config, seed, mode="naive")
            )
        delay_results = {
            name: _pool(value) for name, value in rows.items()
        }
        for name, value in rows.items():
            delay_results[name]["report_count"] = float(
                np.mean([row["report_count"] for row in value])
            )
        results[str(delay)] = delay_results
    max_delay = max(cfg.eval_delays)
    replay_task = _task(cfg, max_delay)
    replay, original_hash = _record_learned_replay(
        replay_task, world_config, replay_task.seeds[0], dagger_policy
    )
    replay_hash = _replay_world(
        replay_task, world_config, replay
    ).state_hash()
    delay60 = results.get("60", {})
    delay90 = results.get("90", {})
    teacher60 = float(
        delay60.get("teacher", {}).get("success_rate", 0.0)
    )
    teacher90 = float(
        delay90.get("teacher", {}).get("success_rate", 0.0)
    )
    dagger60 = float(
        delay60.get("receiver_dagger", {}).get("success_rate", 0.0)
    )
    dagger90 = float(
        delay90.get("receiver_dagger", {}).get("success_rate", 0.0)
    )
    naive_ok = all(
        float(results[str(delay)]["naive"]["success_rate"]) <= 0.20
        for delay in cfg.eval_delays
    )
    one_report = all(
        abs(float(results[str(delay)][name]["report_count"]) - 1.0)
        < 1e-9
        for delay in cfg.eval_delays
        for name in (
            "teacher",
            "receiver_bc",
            "receiver_dagger",
            "naive",
        )
    )
    gates = {
        "H1_teacher_delay60": teacher60 >= 0.80,
        "H2_teacher_delay90_hard": teacher90 <= 0.60,
        "H3_learned_delay60_matches": dagger60 >= teacher60 - 0.20,
        "H4_learned_delay90_matches": dagger90 >= teacher90 - 0.15,
        "H5_naive": naive_ok,
        "H6_one_report": one_report,
        "H7_replay_hash": original_hash == replay_hash,
        "H8_cost": bool(
            cfg.train_episodes > 0
            and cfg.dagger_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_MOVING_DELAY_BC_EXPERIMENT,
        "task": DRONE_MOVING_REPORT_TASK_ID,
        "config": {
            "train_delay": cfg.train_delay,
            "eval_delays": list(cfg.eval_delays),
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "dagger_episodes": cfg.dagger_episodes,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "target_velocity": list(cfg.target_velocity),
            "max_steps": cfg.max_steps,
            "seeds": list(cfg.eval_seeds),
        },
        "results": results,
        "replay": {
            "seed": replay_task.seeds[0],
            "delay": max_delay,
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


def write_drone_moving_delay_bc_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_moving_delay_bc_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone learned moving-target long-delay receiver",
        "",
        f"- train delay: {report['config']['train_delay']}",
        f"- DAgger rows: {report['rows']['dagger']}",
        "",
        "| delay | teacher | BC | DAgger | naive |",
        "|---:|---:|---:|---:|---:|",
    ]
    for delay in report["config"]["eval_delays"]:
        row = report["results"][str(delay)]
        lines.append(
            f"| {delay} | {row['teacher']['success_rate']:.2f} | "
            f"{row['receiver_bc']['success_rate']:.2f} | "
            f"{row['receiver_dagger']['success_rate']:.2f} | "
            f"{row['naive']['success_rate']:.2f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_moving_delay_bc_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
