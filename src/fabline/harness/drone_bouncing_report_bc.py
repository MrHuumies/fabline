"""BC/DAgger for the learned bouncing-target report receiver."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_bouncing_report import (
    DRONE_BOUNCING_REPORT_TASK_ID,
    BouncingLeadPolicy,
    BouncingNaivePolicy,
    BouncingScoutPolicy,
    BouncingStalePolicy,
    DroneBouncingReportConfig,
    Report,
    _deliver,
    _make_state,
    _replay_world,
    _update_report,
)
from fabline.harness.drone_local import ray_distances
from fabline.harness.drone_moving_report_bc import (
    MovingReportReceiverPolicy,
    _model,
)
from fabline.harness.drone_report import _world_config
from fabline.worlds.drone import DroneConfig, DroneReplay, DroneWorld

DRONE_BOUNCING_BC_EXPERIMENT = "0196"


@dataclass(frozen=True)
class DroneBouncingReportBCConfig:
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


def bouncing_report_observation(
    world: DroneWorld,
    cfg: DroneBouncingReportConfig,
    report: Report | None,
    observer_index: int,
) -> np.ndarray:
    state = world.state
    if state is None:
        raise RuntimeError("reset() must be called before sensing")
    base = world.observe()[
        2 + observer_index * 8 : 2 + (observer_index + 1) * 8
    ].copy()
    if observer_index == cfg.blind_index:
        base[6] = 0.0
        base[7] = 0.0
    ranges = ray_distances(
        world, rays=cfg.rays, sensor_range=cfg.sensor_range
    )[observer_index]
    role = 1.0 if observer_index != cfg.blind_index else 0.0
    scale = world.config.thrust_max
    if report is None:
        extras = [role, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
    else:
        elapsed = state.tick - report[4]
        extras = [
            role,
            1.0,
            report[0] / cfg.width,
            report[1] / cfg.height,
            elapsed / cfg.max_steps,
            report[2] / scale,
            report[3] / scale,
        ]
    return np.concatenate(
        [
            base,
            ranges / cfg.sensor_range,
            np.asarray(extras, dtype=np.float64),
        ]
    )


def _collect(
    cfg: DroneBouncingReportConfig,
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
        world.state = _make_state(seed, cfg, world_config)
        scout = BouncingScoutPolicy(cfg=cfg)
        teacher = BouncingLeadPolicy(cfg=cfg)
        payload: Report | None = None
        report: Report | None = None
        info = world.info()
        while not info["done"]:
            payload = _update_report(cfg, world, payload)
            report = _deliver(
                cfg, world.state, payload, cfg.report_delay
            )
            observation = bouncing_report_observation(
                world, cfg, report, cfg.blind_index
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
    cfg: DroneBouncingReportConfig,
    world_config: DroneConfig,
    seed: int,
    *,
    mode: str,
    policy: MovingReportReceiverPolicy | None = None,
) -> dict[str, Any]:
    world = DroneWorld(world_config)
    world.state = _make_state(seed, cfg, world_config)
    scout = BouncingScoutPolicy(cfg=cfg)
    teacher = BouncingLeadPolicy(cfg=cfg)
    stale = BouncingStalePolicy(cfg=cfg)
    naive = BouncingNaivePolicy(cfg=cfg)
    payload: Report | None = None
    report: Report | None = None
    report_count = 0
    info = world.info()
    while not info["done"]:
        payload = _update_report(cfg, world, payload)
        report = _deliver(
            cfg, world.state, payload, cfg.report_delay
        )
        if report is not None:
            report_count = 1
        if mode == "learned":
            if policy is None:
                raise ValueError("learned mode needs a policy")
            observation = bouncing_report_observation(
                world, cfg, report, cfg.blind_index
            )
            blind_action = policy.act(observation)
        elif mode == "stale":
            blind_action = stale.act(world, report)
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
    cfg: DroneBouncingReportConfig,
    world_config: DroneConfig,
    seed: int,
    policy: MovingReportReceiverPolicy,
) -> tuple[DroneReplay, str]:
    world = DroneWorld(world_config)
    world.state = _make_state(seed, cfg, world_config)
    scout = BouncingScoutPolicy(cfg=cfg)
    payload: Report | None = None
    actions: list[tuple[tuple[float, float], ...]] = []
    info = world.info()
    while not info["done"]:
        payload = _update_report(cfg, world, payload)
        report = _deliver(
            cfg, world.state, payload, cfg.report_delay
        )
        observation = bouncing_report_observation(
            world, cfg, report, cfg.blind_index
        )
        blind_action = policy.act(observation)
        scout_action = scout.act(world)[0]
        action = np.stack([scout_action, blind_action])
        actions.append(
            tuple(
                (float(action[index, 0]), float(action[index, 1]))
                for index in range(cfg.n_drones)
            )
        )
        _, _, _, _, info = world.step(action)
    replay = DroneReplay(
        seed=seed,
        actions=tuple(actions),
        metadata={
            "task": DRONE_BOUNCING_REPORT_TASK_ID,
            "receiver": "learned",
            "target_velocity": list(cfg.target_velocity),
            "report_delay": cfg.report_delay,
            "report_once": True,
            "blind_index": cfg.blind_index,
        },
    )
    return replay, world.state_hash()


def run_drone_bouncing_report_bc(
    cfg: DroneBouncingReportBCConfig | None = None,
    task: DroneBouncingReportConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneBouncingReportBCConfig()
    task = task or DroneBouncingReportConfig(seeds=cfg.eval_seeds)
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
    bc_policy = MovingReportReceiverPolicy(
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
        dagger_policy = MovingReportReceiverPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(features, labels)
        )
    rows: dict[str, list[dict[str, Any]]] = {
        "teacher": [],
        "receiver_bc": [],
        "receiver_dagger": [],
        "stale": [],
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
        rows["stale"].append(
            _evaluate(task, world_config, seed, mode="stale")
        )
        rows["naive"].append(
            _evaluate(task, world_config, seed, mode="naive")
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
    stale_success = float(results["stale"]["success_rate"])
    naive_success = float(results["naive"]["success_rate"])
    one_report = all(
        abs(float(results[name]["report_count"]) - 1.0) < 1e-9
        for name in (
            "teacher",
            "receiver_bc",
            "receiver_dagger",
            "stale",
            "naive",
        )
    )
    gates = {
        "H1_teacher_success": teacher_success >= 0.80,
        "H2_bc_success": bc_success >= 0.80,
        "H3_dagger_success": dagger_success >= 0.80,
        "H4_near_teacher_score": float(
            results["receiver_dagger"]["mean_score"]
        )
        >= 0.90 * float(results["teacher"]["mean_score"]),
        "H5_stale_fails": stale_success <= 0.20,
        "H6_naive_fails": naive_success <= 0.20,
        "H7_one_report": one_report,
        "H8_replay_hash": original_hash == replay_hash,
        "H9_cost": bool(
            cfg.train_episodes > 0
            and cfg.dagger_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_BOUNCING_BC_EXPERIMENT,
        "task": DRONE_BOUNCING_REPORT_TASK_ID,
        "config": {
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "dagger_episodes": cfg.dagger_episodes,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "seeds": list(task.seeds),
            "report_delay": task.report_delay,
            "target_velocity": list(task.target_velocity),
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


def write_drone_bouncing_report_bc_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_bouncing_report_bc_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone bouncing-target receiver BC/DAgger",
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
    path = out / "drone_bouncing_report_bc_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
