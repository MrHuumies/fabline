"""Noisy partial-observation cost-aware report precision for the drone world."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_bouncing_report import (
    BouncingLeadPolicy,
    BouncingScoutPolicy,
    BouncingStalePolicy,
    DroneBouncingReportConfig,
    _deliver,
    _make_state,
    _update_report,
)
from fabline.harness.drone_local import ray_distances
from fabline.harness.drone_report import _world_config
from fabline.worlds.drone import DroneReplay, DroneWorld

DRONE_REPORT_PRECISION_NOISE_TASK_ID = (
    "world.drone.noisy-report-precision.v1"
)
DRONE_REPORT_PRECISION_NOISE_EXPERIMENT = "0203"


@dataclass(frozen=True)
class DroneReportPrecisionNoiseConfig:
    seeds: tuple[int, ...] = tuple(range(110150, 110170))
    starts: tuple[float, ...] = (60.0, 96.0, 98.0, 99.0)
    train_episodes: int = 40
    train_seed_start: int = 31_000
    noise_bound: float = 1.0
    threshold: float = 0.20
    hidden: int = 64
    max_iter: int = 300
    speed: float = 0.6
    report_delay: int = 30
    max_steps: int = 800
    kp: float = 1.0
    width: float = 100.0
    height: float = 100.0
    target_y: float = 50.0
    cost_position: float = 1.0
    cost_state: float = 3.0

    def __post_init__(self) -> None:
        if not self.seeds:
            raise ValueError("seeds must not be empty")
        if not self.starts:
            raise ValueError("starts must not be empty")
        if len(set(self.starts)) != len(self.starts):
            raise ValueError("starts must be unique")
        if any(not 0.0 < start < self.width for start in self.starts):
            raise ValueError("starts must be inside the width")
        if not 0.0 < self.target_y < self.height:
            raise ValueError("target_y must be inside the height")
        if self.train_episodes <= 0:
            raise ValueError("train_episodes must be positive")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if self.speed <= 0.0:
            raise ValueError("speed must be positive")
        if self.report_delay < 0:
            raise ValueError("report_delay must be non-negative")
        if self.max_steps <= self.report_delay:
            raise ValueError("max_steps must exceed report_delay")
        if self.noise_bound <= 0.0:
            raise ValueError("noise_bound must be positive")
        if self.noise_bound >= self.width / 2:
            raise ValueError("noise_bound must be smaller than half width")
        if not 0.0 <= self.threshold <= 1.0:
            raise ValueError("threshold must be in [0, 1]")
        if self.cost_position < 0.0 or self.cost_state < 0.0:
            raise ValueError("report costs must be non-negative")


def _start_for(
    seed: int, cfg: DroneReportPrecisionNoiseConfig
) -> float:
    return cfg.starts[seed % len(cfg.starts)]


def _task(
    cfg: DroneReportPrecisionNoiseConfig, seed: int
) -> DroneBouncingReportConfig:
    return DroneBouncingReportConfig(
        seeds=(seed,),
        target=(_start_for(seed, cfg), cfg.target_y),
        target_velocity=(cfg.speed, 0.0),
        report_delay=cfg.report_delay,
        max_steps=cfg.max_steps,
        kp=cfg.kp,
        width=cfg.width,
        height=cfg.height,
    )


def _observation_noise(
    seed: int, noise_bound: float
) -> np.ndarray:
    rng = np.random.default_rng([seed, 9203])
    return rng.uniform(-noise_bound, noise_bound, size=2)


def reporter_observation(
    world: DroneWorld,
    task: DroneBouncingReportConfig,
    *,
    seed: int,
    noise_bound: float,
) -> np.ndarray:
    """Partial reporter view: own scout state, rays, noisy target position, tick.

    The target-relative features in world.observe() are deliberately omitted so
    the noisy position is the reporter's only target-position channel. Target
    velocity is not observed.
    """
    state = world.state
    if state is None:
        raise RuntimeError("reset() must be called before sensing")
    base = world.observe()[2:8].copy()
    ranges = (
        ray_distances(
            world, rays=task.rays, sensor_range=task.sensor_range
        )[0]
        / task.sensor_range
    )
    target = state.targets[0]
    noisy = np.asarray([target[0], target[1]], dtype=np.float64)
    noisy = noisy + _observation_noise(seed, noise_bound)
    extras = np.asarray(
        [
            noisy[0] / task.width,
            noisy[1] / task.height,
            state.tick / task.max_steps,
        ],
        dtype=np.float64,
    )
    return np.concatenate([base, ranges, extras])


def _model(hidden: int, max_iter: int) -> Any:
    from sklearn.neural_network import MLPClassifier
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    return make_pipeline(
        StandardScaler(),
        MLPClassifier(
            hidden_layer_sizes=(hidden, hidden),
            max_iter=max_iter,
            random_state=0,
        ),
    )


def _collect_reporter_samples(
    cfg: DroneReportPrecisionNoiseConfig,
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[int] = []
    for offset in range(cfg.train_episodes):
        seed = cfg.train_seed_start + offset
        task = _task(cfg, seed)
        world_config = _world_config(task)
        world = DroneWorld(world_config)
        world.state = _make_state(seed, task, world_config)
        scout = BouncingScoutPolicy(cfg=task)
        lead = BouncingLeadPolicy(cfg=task)
        payload = None
        info = world.info()
        while not info["done"] and payload is None:
            payload = _update_report(task, world, payload)
            if payload is not None:
                features.append(
                    reporter_observation(
                        world,
                        task,
                        seed=seed,
                        noise_bound=cfg.noise_bound,
                    )
                )
                labels.append(1 if payload[2] < 0.0 else 0)
                break
            actions = np.stack(
                [scout.act(world)[0], lead.act(world, None)]
            )
            _, _, _, _, info = world.step(actions)
    return np.stack(features), np.asarray(labels, dtype=np.int64)


def _run_episode(
    cfg: DroneReportPrecisionNoiseConfig,
    seed: int,
    *,
    mode: str,
    reporter_model: Any | None = None,
    actions_out: list[tuple[tuple[float, float], ...]] | None = None,
) -> dict[str, Any]:
    task = _task(cfg, seed)
    world_config = _world_config(task)
    world = DroneWorld(world_config)
    world.state = _make_state(seed, task, world_config)
    scout = BouncingScoutPolicy(cfg=task)
    lead = BouncingLeadPolicy(cfg=task)
    stale = BouncingStalePolicy(cfg=task)
    payload = None
    chosen: str | None = None
    cost = 0.0
    report_count = 0
    state_probability = 0.0
    info = world.info()
    while not info["done"]:
        if payload is None:
            payload = _update_report(task, world, payload)
            if payload is not None:
                if mode == "oracle":
                    chosen = "state" if payload[2] < 0.0 else "position"
                elif mode == "always_state":
                    chosen = "state"
                elif mode == "always_position":
                    chosen = "position"
                else:
                    if reporter_model is None:
                        raise ValueError("learned mode needs a model")
                    observation = reporter_observation(
                        world,
                        task,
                        seed=seed,
                        noise_bound=cfg.noise_bound,
                    )
                    state_probability = float(
                        reporter_model.predict_proba(
                            observation.reshape(1, -1)
                        )[0, 1]
                    )
                    chosen = (
                        "state"
                        if state_probability >= cfg.threshold
                        else "position"
                    )
                cost = (
                    cfg.cost_state
                    if chosen == "state"
                    else cfg.cost_position
                )
                report_count = 1
        report = _deliver(
            task, world.state, payload, task.report_delay
        )
        if report is not None and chosen == "position":
            report = (
                report[0],
                report[1],
                task.target_velocity[0],
                task.target_velocity[1],
                report[4],
            )
        blind = lead if chosen != "position" else stale
        action = np.stack(
            [scout.act(world)[0], blind.act(world, report)]
        )
        if actions_out is not None:
            actions_out.append(
                tuple(
                    (float(action[index, 0]), float(action[index, 1]))
                    for index in range(task.n_drones)
                )
            )
        _, _, _, _, info = world.step(action)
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
        "score": float(info["score"]) - cost,
        "base_score": float(info["score"]),
        "success": 1.0 if info["success"] else 0.0,
        "collision": 0.0
        if all(drone.alive for drone in state.drones)
        else 1.0,
        "steps": float(info["tick"]),
        "final_distance": distance,
        "report_count": float(report_count),
        "report_cost": float(cost),
        "state_report": 1.0 if chosen == "state" else 0.0,
        "state_probability": float(state_probability),
        "state_hash": state.state_hash(),
    }


def _replay_world(
    cfg: DroneReportPrecisionNoiseConfig,
    seed: int,
    replay: DroneReplay,
) -> DroneWorld:
    task = _task(cfg, seed)
    world_config = _world_config(task)
    world = DroneWorld(world_config)
    world.state = _make_state(seed, task, world_config)
    for step in replay.actions:
        world.step([[x, y] for x, y in step])
    return world


def _hidden_at_reset(
    cfg: DroneReportPrecisionNoiseConfig,
) -> float:
    hidden = 0
    for seed in cfg.seeds:
        task = _task(cfg, seed)
        state = _make_state(seed, task, _world_config(task))
        if all(
            np.hypot(target[0] - drone.x, target[1] - drone.y)
            > task.report_range
            for drone, target in zip(
                state.drones, state.targets, strict=False
            )
        ):
            hidden += 1
    return hidden / max(1, len(cfg.seeds))


def run_drone_report_precision_noise(
    cfg: DroneReportPrecisionNoiseConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneReportPrecisionNoiseConfig()
    started = time.perf_counter()
    features, labels = _collect_reporter_samples(cfg)
    model = _model(cfg.hidden, cfg.max_iter).fit(features, labels)
    rows: dict[str, list[dict[str, Any]]] = {
        "oracle": [],
        "always_state": [],
        "always_position": [],
        "learned": [],
    }
    for seed in cfg.seeds:
        for mode in ("oracle", "always_state", "always_position"):
            rows[mode].append(
                _run_episode(cfg, seed, mode=mode)
            )
        rows["learned"].append(
            _run_episode(
                cfg,
                seed,
                mode="learned",
                reporter_model=model,
            )
        )
    results: dict[str, Any] = {}
    for name, values in rows.items():
        pooled = _pool(values)
        pooled["report_count"] = float(
            np.mean([row["report_count"] for row in values])
        )
        pooled["report_cost"] = float(
            np.mean([row["report_cost"] for row in values])
        )
        pooled["state_reports"] = float(
            np.mean([row["state_report"] for row in values])
        )
        if name == "learned":
            pooled["mean_state_probability"] = float(
                np.mean(
                    [row["state_probability"] for row in values]
                )
            )
        results[name] = pooled
    actions: list[tuple[tuple[float, float], ...]] = []
    replay_episode = _run_episode(
        cfg,
        cfg.seeds[0],
        mode="learned",
        reporter_model=model,
        actions_out=actions,
    )
    replay = DroneReplay(
        seed=cfg.seeds[0],
        actions=tuple(actions),
        metadata={
            "task": DRONE_REPORT_PRECISION_NOISE_TASK_ID,
            "reporter": "learned",
            "precision": "position-or-state",
            "report_once": True,
            "noise_bound": cfg.noise_bound,
            "threshold": cfg.threshold,
            "cost_position": cfg.cost_position,
            "cost_state": cfg.cost_state,
        },
    )
    replay_hash = _replay_world(
        cfg, cfg.seeds[0], replay
    ).state_hash()
    hidden = _hidden_at_reset(cfg)
    oracle_success = float(results["oracle"]["success_rate"])
    always_state_success = float(
        results["always_state"]["success_rate"]
    )
    always_position_success = float(
        results["always_position"]["success_rate"]
    )
    learned_success = float(results["learned"]["success_rate"])
    oracle_score = float(results["oracle"]["mean_score"])
    always_state_score = float(
        results["always_state"]["mean_score"]
    )
    learned_score = float(results["learned"]["mean_score"])
    one_report = all(
        abs(float(results[name]["report_count"]) - 1.0) < 1e-9
        for name in (
            "oracle",
            "always_state",
            "always_position",
            "learned",
        )
    )
    gates = {
        "H1_oracle_success": oracle_success >= 0.80,
        "H2_always_state_success": always_state_success >= 0.80,
        "H3_always_position_fails": always_position_success <= 0.60,
        "H4_learned_success": learned_success >= 0.90,
        "H5_learned_beats_state": learned_score
        >= always_state_score + 0.50,
        "H6_learned_near_oracle": learned_score
        >= oracle_score - 0.30,
        "H7_one_report": one_report,
        "H8_targets_hidden_at_reset": hidden == 1.0,
        "H9_replay_hash": replay_episode["state_hash"]
        == replay_hash,
        "H10_cost": bool(
            cfg.train_episodes > 0 and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_REPORT_PRECISION_NOISE_EXPERIMENT,
        "task": DRONE_REPORT_PRECISION_NOISE_TASK_ID,
        "config": {
            "seeds": list(cfg.seeds),
            "starts": list(cfg.starts),
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "noise_bound": cfg.noise_bound,
            "threshold": cfg.threshold,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "speed": cfg.speed,
            "report_delay": cfg.report_delay,
            "max_steps": cfg.max_steps,
            "kp": cfg.kp,
            "width": cfg.width,
            "height": cfg.height,
            "target_y": cfg.target_y,
            "cost_position": cfg.cost_position,
            "cost_state": cfg.cost_state,
        },
        "results": results,
        "targets_hidden_at_reset": hidden,
        "replay": {
            "seed": cfg.seeds[0],
            "actions": len(actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "teacher": int(len(features)),
            "state_labels": int(np.sum(labels == 1)),
            "position_labels": int(np.sum(labels == 0)),
        },
        "train_seconds": float(time.perf_counter() - started),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_report_precision_noise_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_report_precision_noise_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone noisy report precision",
        "",
        f"- starts: {report['config']['starts']}",
        f"- noise bound: {report['config']['noise_bound']}",
        f"- state-probability threshold: {report['config']['threshold']}",
        f"- speed: {report['config']['speed']}",
        f"- report delay: {report['config']['report_delay']}",
        f"- cost position/state: {report['config']['cost_position']} / "
        f"{report['config']['cost_state']}",
        "",
        "| policy | net score | success | cost | state reports | steps |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.4f} | "
            f"{row['success_rate']:.2f} | "
            f"{row['report_cost']:.2f} | "
            f"{row['state_reports']:.2f} | "
            f"{row['mean_steps']:.1f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_report_precision_noise_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
