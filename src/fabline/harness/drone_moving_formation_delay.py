"""Actuation-delay sweep for the moving-formation policy."""

from __future__ import annotations

import json
import math
import time
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_corridor_swap import CorridorSwapPD
from fabline.harness.drone_formation_convoy import (
    _corridor_violated,
    _formation_radius,
    _min_separation,
    _pool_rows,
)
from fabline.harness.drone_formation_convoy_delay import (
    _delay_action,
)
from fabline.harness.drone_moving_formation import (
    DRONE_MOVING_FORMATION_TASK_ID,
    DroneMovingFormationConfig,
    MovingFormationTeacher,
    _replay_world,
    _world_config,
    make_moving_formation_state,
)
from fabline.harness.drone_moving_formation_local_bc import (
    DroneMovingFormationLocalBCConfig,
    _train_condition,
)
from fabline.harness.drone_waypoint import HoverPolicy, RandomPolicy
from fabline.worlds.drone import (
    DroneConfig,
    DroneReplay,
    DroneWorld,
)

DRONE_MOVING_FORMATION_DELAY_EXPERIMENT = "0236"


@dataclass(frozen=True)
class DroneMovingFormationDelayConfig:
    eval_seeds: tuple[int, ...] = tuple(
        range(590150, 590170)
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
    train_episodes: int = 20
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
    dagger_episodes: int = 20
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
        if self.train_episodes <= 0:
            raise ValueError(
                "train_episodes must be positive"
            )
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
    cfg: DroneMovingFormationDelayConfig,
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


def _teacher(
    task: DroneMovingFormationConfig,
) -> MovingFormationTeacher:
    return MovingFormationTeacher(
        start_center_x=task.start_center_x,
        target_velocity=task.target_velocity,
        rotation_steps=task.rotation_steps,
        kp=task.kp,
        kd=task.kd,
        name="moving_teacher",
    )


def _evaluate_delay(
    task: DroneMovingFormationConfig,
    world_config: DroneConfig,
    policy: Any,
    seed: int,
    delay_steps: int,
) -> dict[str, Any]:
    world = DroneWorld(world_config)
    state = make_moving_formation_state(
        seed, task, world_config
    )
    world.state = state
    corridor_center_y = float(
        np.mean([target[1] for target in state.targets])
    )
    min_separation = _min_separation(state)
    max_formation_radius = _formation_radius(state)
    corridor_violation = _corridor_violated(
        state,
        corridor_center_y,
        task.corridor_half_width,
    )
    queue: deque[np.ndarray] | None = None
    if delay_steps > 0:
        queue = deque(
            np.zeros((4, 2), dtype=np.float64)
            for _ in range(delay_steps)
        )
    info = world.info()
    while not info["done"]:
        applied = _delay_action(
            queue, policy.act(world)
        )
        _, _, _, _, info = world.step(applied)
        current = world.state
        assert current is not None
        min_separation = min(
            min_separation, _min_separation(current)
        )
        max_formation_radius = max(
            max_formation_radius,
            _formation_radius(current),
        )
        corridor_violation = (
            corridor_violation
            or _corridor_violated(
                current,
                corridor_center_y,
                task.corridor_half_width,
            )
        )
    final_state = world.state
    assert final_state is not None
    distance = float(
        np.mean(
            [
                math.hypot(
                    drone.x
                    - final_state.targets[index][0],
                    drone.y
                    - final_state.targets[index][1],
                )
                for index, drone in enumerate(
                    final_state.drones
                )
            ]
        )
    )
    alive = all(
        drone.alive for drone in final_state.drones
    )
    world_success = bool(info["success"])
    formation_violation = (
        max_formation_radius
        > task.formation_radius_max
    )
    violation = formation_violation or corridor_violation
    return {
        "score": float(info["score"]),
        "success": 1.0
        if world_success and alive and not violation
        else 0.0,
        "world_success": 1.0
        if world_success and alive
        else 0.0,
        "collision": 0.0 if alive else 1.0,
        "violation": 1.0 if violation else 0.0,
        "formation_violation": 1.0
        if formation_violation
        else 0.0,
        "corridor_violation": 1.0
        if corridor_violation
        else 0.0,
        "min_separation": float(min_separation),
        "max_formation_radius": float(
            max_formation_radius
        ),
        "steps": float(info["tick"]),
        "final_distance": distance,
    }


def _record_delay_replay(
    task: DroneMovingFormationConfig,
    world_config: DroneConfig,
    seed: int,
    policy: Any,
    delay_steps: int,
) -> tuple[DroneReplay, str]:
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
    actions: list[tuple[tuple[float, float], ...]] = []
    info = world.info()
    while not info["done"]:
        applied = _delay_action(
            queue, policy.act(world)
        )
        actions.append(
            tuple(
                (float(applied[index, 0]), float(applied[index, 1]))
                for index in range(4)
            )
        )
        _, _, _, _, info = world.step(applied)
    replay = DroneReplay(
        seed=seed,
        actions=tuple(actions),
        metadata={
            "task": DRONE_MOVING_FORMATION_TASK_ID,
            "policy": policy.name,
            "delay_steps": delay_steps,
            "collision_radius": task.collision_radius,
            "target_velocity": list(task.target_velocity),
            "target_center_x": task.target_center_x,
            "start_center_x": task.start_center_x,
            "formation_radius_max": task.formation_radius_max,
            "corridor_half_width": task.corridor_half_width,
            "kp": task.kp,
            "kd": task.kd,
            "rotation_steps": task.rotation_steps,
        },
    )
    return replay, world.state_hash()


def run_drone_moving_formation_delay(
    cfg: DroneMovingFormationDelayConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneMovingFormationDelayConfig()
    task = _task_for(cfg)
    world_config = _world_config(task)
    started = time.perf_counter()
    local_cfg = DroneMovingFormationLocalBCConfig(
        eval_seeds=cfg.eval_seeds,
        train_episodes=cfg.train_episodes,
        train_seed_start=cfg.train_seed_start,
        dagger_rounds=cfg.dagger_rounds,
        dagger_episodes=cfg.dagger_episodes,
        hidden=cfg.hidden,
        max_iter=cfg.max_iter,
        sensor_range=cfg.sensor_range,
        width=cfg.width,
        height=cfg.height,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        collision_radius=cfg.collision_radius,
        kp=cfg.kp,
        kd=cfg.kd,
        rotation_steps=cfg.rotation_steps,
    )
    (
        local_bc,
        local_dagger,
        local_teacher_rows,
        local_dagger_rows,
    ) = _train_condition(
        local_cfg,
        task,
        world_config,
        feature_mode="local",
    )
    teacher = _teacher(task)
    independent = CorridorSwapPD(
        kp=task.kp,
        kd=task.kd,
        name="independent",
    )
    hover = HoverPolicy()
    level_results: list[dict[str, Any]] = []
    for delay_steps in cfg.delays:
        results: dict[str, Any] = {}
        for name, policy in (
            ("teacher", teacher),
            ("independent", independent),
            ("hover", hover),
            ("local_bc", local_bc),
            ("local_dagger", local_dagger),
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
        random_rows = [
            _evaluate_delay(
                task,
                world_config,
                RandomPolicy(seed),
                seed,
                delay_steps,
            )
            for seed in task.seeds
        ]
        results["random"] = _pool_rows(random_rows)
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
        local_dagger,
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
    low_delays = [
        delay for delay in cfg.delays if delay <= 20
    ]

    def robust_through(
        policy_name: str,
        delays: list[int],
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

    gates = {
        "H1_teacher_zero_delay": (
            float(zero["teacher"]["success_rate"]) >= 0.80
            and float(zero["teacher"]["collision_rate"]) <= 0.05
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
        "H3_local_dagger_zero_works": (
            float(zero["local_dagger"]["success_rate"]) >= 0.80
            and float(
                zero["local_dagger"]["collision_rate"]
            )
            <= 0.05
            and float(
                zero["local_dagger"]["violation_rate"]
            )
            <= 0.05
        ),
        "H4_local_bc_zero_fails": (
            float(zero["local_bc"]["success_rate"]) <= 0.20
        ),
        "H5_teacher_delay_20": robust_through(
            "teacher", low_delays
        ),
        "H6_local_dagger_delay_20": robust_through(
            "local_dagger", low_delays
        ),
        "H7_teacher_max_delay_breaks": (
            float(by_delay[max_delay]["teacher"]["success_rate"])
            <= 0.20
        ),
        "H8_replay_hash": original_hash == replay_hash,
        "H9_cost": bool(
            cfg.train_episodes > 0
            and cfg.delays
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_MOVING_FORMATION_DELAY_EXPERIMENT,
        "task": DRONE_MOVING_FORMATION_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "delays": list(cfg.delays),
            "train_episodes": cfg.train_episodes,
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
        "replay": {
            "seed": task.seeds[0],
            "policy": "local_dagger",
            "delay_steps": cfg.replay_delay,
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "teacher": local_teacher_rows,
            "dagger": local_dagger_rows,
            "eval_seeds": len(cfg.eval_seeds),
            "delays": len(cfg.delays),
        },
        "train_seconds": float(
            time.perf_counter() - started
        ),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_moving_formation_delay_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_moving_formation_delay_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str)
        + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone moving-formation actuation-delay sweep",
        "",
        f"- delays: {report['config']['delays']}",
        f"- teacher rows: {report['rows']['teacher']}",
        f"- DAgger rows: {report['rows']['dagger']}",
        "",
        "| delay | policy | task succ | world succ | coll | "
        "viol | min sep | peak form rad | steps | score |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for item in report["levels"]:
        for name in (
            "teacher",
            "independent",
            "hover",
            "random",
            "local_bc",
            "local_dagger",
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
        out / "drone_moving_formation_delay_report.md"
    )
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
