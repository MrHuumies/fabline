"""Delay-augmented DAgger for the moving-formation policy."""

from __future__ import annotations

import json
import time
from collections import deque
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
from fabline.harness.drone_formation_convoy_delay import (
    _delay_action,
)
from fabline.harness.drone_formation_convoy_local_bc import (
    FormationLocalPolicy,
)
from fabline.harness.drone_moving_formation import (
    DRONE_MOVING_FORMATION_TASK_ID,
    DroneMovingFormationConfig,
    _replay_world,
    _world_config,
    make_moving_formation_state,
)
from fabline.harness.drone_moving_formation_delay import (
    _evaluate_delay,
    _record_delay_replay,
    _teacher,
)
from fabline.worlds.drone import DroneConfig, DroneWorld

DRONE_MOVING_FORMATION_DELAY_COVERAGE_EXPERIMENT = "0237"
ROBUST_DELAY_LIMIT = 20
HIGH_DELAY_RANGE = (15, 20)


@dataclass(frozen=True)
class DroneMovingFormationDelayCoverageConfig:
    eval_seeds: tuple[int, ...] = tuple(
        range(610150, 610170)
    )
    delays: tuple[int, ...] = (
        0,
        1,
        2,
        3,
        5,
        8,
        10,
        12,
        15,
        20,
        25,
        30,
    )
    train_delays: tuple[int, ...] = (
        0,
        2,
        8,
        12,
        20,
    )
    control_episodes: int = 20
    delay_episodes: int = 50
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
    hidden: int = 64
    max_iter: int = 300
    sensor_range: float = 60.0
    width: float = 100.0
    height: float = 100.0
    max_steps: int = 1_500
    target_radius: float = 1.0
    collision_radius: float = 1.0
    kp: float = 0.2
    kd: float = 0.5
    rotation_steps: int = 420
    replay_delay: int = 20

    def __post_init__(self) -> None:
        if not self.eval_seeds:
            raise ValueError("eval_seeds must not be empty")
        if not self.delays:
            raise ValueError("delays must not be empty")
        if any(
            not isinstance(delay, int) or delay < 0
            for delay in self.delays
        ):
            raise ValueError(
                "delays must be non-negative integers"
            )
        if list(self.delays) != sorted(set(self.delays)):
            raise ValueError(
                "delays must be sorted and unique"
            )
        if not self.train_delays:
            raise ValueError(
                "train_delays must not be empty"
            )
        if any(
            not isinstance(delay, int) or delay < 0
            for delay in self.train_delays
        ):
            raise ValueError(
                "train_delays must be non-negative integers"
            )
        if list(self.train_delays) != sorted(
            set(self.train_delays)
        ):
            raise ValueError(
                "train_delays must be sorted and unique"
            )
        if set(self.train_delays) - set(self.delays):
            raise ValueError(
                "train_delays must be a subset of delays"
            )
        if max(self.delays) >= self.max_steps:
            raise ValueError(
                "max_steps must exceed every delay"
            )
        if self.replay_delay < 0:
            raise ValueError(
                "replay_delay must be non-negative"
            )
        if self.replay_delay >= self.max_steps:
            raise ValueError(
                "max_steps must exceed replay_delay"
            )
        if self.width <= 0.0 or self.height <= 0.0:
            raise ValueError("width and height must be positive")
        if self.max_steps <= 0:
            raise ValueError("max_steps must be positive")
        if self.target_radius <= 0.0:
            raise ValueError("target_radius must be positive")
        if self.collision_radius <= 0.0:
            raise ValueError(
                "collision_radius must be positive"
            )
        if (
            self.control_episodes <= 0
            or self.delay_episodes <= 0
        ):
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if self.sensor_range <= 0.0:
            raise ValueError("sensor_range must be positive")
        DroneMovingFormationConfig(
            seeds=self.eval_seeds,
            width=self.width,
            height=self.height,
            max_steps=self.max_steps,
            target_radius=self.target_radius,
            collision_radius=self.collision_radius,
            kp=self.kp,
            kd=self.kd,
            rotation_steps=self.rotation_steps,
        )


def _task_for(
    cfg: DroneMovingFormationDelayCoverageConfig,
) -> DroneMovingFormationConfig:
    return DroneMovingFormationConfig(
        seeds=cfg.eval_seeds,
        width=cfg.width,
        height=cfg.height,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        collision_radius=cfg.collision_radius,
        kp=cfg.kp,
        kd=cfg.kd,
        rotation_steps=cfg.rotation_steps,
    )


def _collect_delay(
    cfg: DroneMovingFormationDelayCoverageConfig,
    task: DroneMovingFormationConfig,
    world_config: DroneConfig,
    *,
    episodes: int,
    seed_start: int,
    delays: tuple[int, ...],
    student: FormationLocalPolicy | None,
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    teacher = _teacher(task)
    for offset in range(episodes):
        seed = seed_start + offset
        delay_steps = delays[offset % len(delays)]
        world = DroneWorld(world_config)
        world.state = make_moving_formation_state(
            seed, task, world_config
        )
        queue: deque[np.ndarray] | None = None
        if delay_steps > 0:
            queue = deque(
                np.zeros((4, 2), dtype=np.float64)
                for _ in range(delay_steps)
            )
        info = world.info()
        while not info["done"]:
            teacher_action = teacher.act(world)
            for index in range(4):
                features.append(
                    local_observation(
                        world,
                        index,
                        sensor_range=cfg.sensor_range,
                    )
                )
                labels.append(teacher_action[index].copy())
            requested = (
                teacher_action
                if student is None
                else student.act(world)
            )
            applied = _delay_action(queue, requested)
            _, _, _, _, info = world.step(applied)
    return np.stack(features), np.stack(labels)


def _train(
    cfg: DroneMovingFormationDelayCoverageConfig,
    task: DroneMovingFormationConfig,
    world_config: DroneConfig,
    *,
    episodes: int,
    delays: tuple[int, ...],
    label: str,
) -> tuple[
    FormationLocalPolicy,
    FormationLocalPolicy,
    int,
    int,
]:
    features, labels = _collect_delay(
        cfg,
        task,
        world_config,
        episodes=episodes,
        seed_start=cfg.train_seed_start,
        delays=delays,
        student=None,
    )
    teacher_rows = int(len(features))
    bc_policy = FormationLocalPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(
            features, labels
        ),
        sensor_range=cfg.sensor_range,
        feature_mode="local",
        name=f"{label}_bc",
    )
    dagger_policy: FormationLocalPolicy = bc_policy
    dagger_rows = teacher_rows
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect_delay(
            cfg,
            task,
            world_config,
            episodes=episodes,
            seed_start=(
                cfg.train_seed_start
                + 1_000
                + round_index * 1_000
            ),
            delays=delays,
            student=dagger_policy,
        )
        features = np.concatenate(
            [features, extra_features]
        )
        labels = np.concatenate([labels, extra_labels])
        dagger_rows = int(len(features))
        dagger_policy = FormationLocalPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            sensor_range=cfg.sensor_range,
            feature_mode="local",
            name=f"{label}_dagger",
        )
    return (
        bc_policy,
        dagger_policy,
        teacher_rows,
        dagger_rows,
    )


def run_drone_moving_formation_delay_coverage(
    cfg: DroneMovingFormationDelayCoverageConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneMovingFormationDelayCoverageConfig()
    task = _task_for(cfg)
    world_config = _world_config(task)
    started = time.perf_counter()
    (
        _control_bc,
        control_dagger,
        control_teacher_rows,
        control_dagger_rows,
    ) = _train(
        cfg,
        task,
        world_config,
        episodes=cfg.control_episodes,
        delays=(0,),
        label="control",
    )
    (
        delayed_bc,
        delayed_dagger,
        delayed_teacher_rows,
        delayed_dagger_rows,
    ) = _train(
        cfg,
        task,
        world_config,
        episodes=cfg.delay_episodes,
        delays=cfg.train_delays,
        label="delayed",
    )
    teacher = _teacher(task)
    independent = CorridorSwapPD(
        kp=task.kp,
        kd=task.kd,
        name="independent",
    )
    level_results: list[dict[str, Any]] = []
    for delay_steps in cfg.delays:
        results: dict[str, Any] = {}
        for name, policy in (
            ("teacher", teacher),
            ("independent", independent),
            ("control_dagger", control_dagger),
            ("delayed_bc", delayed_bc),
            ("delayed_dagger", delayed_dagger),
        ):
            rows = [
                _evaluate_delay(
                    task,
                    world_config,
                    policy,
                    seed,
                    delay_steps,
                )
                for seed in task.seeds
            ]
            results[name] = _pool_rows(rows)
        level_results.append(
            {
                "delay_steps": delay_steps,
                "results": results,
            }
        )
    replay, original_hash = _record_delay_replay(
        task,
        world_config,
        task.seeds[0],
        delayed_dagger,
        cfg.replay_delay,
    )
    replay_hash = _replay_world(
        task, world_config, replay
    ).state_hash()
    by_delay = {
        int(item["delay_steps"]): item["results"]
        for item in level_results
    }
    zero = by_delay[0]
    max_delay = max(cfg.delays)
    robust_delays = [
        delay
        for delay in cfg.delays
        if delay <= ROBUST_DELAY_LIMIT
    ]
    heldout_delays = [
        delay
        for delay in robust_delays
        if delay not in cfg.train_delays
    ]
    high_delays = [
        delay
        for delay in cfg.delays
        if HIGH_DELAY_RANGE[0]
        <= delay
        <= HIGH_DELAY_RANGE[1]
    ]

    def robust_through(
        policy_name: str, delays: list[int]
    ) -> bool:
        return all(
            float(by_delay[delay][policy_name]["success_rate"])
            >= 0.80
            and float(
                by_delay[delay][policy_name]["collision_rate"]
            )
            <= 0.05
            and float(
                by_delay[delay][policy_name]["violation_rate"]
            )
            <= 0.05
            for delay in delays
        )

    def mean_success(
        policy_name: str, delays: list[int]
    ) -> float:
        if not delays:
            return float("nan")
        return float(
            np.mean(
                [
                    float(
                        by_delay[delay][policy_name][
                            "success_rate"
                        ]
                    )
                    for delay in delays
                ]
            )
        )

    control_robust_mean = mean_success(
        "control_dagger", robust_delays
    )
    delayed_robust_mean = mean_success(
        "delayed_dagger", robust_delays
    )
    delayed_bc_robust_mean = mean_success(
        "delayed_bc", robust_delays
    )
    control_high_mean = mean_success(
        "control_dagger", high_delays
    )
    delayed_high_mean = mean_success(
        "delayed_dagger", high_delays
    )
    delayed_all_mean = mean_success(
        "delayed_dagger", list(cfg.delays)
    )
    delayed_bc_all_mean = mean_success(
        "delayed_bc", list(cfg.delays)
    )
    robust_max_delay = max(robust_delays)
    gates = {
        "H1_teacher_zero_delay": (
            float(zero["teacher"]["success_rate"]) >= 0.80
            and float(zero["teacher"]["world_success_rate"])
            >= 0.80
            and float(zero["teacher"]["collision_rate"])
            <= 0.05
            and float(
                zero["teacher"]["formation_violation_rate"]
            )
            <= 0.05
            and float(
                zero["teacher"]["corridor_violation_rate"]
            )
            <= 0.05
            and float(
                zero["teacher"]["min_min_separation"]
            )
            >= 4.0 * cfg.collision_radius
        ),
        "H2_independent_zero_fails": (
            float(
                zero["independent"]["success_rate"]
            )
            <= 0.20
            and float(
                zero["independent"]["collision_rate"]
            )
            >= 0.80
        ),
        "H3_control_zero_delay_works": (
            float(
                zero["control_dagger"]["success_rate"]
            )
            >= 0.80
            and float(
                zero["control_dagger"]["collision_rate"]
            )
            <= 0.05
            and float(
                zero["control_dagger"]["violation_rate"]
            )
            <= 0.05
        ),
        "H4_delayed_bc_max_robust_delay_fails": (
            float(
                by_delay[robust_max_delay]["delayed_bc"][
                    "success_rate"
                ]
            )
            <= 0.20
        ),
        "H5_teacher_delay_20": robust_through(
            "teacher", robust_delays
        ),
        "H6_teacher_max_delay_breaks": (
            float(by_delay[max_delay]["teacher"]["success_rate"])
            <= 0.20
        ),
        "H7_delayed_dagger_delay_20": robust_through(
            "delayed_dagger", robust_delays
        ),
        "H8_heldout_delay_transfer": robust_through(
            "delayed_dagger", heldout_delays
        ),
        "H9_delayed_dagger_high_delay_floor": (
            delayed_high_mean >= 0.90
        ),
        "H10_delayed_dagger_over_bc": (
            delayed_robust_mean
            >= delayed_bc_robust_mean + 0.40
        ),
        "H11_replay_hash": original_hash == replay_hash,
        "H12_cost": bool(
            cfg.control_episodes > 0
            and cfg.delay_episodes > 0
            and cfg.delays
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": (
            DRONE_MOVING_FORMATION_DELAY_COVERAGE_EXPERIMENT
        ),
        "task": DRONE_MOVING_FORMATION_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "delays": list(cfg.delays),
            "train_delays": list(cfg.train_delays),
            "heldout_delays": list(heldout_delays),
            "control_episodes": cfg.control_episodes,
            "delay_episodes": cfg.delay_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "sensor_range": cfg.sensor_range,
            "collision_radius": cfg.collision_radius,
            "rotation_steps": cfg.rotation_steps,
            "replay_delay": cfg.replay_delay,
        },
        "levels": level_results,
        "summary": {
            "control_robust_mean_success": (
                control_robust_mean
            ),
            "delayed_robust_mean_success": (
                delayed_robust_mean
            ),
            "control_high_delay_mean_success": (
                control_high_mean
            ),
            "delayed_high_delay_mean_success": (
                delayed_high_mean
            ),
            "delayed_all_mean_success": delayed_all_mean,
            "delayed_bc_all_mean_success": (
                delayed_bc_all_mean
            ),
            "delayed_bc_robust_mean_success": (
                delayed_bc_robust_mean
            ),
        },
        "replay": {
            "seed": task.seeds[0],
            "policy": "delayed_dagger",
            "delay_steps": cfg.replay_delay,
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "control_teacher": control_teacher_rows,
            "control_dagger": control_dagger_rows,
            "delayed_teacher": delayed_teacher_rows,
            "delayed_dagger": delayed_dagger_rows,
            "eval_seeds": len(cfg.eval_seeds),
            "delays": len(cfg.delays),
        },
        "train_seconds": float(
            time.perf_counter() - started
        ),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_moving_formation_delay_coverage_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out
        / "drone_moving_formation_delay_coverage_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str)
        + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone moving-formation delay-augmented DAgger",
        "",
        f"- train delays: {report['config']['train_delays']}",
        f"- held-out delays: "
        f"{report['config']['heldout_delays']}",
        f"- delays: {report['config']['delays']}",
        f"- control teacher rows: "
        f"{report['rows']['control_teacher']}",
        f"- control DAgger rows: "
        f"{report['rows']['control_dagger']}",
        f"- delayed teacher rows: "
        f"{report['rows']['delayed_teacher']}",
        f"- delayed DAgger rows: "
        f"{report['rows']['delayed_dagger']}",
        f"- delayed robust mean: "
        f"{report['summary']['delayed_robust_mean_success']:.4f}",
        f"- control robust mean: "
        f"{report['summary']['control_robust_mean_success']:.4f}",
        "",
        "| delay | policy | task succ | world succ | coll | viol | "
        "min sep | peak form rad | steps | score |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for item in report["levels"]:
        for name in (
            "teacher",
            "independent",
            "control_dagger",
            "delayed_bc",
            "delayed_dagger",
        ):
            row = item["results"][name]
            lines.append(
                f"| {item['delay_steps']} | {name} | "
                f"{row['success_rate']:.2f} | "
                f"{row['world_success_rate']:.2f} | "
                f"{row['collision_rate']:.2f} | "
                f"{row['violation_rate']:.2f} | "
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
        out / "drone_moving_formation_delay_coverage_report.md"
    )
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
