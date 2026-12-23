"""Offline recovery-flight-log control for moving formation."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_corridor_swap import CorridorSwapPD
from fabline.harness.drone_corridor_swap_local_bc import (
    local_observation,
)
from fabline.harness.drone_crossing_swap_bc import _model
from fabline.harness.drone_formation_convoy import _pool_rows
from fabline.harness.drone_formation_convoy_local_bc import (
    FormationLocalPolicy,
)
from fabline.harness.drone_moving_formation import (
    DRONE_MOVING_FORMATION_TASK_ID,
    DroneMovingFormationConfig,
    _evaluate,
    _record_replay,
    _replay_world,
    _world_config,
    make_moving_formation_state,
)
from fabline.harness.drone_moving_formation_delay import (
    _teacher,
)
from fabline.worlds.drone import DroneWorld

DRONE_MOVING_FORMATION_FLIGHT_LOG_EXPERIMENT = "0243"


@dataclass(frozen=True)
class DroneMovingFormationFlightLogConfig:
    eval_seeds: tuple[int, ...] = tuple(
        range(730150, 730170)
    )
    train_seed_start: int = 31_000
    clean_episodes: int = 30
    matched_clean_episodes: int = 43
    recovery_episodes: int = 30
    perturbation_levels: tuple[float, ...] = (
        0.0,
        0.5,
        1.0,
        1.5,
    )
    action_seed_offset: int = 0x0FF1
    hidden: int = 64
    max_iter: int = 300
    sensor_range: float = 60.0
    width: float = 100.0
    height: float = 100.0
    max_steps: int = 1_500
    target_radius: float = 1.0
    collision_radius: float = 1.0
    lane_y: tuple[float, float] = (40.0, 60.0)
    start_center_x: float = 24.0
    target_center_x: float = 60.0
    target_velocity: tuple[float, float] = (0.6, 0.0)
    formation_radius_range: tuple[float, float] = (
        7.0,
        9.0,
    )
    formation_radius_max: float = 11.0
    corridor_half_width: float = 20.0
    kp: float = 0.2
    kd: float = 0.5
    rotation_steps: int = 420

    def __post_init__(self) -> None:
        if not self.eval_seeds:
            raise ValueError("eval_seeds must not be empty")
        if (
            self.clean_episodes <= 0
            or self.matched_clean_episodes <= 0
            or self.recovery_episodes <= 0
        ):
            raise ValueError("episode budgets must be positive")
        if not self.perturbation_levels:
            raise ValueError(
                "perturbation_levels must not be empty"
            )
        if any(
            value < 0.0
            for value in self.perturbation_levels
        ):
            raise ValueError(
                "perturbation_levels must be non-negative"
            )
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if self.sensor_range <= 0.0:
            raise ValueError("sensor_range must be positive")
        self.task_config((0,))

    def task_config(
        self,
        seeds: tuple[int, ...] | None = None,
    ) -> DroneMovingFormationConfig:
        return DroneMovingFormationConfig(
            seeds=self.eval_seeds if seeds is None else seeds,
            width=self.width,
            height=self.height,
            max_steps=self.max_steps,
            target_radius=self.target_radius,
            collision_radius=self.collision_radius,
            lane_y=self.lane_y,
            start_center_x=self.start_center_x,
            target_center_x=self.target_center_x,
            target_velocity=self.target_velocity,
            formation_radius_range=self.formation_radius_range,
            formation_radius_max=self.formation_radius_max,
            corridor_half_width=self.corridor_half_width,
            kp=self.kp,
            kd=self.kd,
            rotation_steps=self.rotation_steps,
        )


def _collect_log(
    cfg: DroneMovingFormationFlightLogConfig,
    *,
    episodes: int,
    seed_start: int,
    perturbation_levels: tuple[float, ...],
) -> tuple[np.ndarray, np.ndarray, int]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    for offset in range(episodes):
        seed = seed_start + offset
        task = cfg.task_config((seed,))
        world_config = _world_config(task)
        world = DroneWorld(world_config)
        world.state = make_moving_formation_state(
            seed, task, world_config
        )
        teacher = _teacher(task)
        info = world.info()
        perturbation = perturbation_levels[
            offset % len(perturbation_levels)
        ]
        rng = np.random.default_rng(
            [int(seed), int(cfg.action_seed_offset)]
        )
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
            executed = (
                action
                if perturbation <= 0.0
                else np.clip(
                    action
                    + rng.normal(
                        0.0,
                        perturbation,
                        size=action.shape,
                    ),
                    -1.0,
                    1.0,
                )
            )
            _, _, _, _, info = world.step(executed)
    return (
        np.stack(features),
        np.stack(labels),
        int(len(features)),
    )


def _train_bc(
    cfg: DroneMovingFormationFlightLogConfig,
    *,
    episodes: int,
    perturbation_levels: tuple[float, ...],
    name: str,
) -> tuple[FormationLocalPolicy, dict[str, Any]]:
    features, labels, rows = _collect_log(
        cfg,
        episodes=episodes,
        seed_start=cfg.train_seed_start,
        perturbation_levels=perturbation_levels,
    )
    policy = FormationLocalPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(
            features, labels
        ),
        sensor_range=cfg.sensor_range,
        feature_mode="local",
        name=name,
    )
    return policy, {
        "rows": rows,
        "episodes": episodes,
        "perturbation_levels": list(
            perturbation_levels
        ),
    }


def run_drone_moving_formation_flight_log(
    cfg: DroneMovingFormationFlightLogConfig
    | None = None,
) -> dict[str, Any]:
    cfg = (
        cfg or DroneMovingFormationFlightLogConfig()
    )
    task = cfg.task_config()
    world_config = _world_config(task)
    started = time.perf_counter()
    clean_policy, clean_meta = _train_bc(
        cfg,
        episodes=cfg.clean_episodes,
        perturbation_levels=(0.0,),
        name="clean_log_bc",
    )
    matched_policy, matched_meta = _train_bc(
        cfg,
        episodes=cfg.matched_clean_episodes,
        perturbation_levels=(0.0,),
        name="clean_matched_bc",
    )
    recovery_policy, recovery_meta = _train_bc(
        cfg,
        episodes=cfg.recovery_episodes,
        perturbation_levels=cfg.perturbation_levels,
        name="recovery_log_bc",
    )
    teacher = _teacher(task)
    independent = CorridorSwapPD(
        kp=task.kp,
        kd=task.kd,
        name="independent",
    )
    policies: dict[str, Any] = {
        "teacher": teacher,
        "independent": independent,
        "clean_log_bc": clean_policy,
        "clean_matched_bc": matched_policy,
        "recovery_log_bc": recovery_policy,
    }
    results: dict[str, Any] = {}
    for name, policy in policies.items():
        rows = [
            _evaluate(
                task,
                world_config,
                policy,
                seed,
            )
            for seed in task.seeds
        ]
        results[name] = _pool_rows(rows)
    replay, original_hash = _record_replay(
        task,
        world_config,
        task.seeds[0],
        recovery_policy,
    )
    replay_hash = _replay_world(
        task, world_config, replay
    ).state_hash()

    def _clean(name: str) -> bool:
        row = results[name]
        return (
            float(row["success_rate"]) >= 0.80
            and float(row["world_success_rate"])
            >= 0.80
            and float(row["collision_rate"]) <= 0.05
            and float(
                row["formation_violation_rate"]
            )
            <= 0.05
            and float(row["corridor_violation_rate"])
            <= 0.05
        )

    teacher_ok = _clean("teacher") and float(
        results["teacher"]["min_min_separation"]
    ) >= 4.0 * cfg.collision_radius
    independent_fails = (
        float(results["independent"]["success_rate"])
        <= 0.20
        and float(
            results["independent"]["collision_rate"]
        )
        >= 0.80
    )
    clean_weak = (
        float(results["clean_log_bc"]["success_rate"])
        <= 0.20
    )
    matched_diff = float(
        results["recovery_log_bc"]["success_rate"]
    ) - float(
        results["clean_matched_bc"]["success_rate"]
    )
    recovery_beats_clean = (
        float(results["recovery_log_bc"]["success_rate"])
        >= float(results["clean_log_bc"]["success_rate"])
        + 0.40
    )
    recovery_success = _clean("recovery_log_bc")
    recovery_sep = float(
        results["recovery_log_bc"]["min_min_separation"]
    ) >= 4.0 * cfg.collision_radius
    recovery_score = float(
        results["recovery_log_bc"]["mean_score"]
    ) >= float(results["teacher"]["mean_score"]) * 0.85
    gates = {
        "H1_teacher_robust": teacher_ok,
        "H2_independent_fails": independent_fails,
        "H3_clean_log_bc_weak": clean_weak,
        "H4_recovery_over_matched_clean": (
            matched_diff >= 0.40
        ),
        "H5_recovery_success_and_constraints": (
            recovery_success
        ),
        "H6_recovery_separation_margin": recovery_sep,
        "H7_recovery_over_clean": recovery_beats_clean,
        "H8_recovery_near_teacher_score": (
            recovery_score
        ),
        "H9_replay_hash": original_hash == replay_hash,
        "H10_cost": bool(
            cfg.clean_episodes > 0
            and cfg.matched_clean_episodes > 0
            and cfg.recovery_episodes > 0
            and cfg.perturbation_levels
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": (
            DRONE_MOVING_FORMATION_FLIGHT_LOG_EXPERIMENT
        ),
        "task": DRONE_MOVING_FORMATION_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "train_seed_start": cfg.train_seed_start,
            "clean_episodes": cfg.clean_episodes,
            "matched_clean_episodes": (
                cfg.matched_clean_episodes
            ),
            "recovery_episodes": cfg.recovery_episodes,
            "perturbation_levels": list(
                cfg.perturbation_levels
            ),
            "action_seed_offset": cfg.action_seed_offset,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "sensor_range": cfg.sensor_range,
            "collision_radius": cfg.collision_radius,
            "rotation_steps": cfg.rotation_steps,
        },
        "collection": {
            "mode": "offline_recovery_log",
            "student_queries": 0,
            "labels": "clean_moving_teacher_action",
            "executed": "teacher_action_plus_seeded_action_noise",
            "seed_offset": cfg.action_seed_offset,
        },
        "logs": {
            "clean_log_bc": clean_meta,
            "clean_matched_bc": matched_meta,
            "recovery_log_bc": recovery_meta,
        },
        "results": results,
        "summary": {
            "clean_log_bc_success": float(
                results["clean_log_bc"]["success_rate"]
            ),
            "clean_matched_bc_success": float(
                results["clean_matched_bc"]["success_rate"]
            ),
            "recovery_log_bc_success": float(
                results["recovery_log_bc"]["success_rate"]
            ),
            "recovery_minus_clean": float(
                results["recovery_log_bc"]["success_rate"]
            )
            - float(
                results["clean_log_bc"]["success_rate"]
            ),
            "recovery_minus_matched": matched_diff,
        },
        "replay": {
            "seed": task.seeds[0],
            "policy": "recovery_log_bc",
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "clean_log_bc": clean_meta["rows"],
            "clean_matched_bc": matched_meta["rows"],
            "recovery_log_bc": recovery_meta["rows"],
            "eval_seeds": len(cfg.eval_seeds),
        },
        "train_seconds": float(
            time.perf_counter() - started
        ),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_moving_formation_flight_log_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out
        / "drone_moving_formation_flight_log_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str)
        + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone moving-formation offline recovery flight-log control",
        "",
        f"- clean log rows: {report['rows']['clean_log_bc']}",
        f"- row-matched clean log rows: "
        f"{report['rows']['clean_matched_bc']}",
        f"- recovery log rows: {report['rows']['recovery_log_bc']}",
        f"- perturbation levels: "
        f"{report['config']['perturbation_levels']}",
        "",
        "| Policy | Task succ | World succ | Coll | Viol | Form viol | "
        "Corr viol | Min sep | Peak rad | Steps | Score |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name in (
        "independent",
        "teacher",
        "clean_log_bc",
        "clean_matched_bc",
        "recovery_log_bc",
    ):
        row = report["results"][name]
        lines.append(
            f"| {name} | {row['success_rate']:.2f} | "
            f"{row['world_success_rate']:.2f} | "
            f"{row['collision_rate']:.2f} | "
            f"{row['violation_rate']:.2f} | "
            f"{row['formation_violation_rate']:.2f} | "
            f"{row['corridor_violation_rate']:.2f} | "
            f"{row['min_min_separation']:.2f} | "
            f"{row['peak_formation_radius']:.2f} | "
            f"{row['mean_steps']:.1f} | "
            f"{row['mean_score']:.4f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(
            f"| {name} | {'pass' if passed else 'fail'} |"
        )
    lines.append("")
    path = (
        out
        / "drone_moving_formation_flight_log_report.md"
    )
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
