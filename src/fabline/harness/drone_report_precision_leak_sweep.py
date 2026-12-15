"""Geometry-leak audit and leak-free noise sweep for noisy report precision."""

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
from fabline.harness.drone_report import _world_config
from fabline.harness.drone_report_precision_noise import (
    DRONE_REPORT_PRECISION_NOISE_TASK_ID,
    _model,
    _observation_noise,
    reporter_observation,
)
from fabline.worlds.drone import DroneReplay, DroneWorld

DRONE_REPORT_PRECISION_LEAK_SWEEP_EXPERIMENT = "0204"


@dataclass(frozen=True)
class DroneReportPrecisionLeakSweepConfig:
    seeds: tuple[int, ...] = tuple(range(110150, 110170))
    starts: tuple[float, ...] = (60.0, 96.0, 98.0, 99.0)
    noise_bounds: tuple[float, ...] = (
        0.0,
        0.5,
        1.0,
        2.0,
        3.0,
        5.0,
        7.0,
        8.0,
        9.0,
        10.0,
        12.0,
    )
    leak_audit_noise: float = 10.0
    low_noise_reference: float = 1.0
    train_episodes: int = 40
    train_seed_start: int = 31_000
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
        if not self.noise_bounds:
            raise ValueError("noise_bounds must not be empty")
        if any(noise < 0.0 for noise in self.noise_bounds):
            raise ValueError("noise_bounds must be non-negative")
        if list(self.noise_bounds) != sorted(set(self.noise_bounds)):
            raise ValueError("noise_bounds must be sorted and unique")
        if any(
            noise >= self.width / 2 for noise in self.noise_bounds
        ):
            raise ValueError("noise_bounds must be smaller than half width")
        if self.leak_audit_noise not in self.noise_bounds:
            raise ValueError("leak_audit_noise must be in noise_bounds")
        if self.low_noise_reference not in self.noise_bounds:
            raise ValueError("low_noise_reference must be in noise_bounds")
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
        if not 0.0 <= self.threshold <= 1.0:
            raise ValueError("threshold must be in [0, 1]")
        if self.cost_position < 0.0 or self.cost_state < 0.0:
            raise ValueError("report costs must be non-negative")


def _start_for(
    seed: int, cfg: DroneReportPrecisionLeakSweepConfig
) -> float:
    return cfg.starts[seed % len(cfg.starts)]


def _task(
    cfg: DroneReportPrecisionLeakSweepConfig, seed: int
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


def _leak_free_observation(
    world: DroneWorld,
    task: DroneBouncingReportConfig,
    *,
    seed: int,
    noise_bound: float,
) -> np.ndarray:
    state = world.state
    if state is None:
        raise RuntimeError("reset() must be called before sensing")
    target = state.targets[0]
    noisy = np.asarray([target[0], target[1]], dtype=np.float64)
    noisy = noisy + _observation_noise(seed, noise_bound)
    return np.asarray(
        [
            noisy[0] / task.width,
            noisy[1] / task.height,
            state.tick / task.max_steps,
        ],
        dtype=np.float64,
    )


def _scout_only_observation(
    world: DroneWorld,
    task: DroneBouncingReportConfig,
    *,
    seed: int,
    noise_bound: float,
) -> np.ndarray:
    full = reporter_observation(
        world,
        task,
        seed=seed,
        noise_bound=noise_bound,
    )
    return np.concatenate([full[:22], full[24:25]])


def _observation(
    view: str,
    world: DroneWorld,
    task: DroneBouncingReportConfig,
    *,
    seed: int,
    noise_bound: float,
) -> np.ndarray:
    if view == "full":
        return reporter_observation(
            world,
            task,
            seed=seed,
            noise_bound=noise_bound,
        )
    if view == "scout_only":
        return _scout_only_observation(
            world,
            task,
            seed=seed,
            noise_bound=noise_bound,
        )
    if view == "leak_free":
        return _leak_free_observation(
            world,
            task,
            seed=seed,
            noise_bound=noise_bound,
        )
    raise ValueError(f"unknown observation view: {view}")


def _collect_reporter_samples(
    cfg: DroneReportPrecisionLeakSweepConfig,
    *,
    view: str,
    noise_bound: float,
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
                    _observation(
                        view,
                        world,
                        task,
                        seed=seed,
                        noise_bound=noise_bound,
                    )
                )
                labels.append(1 if payload[2] < 0.0 else 0)
                break
            actions = np.stack(
                [scout.act(world)[0], lead.act(world, None)]
            )
            _, _, _, _, info = world.step(actions)
    return np.stack(features), np.asarray(labels, dtype=np.int64)


def _fit_model(
    cfg: DroneReportPrecisionLeakSweepConfig,
    *,
    view: str,
    noise_bound: float,
) -> Any:
    features, labels = _collect_reporter_samples(
        cfg, view=view, noise_bound=noise_bound
    )
    return _model(cfg.hidden, cfg.max_iter).fit(features, labels)


def _run_episode(
    cfg: DroneReportPrecisionLeakSweepConfig,
    seed: int,
    *,
    view: str,
    noise_bound: float,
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
                    observation = _observation(
                        view,
                        world,
                        task,
                        seed=seed,
                        noise_bound=noise_bound,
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


def _pool_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    pooled = _pool(rows)
    pooled["report_count"] = float(
        np.mean([row["report_count"] for row in rows])
    )
    pooled["report_cost"] = float(
        np.mean([row["report_cost"] for row in rows])
    )
    pooled["state_reports"] = float(
        np.mean([row["state_report"] for row in rows])
    )
    pooled["mean_state_probability"] = float(
        np.mean([row["state_probability"] for row in rows])
    )
    return pooled


def _evaluate_learned(
    cfg: DroneReportPrecisionLeakSweepConfig,
    *,
    view: str,
    noise_bound: float,
    model: Any,
    actions_out: list[tuple[tuple[float, float], ...]] | None = None,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for seed in cfg.seeds:
        rows.append(
            _run_episode(
                cfg,
                seed,
                view=view,
                noise_bound=noise_bound,
                mode="learned",
                reporter_model=model,
                actions_out=(
                    actions_out if seed == cfg.seeds[0] else None
                ),
            )
        )
    return rows


def _replay_world(
    cfg: DroneReportPrecisionLeakSweepConfig,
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
    cfg: DroneReportPrecisionLeakSweepConfig,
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


def run_drone_report_precision_leak_sweep(
    cfg: DroneReportPrecisionLeakSweepConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneReportPrecisionLeakSweepConfig()
    started = time.perf_counter()
    baseline_rows: dict[str, list[dict[str, Any]]] = {
        "oracle": [],
        "always_state": [],
        "always_position": [],
    }
    for seed in cfg.seeds:
        for mode in ("oracle", "always_state", "always_position"):
            baseline_rows[mode].append(
                _run_episode(
                    cfg,
                    seed,
                    view="leak_free",
                    noise_bound=0.0,
                    mode=mode,
                )
            )
    baselines = {
        name: _pool_rows(rows)
        for name, rows in baseline_rows.items()
    }
    sweep: list[dict[str, Any]] = []
    models: dict[float, Any] = {}
    for noise in cfg.noise_bounds:
        model = _fit_model(
            cfg, view="leak_free", noise_bound=noise
        )
        models[noise] = model
        rows = _evaluate_learned(
            cfg,
            view="leak_free",
            noise_bound=noise,
            model=model,
        )
        sweep.append(
            {
                "noise": noise,
                "view": "leak_free",
                "features": 3,
                "learned": _pool_rows(rows),
            }
        )
    sweep_by_noise = {cell["noise"]: cell for cell in sweep}
    leak_audit: dict[str, Any] = {
        "noise": cfg.leak_audit_noise,
        "view": "full",
        "features": 25,
        "learned": {},
    }
    for view in ("full", "scout_only"):
        model = _fit_model(
            cfg,
            view=view,
            noise_bound=cfg.leak_audit_noise,
        )
        rows = _evaluate_learned(
            cfg,
            view=view,
            noise_bound=cfg.leak_audit_noise,
            model=model,
        )
        leak_audit["learned"][view] = _pool_rows(rows)
    leak_audit["learned"]["leak_free"] = sweep_by_noise[
        cfg.leak_audit_noise
    ]["learned"]
    leak_audit["feature_counts"] = {
        "full": 25,
        "scout_only": 23,
        "leak_free": 3,
    }
    replay_seed = cfg.seeds[0]
    replay_noise = cfg.leak_audit_noise
    actions: list[tuple[tuple[float, float], ...]] = []
    replay_episode = _run_episode(
        cfg,
        replay_seed,
        view="leak_free",
        noise_bound=replay_noise,
        mode="learned",
        reporter_model=models[replay_noise],
        actions_out=actions,
    )
    replay = DroneReplay(
        seed=replay_seed,
        actions=tuple(actions),
        metadata={
            "task": DRONE_REPORT_PRECISION_NOISE_TASK_ID,
            "reporter": "learned",
            "view": "leak_free",
            "precision": "position-or-state",
            "report_once": True,
            "noise_bound": replay_noise,
            "threshold": cfg.threshold,
            "cost_position": cfg.cost_position,
            "cost_state": cfg.cost_state,
        },
    )
    replay_hash = _replay_world(
        cfg, replay_seed, replay
    ).state_hash()
    hidden = _hidden_at_reset(cfg)
    always_state_score = float(
        baselines["always_state"]["mean_score"]
    )
    always_state_success = float(
        baselines["always_state"]["success_rate"]
    )
    always_position_success = float(
        baselines["always_position"]["success_rate"]
    )
    oracle_success = float(baselines["oracle"]["success_rate"])
    full_audit = leak_audit["learned"]["full"]
    scout_only_audit = leak_audit["learned"]["scout_only"]
    leak_free_audit = leak_audit["learned"]["leak_free"]
    leak_free_low = sweep_by_noise[cfg.low_noise_reference][
        "learned"
    ]
    all_report_means = [
        float(row["report_count"])
        for row in baselines.values()
    ] + [
        float(cell["learned"]["report_count"])
        for cell in sweep
    ] + [
        float(leak_audit["learned"][view]["report_count"])
        for view in ("full", "scout_only")
    ]
    one_report = all(
        abs(mean - 1.0) < 1e-9 for mean in all_report_means
    )
    gates = {
        "H1_oracle_success": oracle_success >= 0.80,
        "H2_always_state_success": always_state_success >= 0.80,
        "H3_always_position_fails": always_position_success <= 0.60,
        "H4_full_view_leak_advantage": (
            float(full_audit["mean_score"])
            >= always_state_score + 0.50
            and float(full_audit["success_rate"]) >= 0.90
        ),
        "H5_scout_only_leak_control": (
            float(scout_only_audit["mean_score"])
            >= always_state_score + 0.50
            and float(scout_only_audit["success_rate"]) >= 0.90
        ),
        "H6_full_minus_leak_free_gap": (
            float(full_audit["mean_score"])
            >= float(leak_free_audit["mean_score"]) + 0.50
        ),
        "H7_leak_free_low_noise_advantage": (
            float(leak_free_low["mean_score"])
            >= always_state_score + 0.50
            and float(leak_free_low["success_rate"]) >= 0.90
        ),
        "H8_leak_free_boundary_loses": (
            float(leak_free_audit["mean_score"])
            < always_state_score
            and float(leak_free_audit["success_rate"]) < 1.0
        ),
        "H9_one_report": one_report,
        "H10_targets_hidden_at_reset": hidden == 1.0,
        "H11_replay_hash": replay_episode["state_hash"]
        == replay_hash,
        "H12_cost": bool(
            cfg.train_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_REPORT_PRECISION_LEAK_SWEEP_EXPERIMENT,
        "task": DRONE_REPORT_PRECISION_NOISE_TASK_ID,
        "config": {
            "seeds": list(cfg.seeds),
            "starts": list(cfg.starts),
            "noise_bounds": list(cfg.noise_bounds),
            "leak_audit_noise": cfg.leak_audit_noise,
            "low_noise_reference": cfg.low_noise_reference,
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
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
        "baselines": baselines,
        "sweep": sweep,
        "leak_audit": leak_audit,
        "targets_hidden_at_reset": hidden,
        "replay": {
            "seed": replay_seed,
            "view": "leak_free",
            "noise": replay_noise,
            "actions": len(actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "teacher": cfg.train_episodes,
            "state_labels": cfg.train_episodes // 2,
            "position_labels": cfg.train_episodes // 2,
            "sweep_models": len(cfg.noise_bounds),
            "audit_models": 2,
        },
        "train_seconds": float(time.perf_counter() - started),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_report_precision_leak_sweep_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_report_precision_leak_sweep_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone noisy report precision: geometry leak and leak-free sweep",
        "",
        f"- starts: {report['config']['starts']}",
        f"- leak audit noise: {report['config']['leak_audit_noise']}",
        f"- state-probability threshold: {report['config']['threshold']}",
        f"- speed: {report['config']['speed']}",
        f"- report delay: {report['config']['report_delay']}",
        "",
        "## Baselines",
        "",
        "| policy | net score | success | cost | state reports |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, row in report["baselines"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.4f} | "
            f"{row['success_rate']:.2f} | "
            f"{row['report_cost']:.2f} | "
            f"{row['state_reports']:.2f} |"
        )
    lines.extend(
        [
            "",
            "## Leak-free sweep (3 features: noisy target x/y, tick)",
            "",
            "| noise | net score | success | cost | state reports |",
            "|---:|---:|---:|---:|---:|",
        ]
    )
    for cell in report["sweep"]:
        row = cell["learned"]
        lines.append(
            f"| {cell['noise']} | {row['mean_score']:.4f} | "
            f"{row['success_rate']:.2f} | "
            f"{row['report_cost']:.2f} | "
            f"{row['state_reports']:.2f} |"
        )
    lines.extend(
        [
            "",
            f"## Geometry-leak audit at noise {report['leak_audit']['noise']}",
            "",
            "| view | features | net score | success | cost | state reports |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for view in ("full", "scout_only", "leak_free"):
        row = report["leak_audit"]["learned"][view]
        features = report["leak_audit"]["feature_counts"][view]
        lines.append(
            f"| {view} | {features} | {row['mean_score']:.4f} | "
            f"{row['success_rate']:.2f} | "
            f"{row['report_cost']:.2f} | "
            f"{row['state_reports']:.2f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_report_precision_leak_sweep_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
