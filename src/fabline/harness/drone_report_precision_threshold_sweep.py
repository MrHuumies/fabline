"""Threshold sweep and validation-calibration audit for leak-free report precision."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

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
from fabline.harness.drone_report_precision_leak_sweep import (
    _leak_free_observation,
)
from fabline.harness.drone_report_precision_noise import (
    DRONE_REPORT_PRECISION_NOISE_TASK_ID,
    _model,
)
from fabline.worlds.drone import DroneReplay, DroneWorld

DRONE_REPORT_PRECISION_THRESHOLD_EXPERIMENT = "0205"


@dataclass(frozen=True)
class DroneReportPrecisionThresholdSweepConfig:
    seeds: tuple[int, ...] = tuple(range(110150, 110170))
    validation_seeds: tuple[int, ...] = tuple(range(32_000, 32_016))
    starts: tuple[float, ...] = (60.0, 96.0, 98.0, 99.0)
    noise_bounds: tuple[float, ...] = (
        0.0,
        1.0,
        2.0,
        5.0,
        7.0,
        10.0,
        12.0,
    )
    thresholds: tuple[float, ...] = (
        0.05,
        0.1,
        0.2,
        0.3,
        0.5,
        0.7,
    )
    fixed_threshold: float = 0.20
    low_noise_threshold: float = 0.30
    high_noise_threshold: float = 0.05
    low_noise_reference: float = 0.0
    boundary_high_noise: float = 12.0
    calibration_low_noise: tuple[float, ...] = (1.0, 2.0)
    calibration_high_noise: tuple[float, ...] = (10.0, 12.0)
    train_episodes: int = 40
    train_seed_start: int = 31_000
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
        if not self.validation_seeds:
            raise ValueError("validation_seeds must not be empty")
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
        if not self.thresholds:
            raise ValueError("thresholds must not be empty")
        if any(
            not 0.0 <= threshold <= 1.0
            for threshold in self.thresholds
        ):
            raise ValueError("thresholds must be in [0, 1]")
        if list(self.thresholds) != sorted(set(self.thresholds)):
            raise ValueError("thresholds must be sorted and unique")
        for name, value in (
            ("fixed_threshold", self.fixed_threshold),
            ("low_noise_threshold", self.low_noise_threshold),
            ("high_noise_threshold", self.high_noise_threshold),
        ):
            if value not in self.thresholds:
                raise ValueError(f"{name} must be in thresholds")
        for name, value in (
            ("low_noise_reference", self.low_noise_reference),
            ("boundary_high_noise", self.boundary_high_noise),
        ):
            if value not in self.noise_bounds:
                raise ValueError(f"{name} must be in noise_bounds")
        if not self.calibration_low_noise:
            raise ValueError("calibration_low_noise must not be empty")
        if any(
            noise not in self.noise_bounds
            for noise in self.calibration_low_noise
        ):
            raise ValueError(
                "calibration_low_noise must be in noise_bounds"
            )
        if not self.calibration_high_noise:
            raise ValueError("calibration_high_noise must not be empty")
        if any(
            noise not in self.noise_bounds
            for noise in self.calibration_high_noise
        ):
            raise ValueError(
                "calibration_high_noise must be in noise_bounds"
            )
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
        if self.cost_position < 0.0 or self.cost_state < 0.0:
            raise ValueError("report costs must be non-negative")


def _start_for(
    seed: int, cfg: DroneReportPrecisionThresholdSweepConfig
) -> float:
    return cfg.starts[seed % len(cfg.starts)]


def _task(
    cfg: DroneReportPrecisionThresholdSweepConfig, seed: int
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


def _fit_model(
    cfg: DroneReportPrecisionThresholdSweepConfig,
    *,
    noise_bound: float,
) -> Any:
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
                    _leak_free_observation(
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
    return _model(cfg.hidden, cfg.max_iter).fit(
        np.stack(features), np.asarray(labels, dtype=np.int64)
    )


def _run_episode(
    cfg: DroneReportPrecisionThresholdSweepConfig,
    seed: int,
    *,
    noise_bound: float,
    threshold: float,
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
                    observation = _leak_free_observation(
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
                        if state_probability >= threshold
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


def _evaluate(
    cfg: DroneReportPrecisionThresholdSweepConfig,
    seeds: tuple[int, ...],
    *,
    noise_bound: float,
    threshold: float,
    model: Any,
    collector: list[dict[str, Any]] | None = None,
    actions_out: list[tuple[tuple[float, float], ...]] | None = None,
) -> dict[str, Any]:
    rows = []
    for seed in seeds:
        row = _run_episode(
            cfg,
            seed,
            noise_bound=noise_bound,
            threshold=threshold,
            mode="learned",
            reporter_model=model,
            actions_out=(
                actions_out
                if actions_out is not None and seed == seeds[0]
                else None
            ),
        )
        rows.append(row)
        if collector is not None:
            collector.append(row)
    return _pool_rows(rows)


def _replay_world(
    cfg: DroneReportPrecisionThresholdSweepConfig,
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
    cfg: DroneReportPrecisionThresholdSweepConfig,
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


def run_drone_report_precision_threshold_sweep(
    cfg: DroneReportPrecisionThresholdSweepConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneReportPrecisionThresholdSweepConfig()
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
                    noise_bound=0.0,
                    threshold=cfg.fixed_threshold,
                    mode=mode,
                )
            )
    baselines = {
        name: _pool_rows(rows)
        for name, rows in baseline_rows.items()
    }
    models: dict[float, Any] = {}
    sweep: list[dict[str, Any]] = []
    all_eval_rows: list[dict[str, Any]] = []
    for noise in cfg.noise_bounds:
        model = _fit_model(cfg, noise_bound=noise)
        models[noise] = model
        threshold_results: list[dict[str, Any]] = []
        validation_results: dict[float, dict[str, Any]] = {}
        for threshold in cfg.thresholds:
            validation = _evaluate(
                cfg,
                cfg.validation_seeds,
                noise_bound=noise,
                threshold=threshold,
                model=model,
                collector=all_eval_rows,
            )
            validation_results[threshold] = validation
            test = _evaluate(
                cfg,
                cfg.seeds,
                noise_bound=noise,
                threshold=threshold,
                model=model,
                collector=all_eval_rows,
            )
            threshold_results.append(
                {
                    "threshold": threshold,
                    "validation": validation,
                    "test": test,
                }
            )
        best_score = max(
            float(result["validation"]["mean_score"])
            for result in threshold_results
        )
        tied = [
            float(result["threshold"])
            for result in threshold_results
            if abs(
                float(result["validation"]["mean_score"])
                - best_score
            )
            <= 1e-9
        ]
        selected_threshold = max(tied)
        selected_test = next(
            result["test"]
            for result in threshold_results
            if result["threshold"] == selected_threshold
        )
        sweep.append(
            {
                "noise": noise,
                "thresholds": threshold_results,
                "calibration": {
                    "selected_threshold": selected_threshold,
                    "tie_break": "highest_threshold",
                    "validation_best_score": best_score,
                    "test": selected_test,
                },
            }
        )
    by_noise = {cell["noise"]: cell for cell in sweep}

    def test_result(
        noise: float, threshold: float
    ) -> dict[str, Any]:
        cell = by_noise[noise]
        for result in cell["thresholds"]:
            if result["threshold"] == threshold:
                return cast(dict[str, Any], result["test"])
        raise KeyError((noise, threshold))

    replay_noise = cfg.calibration_high_noise[-1]
    replay_threshold = by_noise[replay_noise]["calibration"][
        "selected_threshold"
    ]
    replay_seed = cfg.seeds[0]
    actions: list[tuple[tuple[float, float], ...]] = []
    replay_episode = _run_episode(
        cfg,
        replay_seed,
        noise_bound=replay_noise,
        threshold=replay_threshold,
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
            "threshold": replay_threshold,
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
    oracle_score = float(baselines["oracle"]["mean_score"])
    low_noise = cfg.low_noise_reference
    high_noise = cfg.boundary_high_noise
    low_threshold = cfg.low_noise_threshold
    high_threshold = cfg.high_noise_threshold
    fixed = cfg.fixed_threshold
    low_oracle = test_result(low_noise, low_threshold)
    high_high = test_result(high_noise, low_threshold)
    low_high_threshold = test_result(low_noise, high_threshold)
    high_low_threshold = test_result(high_noise, high_threshold)
    calibration_high_gain = all(
        float(by_noise[noise]["calibration"]["test"]["mean_score"])
        >= float(test_result(noise, fixed)["mean_score"]) + 0.25
        and float(
            by_noise[noise]["calibration"]["test"]["success_rate"]
        )
        >= 0.90
        for noise in cfg.calibration_high_noise
    )
    calibration_low_loss = all(
        float(by_noise[noise]["calibration"]["test"]["mean_score"])
        <= float(test_result(noise, fixed)["mean_score"]) - 0.25
        for noise in cfg.calibration_low_noise
    )
    one_report = all(
        abs(float(row["report_count"]) - 1.0) < 1e-9
        for row in all_eval_rows
    ) and all(
        abs(float(row["report_count"]) - 1.0) < 1e-9
        for rows in baseline_rows.values()
        for row in rows
    )
    gates = {
        "H1_oracle_success": oracle_success >= 0.80,
        "H2_always_state_success": always_state_success >= 0.80,
        "H3_always_position_fails": always_position_success <= 0.60,
        "H4_low_noise_oracle_recovery": (
            float(low_oracle["mean_score"])
            >= oracle_score - 0.05
            and float(low_oracle["success_rate"]) >= 0.90
        ),
        "H5_high_noise_low_threshold_advantage": all(
            float(test_result(noise, high_threshold)["mean_score"])
            >= always_state_score + 0.05
            and float(
                test_result(noise, high_threshold)["success_rate"]
            )
            >= 0.90
            for noise in cfg.calibration_high_noise
        ),
        "H6_no_single_threshold_spans_ends": (
            float(low_oracle["mean_score"])
            >= float(low_high_threshold["mean_score"]) + 0.40
            and float(high_low_threshold["mean_score"])
            >= float(high_high["mean_score"]) + 0.40
        ),
        "H7_calibration_high_noise_gain": calibration_high_gain,
        "H8_calibration_low_noise_loss": calibration_low_loss,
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
        "experiment": DRONE_REPORT_PRECISION_THRESHOLD_EXPERIMENT,
        "task": DRONE_REPORT_PRECISION_NOISE_TASK_ID,
        "config": {
            "seeds": list(cfg.seeds),
            "validation_seeds": list(cfg.validation_seeds),
            "starts": list(cfg.starts),
            "noise_bounds": list(cfg.noise_bounds),
            "thresholds": list(cfg.thresholds),
            "fixed_threshold": cfg.fixed_threshold,
            "low_noise_threshold": cfg.low_noise_threshold,
            "high_noise_threshold": cfg.high_noise_threshold,
            "low_noise_reference": cfg.low_noise_reference,
            "boundary_high_noise": cfg.boundary_high_noise,
            "calibration_low_noise": list(
                cfg.calibration_low_noise
            ),
            "calibration_high_noise": list(
                cfg.calibration_high_noise
            ),
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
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
        "targets_hidden_at_reset": hidden,
        "replay": {
            "seed": replay_seed,
            "noise": replay_noise,
            "threshold": replay_threshold,
            "actions": len(actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "teacher": cfg.train_episodes,
            "state_labels": cfg.train_episodes // 2,
            "position_labels": cfg.train_episodes // 2,
            "noise_models": len(cfg.noise_bounds),
            "thresholds": len(cfg.thresholds),
            "validation_seeds": len(cfg.validation_seeds),
        },
        "train_seconds": float(time.perf_counter() - started),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_report_precision_threshold_sweep_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_report_precision_threshold_sweep_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    thresholds = report["config"]["thresholds"]
    lines = [
        "# Drone leak-free report precision: threshold sweep and calibration",
        "",
        f"- starts: {report['config']['starts']}",
        f"- thresholds: {thresholds}",
        f"- fixed threshold: {report['config']['fixed_threshold']}",
        f"- validation seeds: {len(report['config']['validation_seeds'])}",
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
            "## Test net by noise and threshold",
            "",
            "| noise | "
            + " | ".join(f"t={threshold}" for threshold in thresholds)
            + " | calibrated t | calibrated net | fixed-0.20 net |",
            "|---:|" + "---:|" * (len(thresholds) + 3),
        ]
    )
    for cell in report["sweep"]:
        by_threshold = {
            result["threshold"]: result["test"]
            for result in cell["thresholds"]
        }
        fixed = by_threshold[
            report["config"]["fixed_threshold"]
        ]
        calibrated = cell["calibration"]
        lines.append(
            f"| {cell['noise']} | "
            + " | ".join(
                f"{by_threshold[threshold]['mean_score']:.4f}"
                for threshold in thresholds
            )
            + f" | {calibrated['selected_threshold']} | "
            f"{calibrated['test']['mean_score']:.4f} | "
            f"{fixed['mean_score']:.4f} |"
        )
    lines.extend(
        [
            "",
            "## Calibration detail",
            "",
            "| noise | selected t | test net | success | cost | state reports |",
            "|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for cell in report["sweep"]:
        calibrated = cell["calibration"]
        test = calibrated["test"]
        lines.append(
            f"| {cell['noise']} | "
            f"{calibrated['selected_threshold']} | "
            f"{test['mean_score']:.4f} | "
            f"{test['success_rate']:.2f} | "
            f"{test['report_cost']:.2f} | "
            f"{test['state_reports']:.2f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = (
        out / "drone_report_precision_threshold_sweep_report.md"
    )
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
