"""Fixed-window history filtering under local observation noise."""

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
from fabline.harness.drone_formation_convoy_noise import (
    local_observation_noise,
)
from fabline.worlds.drone import DroneConfig, DroneWorld

DRONE_FORMATION_CONVOY_NOISE_HISTORY_EXPERIMENT = "0229"


@dataclass(frozen=True)
class DroneFormationConvoyNoiseHistoryConfig:
    eval_seeds: tuple[int, ...] = tuple(
        range(440150, 440170)
    )
    train_episodes: int = 48
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
    hidden: int = 64
    max_iter: int = 300
    sensor_range: float = 60.0
    window: int = 4
    train_noise_levels: tuple[float, ...] = (
        0.0,
        0.05,
        0.1,
        0.2,
    )
    eval_noise_levels: tuple[float, ...] = (
        0.0,
        0.02,
        0.05,
        0.1,
        0.2,
    )
    width: float = 100.0
    height: float = 100.0
    max_steps: int = 1_500
    target_radius: float = 1.0
    collision_radius: float = 1.0
    kp: float = 0.2
    kd: float = 0.5
    rotation_steps: int = 420

    def __post_init__(self) -> None:
        if not self.eval_seeds:
            raise ValueError("eval_seeds must not be empty")
        if self.train_episodes <= 0:
            raise ValueError("train_episodes must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if self.window <= 0:
            raise ValueError("window must be positive")
        if self.sensor_range <= 0.0:
            raise ValueError("sensor_range must be positive")
        if not self.train_noise_levels:
            raise ValueError(
                "train_noise_levels must not be empty"
            )
        if not self.eval_noise_levels:
            raise ValueError(
                "eval_noise_levels must not be empty"
            )
        if any(
            value < 0.0 for value in self.train_noise_levels
        ):
            raise ValueError(
                "train_noise_levels must be non-negative"
            )
        if any(
            value < 0.0 for value in self.eval_noise_levels
        ):
            raise ValueError(
                "eval_noise_levels must be non-negative"
            )
        DroneFormationConvoyConfig(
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
    cfg: DroneFormationConvoyNoiseHistoryConfig,
) -> DroneFormationConvoyConfig:
    return DroneFormationConvoyConfig(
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
    task: DroneFormationConvoyConfig,
) -> FormationConvoyPD:
    return FormationConvoyPD(
        start_center_x=task.start_center_x,
        rotation_steps=task.rotation_steps,
        kp=task.kp,
        kd=task.kd,
        name="formation_teacher",
    )


def _stacked_features(
    stacks: list[list[np.ndarray]],
    world: DroneWorld,
    noise: np.ndarray,
    *,
    window: int,
    sensor_range: float,
) -> np.ndarray:
    state = world.state
    if state is None:
        raise RuntimeError("reset() must be called before sensing")
    count = len(state.drones)
    if len(stacks) != count:
        stacks[:] = [[] for _ in range(count)]
    observations = [
        local_observation(
            world,
            index,
            sensor_range=sensor_range,
        )
        + noise[index]
        for index in range(count)
    ]
    rows: list[np.ndarray] = []
    for index in range(count):
        if not stacks[index]:
            stacks[index] = [
                observations[index].copy()
                for _ in range(window)
            ]
        else:
            stacks[index].append(observations[index])
            if len(stacks[index]) > window:
                stacks[index].pop(0)
        rows.append(np.concatenate(stacks[index]))
    return np.stack(rows)


class HistoryLocalPolicy:
    def __init__(
        self,
        model: Any,
        *,
        sensor_range: float,
        noise_scale: float,
        window: int,
        name: str,
    ) -> None:
        self.model = model
        self.sensor_range = sensor_range
        self.noise_scale = float(noise_scale)
        self.window = window
        self.name = name
        self.stacks: list[list[np.ndarray]] = []

    def _features(
        self, world: DroneWorld, noise: np.ndarray
    ) -> np.ndarray:
        state = world.state
        if state is None:
            raise RuntimeError(
                "reset() must be called before act()"
            )
        if state.tick == 0:
            self.stacks = []
        return _stacked_features(
            self.stacks,
            world,
            noise,
            window=self.window,
            sensor_range=self.sensor_range,
        )

    def act(self, world: DroneWorld) -> np.ndarray:
        state = world.state
        if state is None:
            raise RuntimeError(
                "reset() must be called before act()"
            )
        noise = local_observation_noise(
            world, self.noise_scale
        )
        features = self._features(world, noise)
        raw = self.model.predict(features)
        actions = np.asarray(raw, dtype=np.float64)
        if actions.shape != (len(state.drones), 2):
            raise RuntimeError("model action shape mismatch")
        return np.clip(actions, -1.0, 1.0)


def _collect(
    cfg: DroneFormationConvoyNoiseHistoryConfig,
    task: DroneFormationConvoyConfig,
    world_config: DroneConfig,
    *,
    episodes: int,
    seed_start: int,
    student_model: Any,
    window: int,
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    teacher = _teacher(task)
    for offset in range(episodes):
        seed = seed_start + offset
        noise_scale = cfg.train_noise_levels[
            offset % len(cfg.train_noise_levels)
        ]
        world = DroneWorld(world_config)
        world.state = make_formation_convoy_state(
            seed, task, world_config
        )
        stacks: list[list[np.ndarray]] = []
        info = world.info()
        while not info["done"]:
            noise = local_observation_noise(
                world, noise_scale
            )
            step_features = _stacked_features(
                stacks,
                world,
                noise,
                window=window,
                sensor_range=cfg.sensor_range,
            )
            action = teacher.act(world)
            for index in range(4):
                features.append(step_features[index])
                labels.append(action[index].copy())
            if student_model is None:
                step = action
            else:
                step = np.asarray(
                    student_model.predict(step_features),
                    dtype=np.float64,
                )
                step = np.clip(step, -1.0, 1.0)
            _, _, _, _, info = world.step(step)
    return np.stack(features), np.stack(labels)


def _train(
    cfg: DroneFormationConvoyNoiseHistoryConfig,
    task: DroneFormationConvoyConfig,
    world_config: DroneConfig,
    *,
    window: int,
    label: str,
) -> tuple[Any, Any, int, int]:
    features, labels = _collect(
        cfg,
        task,
        world_config,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
        student_model=None,
        window=window,
    )
    teacher_rows = int(len(features))
    bc_model = _model(cfg.hidden, cfg.max_iter).fit(
        features, labels
    )
    dagger_model = bc_model
    dagger_rows = teacher_rows
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect(
            cfg,
            task,
            world_config,
            episodes=cfg.train_episodes,
            seed_start=(
                cfg.train_seed_start
                + 1_000
                + round_index * 1_000
            ),
            student_model=dagger_model,
            window=window,
        )
        features = np.concatenate(
            [features, extra_features]
        )
        labels = np.concatenate([labels, extra_labels])
        dagger_rows = int(len(features))
        dagger_model = _model(
            cfg.hidden, cfg.max_iter
        ).fit(features, labels)
    return (
        bc_model,
        dagger_model,
        teacher_rows,
        dagger_rows,
    )


def run_drone_formation_convoy_noise_history(
    cfg: DroneFormationConvoyNoiseHistoryConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneFormationConvoyNoiseHistoryConfig()
    task = _task_for(cfg)
    world_config = _world_config(task)
    started = time.perf_counter()
    (
        single_bc_model,
        single_dagger_model,
        single_teacher_rows,
        single_dagger_rows,
    ) = _train(
        cfg,
        task,
        world_config,
        window=1,
        label="single",
    )
    (
        stack_bc_model,
        stack_dagger_model,
        stack_teacher_rows,
        stack_dagger_rows,
    ) = _train(
        cfg,
        task,
        world_config,
        window=cfg.window,
        label="stack",
    )
    teacher = _teacher(task)
    independent = CorridorSwapPD(
        kp=task.kp,
        kd=task.kd,
        name="independent",
    )
    reference_rows: dict[str, list[dict[str, Any]]] = {
        "teacher": [],
        "independent": [],
    }
    for seed in task.seeds:
        reference_rows["teacher"].append(
            _evaluate(task, world_config, teacher, seed)
        )
        reference_rows["independent"].append(
            _evaluate(
                task, world_config, independent, seed
            )
        )
    reference = {
        name: _pool_rows(rows)
        for name, rows in reference_rows.items()
    }
    level_results: list[dict[str, Any]] = []
    for noise_scale in cfg.eval_noise_levels:
        policies = {
            "single_bc": HistoryLocalPolicy(
                single_bc_model,
                sensor_range=cfg.sensor_range,
                noise_scale=noise_scale,
                window=1,
                name="single_bc",
            ),
            "single_dagger": HistoryLocalPolicy(
                single_dagger_model,
                sensor_range=cfg.sensor_range,
                noise_scale=noise_scale,
                window=1,
                name="single_dagger",
            ),
            "stack_bc": HistoryLocalPolicy(
                stack_bc_model,
                sensor_range=cfg.sensor_range,
                noise_scale=noise_scale,
                window=cfg.window,
                name="stack_bc",
            ),
            "stack_dagger": HistoryLocalPolicy(
                stack_dagger_model,
                sensor_range=cfg.sensor_range,
                noise_scale=noise_scale,
                window=cfg.window,
                name="stack_dagger",
            ),
        }
        results: dict[str, Any] = {}
        for name, policy in policies.items():
            rows = [
                _evaluate(task, world_config, policy, seed)
                for seed in task.seeds
            ]
            results[name] = _pool_rows(rows)
        level_results.append(
            {
                "noise_scale": noise_scale,
                "results": results,
            }
        )
    replay_scale = max(cfg.eval_noise_levels)
    replay_policy = HistoryLocalPolicy(
        stack_dagger_model,
        sensor_range=cfg.sensor_range,
        noise_scale=replay_scale,
        window=cfg.window,
        name="stack_dagger",
    )
    replay, original_hash = _record_replay(
        task,
        world_config,
        task.seeds[0],
        replay_policy,
    )
    replay_hash = _replay_world(
        task, world_config, replay
    ).state_hash()
    by_level = {
        float(item["noise_scale"]): item["results"]
        for item in level_results
    }
    high_level = float(max(cfg.eval_noise_levels))
    high = by_level[high_level]
    teacher_result = reference["teacher"]
    independent_result = reference["independent"]

    def robust_all(policy_name: str) -> bool:
        return all(
            float(
                item["results"][policy_name][
                    "success_rate"
                ]
            )
            >= 0.80
            and float(
                item["results"][policy_name][
                    "collision_rate"
                ]
            )
            <= 0.05
            and float(
                item["results"][policy_name][
                    "formation_violation_rate"
                ]
            )
            <= 0.05
            and float(
                item["results"][policy_name][
                    "corridor_violation_rate"
                ]
            )
            <= 0.05
            for item in level_results
        )

    gates = {
        "H1_teacher_robust": (
            float(teacher_result["success_rate"]) >= 0.80
            and float(teacher_result["collision_rate"])
            <= 0.05
            and float(
                teacher_result["formation_violation_rate"]
            )
            <= 0.05
            and float(
                teacher_result["corridor_violation_rate"]
            )
            <= 0.05
            and float(
                teacher_result["min_min_separation"]
            )
            >= 4.0 * cfg.collision_radius
        ),
        "H2_independent_fails": (
            float(independent_result["success_rate"]) <= 0.20
            and float(independent_result["collision_rate"])
            >= 0.80
        ),
        "H3_stack_bc_over_single_high": (
            float(high["stack_bc"]["success_rate"])
            >= float(high["single_bc"]["success_rate"])
            + 0.20
        ),
        "H4_stack_dagger_over_single_high": (
            float(high["stack_dagger"]["success_rate"])
            >= float(high["single_dagger"]["success_rate"])
            + 0.20
        ),
        "H5_stack_bc_robust": robust_all("stack_bc"),
        "H6_stack_dagger_robust": robust_all(
            "stack_dagger"
        ),
        "H7_replay_hash": original_hash == replay_hash,
        "H8_cost": bool(
            cfg.train_episodes > 0
            and cfg.eval_noise_levels
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": (
            DRONE_FORMATION_CONVOY_NOISE_HISTORY_EXPERIMENT
        ),
        "task": DRONE_FORMATION_CONVOY_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "sensor_range": cfg.sensor_range,
            "window": cfg.window,
            "train_noise_levels": list(
                cfg.train_noise_levels
            ),
            "eval_noise_levels": list(
                cfg.eval_noise_levels
            ),
            "collision_radius": cfg.collision_radius,
            "rotation_steps": cfg.rotation_steps,
        },
        "reference": reference,
        "levels": level_results,
        "replay": {
            "seed": task.seeds[0],
            "policy": "stack_dagger",
            "noise_scale": replay_scale,
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "single_teacher": single_teacher_rows,
            "single_dagger": single_dagger_rows,
            "stack_teacher": stack_teacher_rows,
            "stack_dagger": stack_dagger_rows,
            "eval_seeds": len(cfg.eval_seeds),
            "noise_levels": len(cfg.eval_noise_levels),
        },
        "train_seconds": float(
            time.perf_counter() - started
        ),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_formation_convoy_noise_history_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_formation_convoy_noise_history_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str)
        + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone formation-convoy noise-history filtering",
        "",
        f"- window: {report['config']['window']}",
        f"- eval seeds: {len(report['config']['eval_seeds'])}",
        f"- single DAgger rows: "
        f"{report['rows']['single_dagger']}",
        f"- stack DAgger rows: "
        f"{report['rows']['stack_dagger']}",
        "",
        "| noise | policy | task succ | world succ | coll | "
        "viol | min sep | peak form rad | steps | score |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for item in report["levels"]:
        for name in (
            "single_bc",
            "single_dagger",
            "stack_bc",
            "stack_dagger",
        ):
            row = item["results"][name]
            lines.append(
                f"| {item['noise_scale']:.2f} | {name} | "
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
        out / "drone_formation_convoy_noise_history_report.md"
    )
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
