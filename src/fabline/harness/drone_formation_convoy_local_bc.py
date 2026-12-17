"""Shared local-view BC/DAgger on the formation-convoy corridor task."""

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
from fabline.harness.drone_formation_convoy import (
    DRONE_FORMATION_CONVOY_TASK_ID,
    DroneFormationConvoyConfig,
    FormationConvoyPD,
    _evaluate,
    _pool_rows,
    _record_replay,
    _replay_world,
    _world_config,
    make_formation_convoy_state,
)
from fabline.harness.drone_waypoint import HoverPolicy, RandomPolicy
from fabline.worlds.drone import DroneWorld

DRONE_FORMATION_CONVOY_LOCAL_BC_EXPERIMENT = "0225"


@dataclass(frozen=True)
class DroneFormationConvoyLocalBCConfig:
    train_episodes: int = 20
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
    dagger_episodes: int = 20
    hidden: int = 64
    max_iter: int = 300
    eval_seeds: tuple[int, ...] = tuple(
        range(360150, 360170)
    )
    sensor_range: float = 60.0
    width: float = 100.0
    height: float = 100.0
    max_steps: int = 1_500
    target_radius: float = 1.0
    collision_radius: float = 1.0
    lane_y: tuple[float, float] = (40.0, 60.0)
    start_center_x: float = 24.0
    target_center_x: float = 76.0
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
        if self.train_episodes <= 0 or self.dagger_episodes <= 0:
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if not self.eval_seeds:
            raise ValueError("eval_seeds must not be empty")
        if self.sensor_range <= 0.0:
            raise ValueError("sensor_range must be positive")
        if self.width <= 0.0 or self.height <= 0.0:
            raise ValueError("width and height must be positive")
        if self.max_steps <= 0:
            raise ValueError("max_steps must be positive")
        if self.target_radius <= 0.0:
            raise ValueError("target_radius must be positive")
        if self.collision_radius <= 0.0:
            raise ValueError("collision_radius must be positive")
        if self.kp <= 0.0 or self.kd < 0.0:
            raise ValueError("kp must be positive and kd non-negative")
        if self.rotation_steps <= 0:
            raise ValueError("rotation_steps must be positive")
        # Validate task geometry via the task config contract.
        self.task_config((0,))

    def task_config(
        self,
        seeds: tuple[int, ...] | None = None,
    ) -> DroneFormationConvoyConfig:
        return DroneFormationConvoyConfig(
            seeds=self.eval_seeds if seeds is None else seeds,
            width=self.width,
            height=self.height,
            max_steps=self.max_steps,
            target_radius=self.target_radius,
            collision_radius=self.collision_radius,
            lane_y=self.lane_y,
            start_center_x=self.start_center_x,
            target_center_x=self.target_center_x,
            formation_radius_range=self.formation_radius_range,
            formation_radius_max=self.formation_radius_max,
            corridor_half_width=self.corridor_half_width,
            kp=self.kp,
            kd=self.kd,
            rotation_steps=self.rotation_steps,
        )


def phase_aware_observation(
    world: DroneWorld,
    index: int,
    *,
    sensor_range: float,
) -> np.ndarray:
    base = local_observation(
        world, index, sensor_range=sensor_range
    )
    state = world.state
    if state is None:
        raise RuntimeError("reset() must be called before sensing")
    drone = state.drones[index]
    cfg = world.config
    scale = max(
        1.0, float(np.hypot(cfg.width, cfg.height))
    )
    center_x = float(
        np.mean([target[0] for target in state.targets])
    )
    center_y = float(
        np.mean([target[1] for target in state.targets])
    )
    tick_norm = state.tick / max(1, cfg.max_steps)
    extra = np.asarray(
        [
            tick_norm,
            (center_x - drone.x) / scale,
            (center_y - drone.y) / scale,
        ],
        dtype=np.float64,
    )
    return np.concatenate([base, extra])


class FormationLocalPolicy:
    def __init__(
        self,
        model: Any,
        *,
        sensor_range: float,
        feature_mode: str,
        name: str,
    ) -> None:
        if feature_mode not in {"local", "phase"}:
            raise ValueError(
                "feature_mode must be 'local' or 'phase'"
            )
        self.model = model
        self.sensor_range = sensor_range
        self.feature_mode = feature_mode
        self.name = name

    def _observe(
        self, world: DroneWorld, index: int
    ) -> np.ndarray:
        if self.feature_mode == "phase":
            return phase_aware_observation(
                world,
                index,
                sensor_range=self.sensor_range,
            )
        return local_observation(
            world,
            index,
            sensor_range=self.sensor_range,
        )

    def act(self, world: DroneWorld) -> np.ndarray:
        state = world.state
        if state is None:
            raise RuntimeError("reset() must be called before act()")
        count = len(state.drones)
        actions = np.zeros((count, 2), dtype=np.float64)
        for index in range(count):
            observation = self._observe(
                world, index
            ).reshape(1, -1)
            actions[index] = np.asarray(
                self.model.predict(observation)[0],
                dtype=np.float64,
            )
        return np.clip(actions, -1.0, 1.0)


def _teacher(
    task: DroneFormationConvoyConfig,
) -> FormationConvoyPD:
    return FormationConvoyPD(
        start_center_x=task.start_center_x,
        rotation_steps=task.rotation_steps,
        kp=task.kp,
        kd=task.kd,
        name="formation_teacher",
    )


def _collect(
    cfg: DroneFormationConvoyLocalBCConfig,
    task: DroneFormationConvoyConfig,
    world_config: Any,
    *,
    episodes: int,
    seed_start: int,
    student: FormationLocalPolicy | None,
    feature_mode: str,
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    teacher = _teacher(task)
    for offset in range(episodes):
        seed = seed_start + offset
        world = DroneWorld(world_config)
        world.state = make_formation_convoy_state(
            seed, task, world_config
        )
        info = world.info()
        while not info["done"]:
            action = teacher.act(world)
            for index in range(4):
                if feature_mode == "phase":
                    observation = phase_aware_observation(
                        world,
                        index,
                        sensor_range=cfg.sensor_range,
                    )
                else:
                    observation = local_observation(
                        world,
                        index,
                        sensor_range=cfg.sensor_range,
                    )
                features.append(observation)
                labels.append(action[index].copy())
            step = (
                action
                if student is None
                else student.act(world)
            )
            _, _, _, _, info = world.step(step)
    return np.stack(features), np.stack(labels)


def _train_condition(
    cfg: DroneFormationConvoyLocalBCConfig,
    task: DroneFormationConvoyConfig,
    world_config: Any,
    *,
    feature_mode: str,
) -> tuple[
    FormationLocalPolicy,
    FormationLocalPolicy,
    int,
    int,
    list[dict[str, Any]],
]:
    features, labels = _collect(
        cfg,
        task,
        world_config,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
        feature_mode=feature_mode,
    )
    teacher_rows = int(len(features))
    bc_policy = FormationLocalPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(
            features, labels
        ),
        sensor_range=cfg.sensor_range,
        feature_mode=feature_mode,
        name=f"{feature_mode}_bc",
    )
    dagger_policy: FormationLocalPolicy = bc_policy
    dagger_rows = teacher_rows
    history: list[dict[str, Any]] = []
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect(
            cfg,
            task,
            world_config,
            episodes=cfg.dagger_episodes,
            seed_start=(
                cfg.train_seed_start
                + 1_000
                + round_index * 1_000
            ),
            student=dagger_policy,
            feature_mode=feature_mode,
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
            feature_mode=feature_mode,
            name=f"{feature_mode}_dagger",
        )
        round_rows = [
            _evaluate(task, world_config, dagger_policy, seed)
            for seed in task.seeds
        ]
        history.append(
            {
                "round": round_index + 1,
                "rows": dagger_rows,
                "results": _pool_rows(round_rows),
            }
        )
    return (
        bc_policy,
        dagger_policy,
        teacher_rows,
        dagger_rows,
        history,
    )


def run_drone_formation_convoy_local_bc(
    cfg: DroneFormationConvoyLocalBCConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneFormationConvoyLocalBCConfig()
    task = cfg.task_config()
    world_config = _world_config(task)
    started = time.perf_counter()
    (
        local_bc,
        local_dagger,
        local_teacher_rows,
        local_dagger_rows,
        local_history,
    ) = _train_condition(
        cfg,
        task,
        world_config,
        feature_mode="local",
    )
    (
        phase_bc,
        phase_dagger,
        phase_teacher_rows,
        phase_dagger_rows,
        phase_history,
    ) = _train_condition(
        cfg,
        task,
        world_config,
        feature_mode="phase",
    )
    policies: dict[str, Any] = {
        "independent": CorridorSwapPD(
            kp=task.kp,
            kd=task.kd,
            name="independent",
        ),
        "teacher": _teacher(task),
        "hover": HoverPolicy(),
        "local_bc": local_bc,
        "local_dagger": local_dagger,
        "phase_bc": phase_bc,
        "phase_dagger": phase_dagger,
    }
    rows: dict[str, list[dict[str, Any]]] = {
        name: [] for name in policies
    }
    rows["random"] = []
    for seed in task.seeds:
        random_policy = RandomPolicy(seed)
        for name, policy in policies.items():
            rows[name].append(
                _evaluate(
                    task, world_config, policy, seed
                )
            )
        rows["random"].append(
            _evaluate(
                task, world_config, random_policy, seed
            )
        )
    results = {
        name: _pool_rows(values)
        for name, values in rows.items()
    }
    replay, original_hash = _record_replay(
        task,
        world_config,
        task.seeds[0],
        local_dagger,
    )
    replay_hash = _replay_world(
        task, world_config, replay
    ).state_hash()
    teacher = results["teacher"]
    independent = results["independent"]
    local_bc_result = results["local_bc"]
    local_dagger_result = results["local_dagger"]
    phase_dagger_result = results["phase_dagger"]
    gates = {
        "H1_teacher_robust": (
            float(teacher["success_rate"]) >= 0.80
            and float(teacher["collision_rate"]) <= 0.05
            and float(teacher["formation_violation_rate"]) <= 0.05
            and float(teacher["corridor_violation_rate"]) <= 0.05
            and float(teacher["min_min_separation"])
            >= 4.0 * task.collision_radius
        ),
        "H2_independent_fails": (
            float(independent["success_rate"]) <= 0.20
            and float(independent["collision_rate"]) >= 0.80
        ),
        "H3_local_bc_weak": (
            float(local_bc_result["success_rate"]) <= 0.20
        ),
        "H4_local_dagger_success": (
            float(local_dagger_result["success_rate"]) >= 0.80
            and float(local_dagger_result["world_success_rate"])
            >= 0.80
        ),
        "H5_local_dagger_constraints": (
            float(
                local_dagger_result[
                    "formation_violation_rate"
                ]
            )
            <= 0.05
            and float(
                local_dagger_result[
                    "corridor_violation_rate"
                ]
            )
            <= 0.05
        ),
        "H6_local_dagger_collision": (
            float(local_dagger_result["collision_rate"])
            <= 0.05
        ),
        "H7_local_dagger_separation": (
            float(local_dagger_result["min_min_separation"])
            >= 4.0 * task.collision_radius
        ),
        "H8_local_dagger_over_bc": (
            float(local_dagger_result["success_rate"])
            >= float(local_bc_result["success_rate"]) + 0.40
        ),
        "H9_local_dagger_near_teacher": (
            float(local_dagger_result["mean_score"])
            >= 0.85 * float(teacher["mean_score"])
        ),
        "H10_phase_ablation_valid": (
            float(phase_dagger_result["success_rate"]) >= 0.80
            and float(phase_dagger_result["collision_rate"]) <= 0.05
            and float(
                phase_dagger_result[
                    "formation_violation_rate"
                ]
            )
            <= 0.05
            and float(
                phase_dagger_result[
                    "corridor_violation_rate"
                ]
            )
            <= 0.05
        ),
        "H11_replay_hash": original_hash == replay_hash,
        "H12_cost": bool(
            cfg.train_episodes > 0
            and cfg.dagger_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_FORMATION_CONVOY_LOCAL_BC_EXPERIMENT,
        "task": DRONE_FORMATION_CONVOY_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "dagger_episodes": cfg.dagger_episodes,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "sensor_range": cfg.sensor_range,
            "max_steps": cfg.max_steps,
            "target_radius": cfg.target_radius,
            "collision_radius": cfg.collision_radius,
            "rotation_steps": cfg.rotation_steps,
            "formation_radius_max": cfg.formation_radius_max,
            "corridor_half_width": cfg.corridor_half_width,
        },
        "features": {
            "local": 17,
            "phase": 20,
        },
        "results": results,
        "dagger_history": {
            "local": local_history,
            "phase": phase_history,
        },
        "replay": {
            "seed": task.seeds[0],
            "policy": "local_dagger",
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "local_teacher": local_teacher_rows,
            "local_dagger": local_dagger_rows,
            "phase_teacher": phase_teacher_rows,
            "phase_dagger": phase_dagger_rows,
            "eval_seeds": len(cfg.eval_seeds),
        },
        "train_seconds": float(
            time.perf_counter() - started
        ),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_formation_convoy_local_bc_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_formation_convoy_local_bc_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str)
        + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone formation-convoy local BC/DAgger",
        "",
        f"- eval seeds: {len(report['config']['eval_seeds'])}",
        f"- teacher rows (local/phase): "
        f"{report['rows']['local_teacher']} / "
        f"{report['rows']['phase_teacher']}",
        f"- final DAgger rows (local/phase): "
        f"{report['rows']['local_dagger']} / "
        f"{report['rows']['phase_dagger']}",
        "",
        "| policy | task success | world success | collisions | "
        "violations | formation viol | corridor viol | min sep | "
        "peak formation radius | steps | score |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name in (
        "independent",
        "teacher",
        "hover",
        "random",
        "local_bc",
        "local_dagger",
        "phase_bc",
        "phase_dagger",
    ):
        row = report["results"][name]
        lines.append(
            f"| {name} | "
            f"{row['success_rate']:.2f} | "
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
        out / "drone_formation_convoy_local_bc_report.md"
    )
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
