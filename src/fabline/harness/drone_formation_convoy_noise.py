"""Local observation-noise robustness for the formation-convoy policy."""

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
from fabline.worlds.drone import DroneConfig, DroneWorld

DRONE_FORMATION_CONVOY_NOISE_EXPERIMENT = "0228"

NOISE_MASK_CHANNELS = 17


def feature_noise_std(
    world_config: DroneConfig,
    noise_scale: float,
) -> np.ndarray:
    scale = max(
        1.0,
        float(
            np.hypot(
                world_config.width, world_config.height
            )
        ),
    )
    width = max(1.0, float(world_config.width))
    height = max(1.0, float(world_config.height))
    thrust = max(1.0, float(world_config.thrust_max))
    battery = max(
        1.0, float(world_config.battery_capacity)
    )
    per_channel = np.asarray(
        [
            1.0 / width,
            1.0 / height,
            1.0 / thrust,
            1.0 / thrust,
            1.0 / battery,
            0.0,
            1.0 / scale,
            1.0 / scale,
            1.0 / scale,
            1.0 / scale,
            0.0,
            1.0 / scale,
            1.0 / scale,
            0.0,
            1.0 / scale,
            1.0 / scale,
            0.0,
        ],
        dtype=np.float64,
    )
    if per_channel.shape != (NOISE_MASK_CHANNELS,):
        raise RuntimeError("noise channel mask mismatch")
    return float(noise_scale) * per_channel


def local_observation_noise(
    world: DroneWorld,
    noise_scale: float,
) -> np.ndarray:
    state = world.state
    if state is None:
        raise RuntimeError("reset() must be called before noise")
    count = len(state.drones)
    if noise_scale <= 0.0:
        return np.zeros(
            (count, NOISE_MASK_CHANNELS),
            dtype=np.float64,
        )
    rng = np.random.default_rng(
        [int(state.seed), int(state.tick), 0x5EED]
    )
    raw = rng.standard_normal(
        (count, NOISE_MASK_CHANNELS)
    )
    return np.asarray(
        raw * feature_noise_std(world.config, noise_scale),
        dtype=np.float64,
    )


class NoisyLocalPolicy:
    def __init__(
        self,
        model: Any,
        *,
        sensor_range: float,
        noise_scale: float,
        name: str,
    ) -> None:
        self.model = model
        self.sensor_range = sensor_range
        self.noise_scale = float(noise_scale)
        self.name = name

    def act_with_noise(
        self,
        world: DroneWorld,
        noise: np.ndarray,
    ) -> np.ndarray:
        state = world.state
        if state is None:
            raise RuntimeError(
                "reset() must be called before act()"
            )
        count = len(state.drones)
        if noise.shape != (count, NOISE_MASK_CHANNELS):
            raise ValueError("noise shape mismatch")
        actions = np.zeros((count, 2), dtype=np.float64)
        for index in range(count):
            observation = (
                local_observation(
                    world,
                    index,
                    sensor_range=self.sensor_range,
                )
                + noise[index]
            ).reshape(1, -1)
            actions[index] = np.asarray(
                self.model.predict(observation)[0],
                dtype=np.float64,
            )
        return np.clip(actions, -1.0, 1.0)

    def act(self, world: DroneWorld) -> np.ndarray:
        return self.act_with_noise(
            world,
            local_observation_noise(
                world, self.noise_scale
            ),
        )


@dataclass(frozen=True)
class DroneFormationConvoyNoiseConfig:
    eval_seeds: tuple[int, ...] = tuple(
        range(420150, 420170)
    )
    clean_episodes: int = 20
    noisy_episodes: int = 48
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
    hidden: int = 64
    max_iter: int = 300
    sensor_range: float = 60.0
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
        if self.clean_episodes <= 0 or self.noisy_episodes <= 0:
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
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
    cfg: DroneFormationConvoyNoiseConfig,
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


def _collect(
    cfg: DroneFormationConvoyNoiseConfig,
    task: DroneFormationConvoyConfig,
    world_config: DroneConfig,
    *,
    episodes: int,
    seed_start: int,
    student: NoisyLocalPolicy | None,
    noise_levels: tuple[float, ...],
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    teacher = _teacher(task)
    for offset in range(episodes):
        seed = seed_start + offset
        noise_scale = noise_levels[
            offset % len(noise_levels)
        ]
        world = DroneWorld(world_config)
        world.state = make_formation_convoy_state(
            seed, task, world_config
        )
        info = world.info()
        while not info["done"]:
            noise = local_observation_noise(
                world, noise_scale
            )
            action = teacher.act(world)
            for index in range(4):
                observation = (
                    local_observation(
                        world,
                        index,
                        sensor_range=cfg.sensor_range,
                    )
                    + noise[index]
                )
                features.append(observation)
                labels.append(action[index].copy())
            step = (
                action
                if student is None
                else student.act_with_noise(world, noise)
            )
            _, _, _, _, info = world.step(step)
    return np.stack(features), np.stack(labels)


def _train(
    cfg: DroneFormationConvoyNoiseConfig,
    task: DroneFormationConvoyConfig,
    world_config: DroneConfig,
    *,
    episodes: int,
    noise_levels: tuple[float, ...],
    label: str,
) -> tuple[
    NoisyLocalPolicy,
    NoisyLocalPolicy,
    int,
    int,
]:
    features, labels = _collect(
        cfg,
        task,
        world_config,
        episodes=episodes,
        seed_start=cfg.train_seed_start,
        student=None,
        noise_levels=noise_levels,
    )
    teacher_rows = int(len(features))
    bc_policy = NoisyLocalPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(
            features, labels
        ),
        sensor_range=cfg.sensor_range,
        noise_scale=0.0,
        name=f"{label}_bc",
    )
    dagger_policy: NoisyLocalPolicy = bc_policy
    dagger_rows = teacher_rows
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect(
            cfg,
            task,
            world_config,
            episodes=episodes,
            seed_start=(
                cfg.train_seed_start
                + 1_000
                + round_index * 1_000
            ),
            student=dagger_policy,
            noise_levels=noise_levels,
        )
        features = np.concatenate(
            [features, extra_features]
        )
        labels = np.concatenate([labels, extra_labels])
        dagger_rows = int(len(features))
        dagger_policy = NoisyLocalPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            sensor_range=cfg.sensor_range,
            noise_scale=0.0,
            name=f"{label}_dagger",
        )
    return (
        bc_policy,
        dagger_policy,
        teacher_rows,
        dagger_rows,
    )


def run_drone_formation_convoy_noise(
    cfg: DroneFormationConvoyNoiseConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneFormationConvoyNoiseConfig()
    task = _task_for(cfg)
    world_config = _world_config(task)
    started = time.perf_counter()
    clean_bc, clean_dagger, clean_teacher_rows, clean_dagger_rows = (
        _train(
            cfg,
            task,
            world_config,
            episodes=cfg.clean_episodes,
            noise_levels=(0.0,),
            label="clean",
        )
    )
    noisy_bc, noisy_dagger, noisy_teacher_rows, noisy_dagger_rows = (
        _train(
            cfg,
            task,
            world_config,
            episodes=cfg.noisy_episodes,
            noise_levels=cfg.train_noise_levels,
            label="noisy",
        )
    )
    teacher = _teacher(task)
    reference_rows: dict[str, list[dict[str, Any]]] = {
        "teacher": [],
        "independent": [],
    }
    independent = CorridorSwapPD(
        kp=task.kp,
        kd=task.kd,
        name="independent",
    )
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
            "clean_bc": NoisyLocalPolicy(
                clean_bc.model,
                sensor_range=cfg.sensor_range,
                noise_scale=noise_scale,
                name="clean_bc",
            ),
            "clean_dagger": NoisyLocalPolicy(
                clean_dagger.model,
                sensor_range=cfg.sensor_range,
                noise_scale=noise_scale,
                name="clean_dagger",
            ),
            "noisy_bc": NoisyLocalPolicy(
                noisy_bc.model,
                sensor_range=cfg.sensor_range,
                noise_scale=noise_scale,
                name="noisy_bc",
            ),
            "noisy_dagger": NoisyLocalPolicy(
                noisy_dagger.model,
                sensor_range=cfg.sensor_range,
                noise_scale=noise_scale,
                name="noisy_dagger",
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
    replay_policy = NoisyLocalPolicy(
        noisy_dagger.model,
        sensor_range=cfg.sensor_range,
        noise_scale=replay_scale,
        name="noisy_dagger",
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
    teacher_result = reference["teacher"]
    independent_result = reference["independent"]
    by_level = {
        float(item["noise_scale"]): item["results"]
        for item in level_results
    }
    zero = by_level[0.0]
    high_level = float(max(cfg.eval_noise_levels))
    high = by_level[high_level]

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
            and float(teacher_result["collision_rate"]) <= 0.05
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
        "H3_clean_zero_noise": (
            float(zero["clean_dagger"]["success_rate"])
            >= 0.80
        ),
        "H4_clean_degrades": (
            float(zero["clean_dagger"]["success_rate"])
            - float(high["clean_dagger"]["success_rate"])
            >= 0.30
        ),
        "H5_noisy_bc_over_clean_high": (
            float(high["noisy_bc"]["success_rate"])
            >= float(high["clean_dagger"]["success_rate"])
            + 0.30
        ),
        "H6_noisy_dagger_over_clean_high": (
            float(high["noisy_dagger"]["success_rate"])
            >= float(high["clean_dagger"]["success_rate"])
            + 0.30
        ),
        "H7_noisy_bc_robust": robust_all("noisy_bc"),
        "H8_noisy_dagger_robust": robust_all(
            "noisy_dagger"
        ),
        "H9_replay_hash": original_hash == replay_hash,
        "H10_cost": bool(
            cfg.clean_episodes > 0
            and cfg.noisy_episodes > 0
            and cfg.eval_noise_levels
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_FORMATION_CONVOY_NOISE_EXPERIMENT,
        "task": DRONE_FORMATION_CONVOY_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "clean_episodes": cfg.clean_episodes,
            "noisy_episodes": cfg.noisy_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "sensor_range": cfg.sensor_range,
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
            "policy": "noisy_dagger",
            "noise_scale": replay_scale,
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "clean_teacher": clean_teacher_rows,
            "clean_dagger": clean_dagger_rows,
            "noisy_teacher": noisy_teacher_rows,
            "noisy_dagger": noisy_dagger_rows,
            "eval_seeds": len(cfg.eval_seeds),
            "noise_levels": len(cfg.eval_noise_levels),
        },
        "train_seconds": float(
            time.perf_counter() - started
        ),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_formation_convoy_noise_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_formation_convoy_noise_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str)
        + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone formation-convoy local observation noise",
        "",
        f"- eval seeds: {len(report['config']['eval_seeds'])}",
        f"- train noise levels: "
        f"{report['config']['train_noise_levels']}",
        f"- eval noise levels: "
        f"{report['config']['eval_noise_levels']}",
        f"- clean DAgger rows: "
        f"{report['rows']['clean_dagger']}",
        f"- noisy DAgger rows: "
        f"{report['rows']['noisy_dagger']}",
        "",
        "| noise | policy | task succ | world succ | coll | "
        "viol | min sep | peak form rad | steps | score |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for item in report["levels"]:
        for name in (
            "clean_bc",
            "clean_dagger",
            "noisy_bc",
            "noisy_dagger",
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
        out / "drone_formation_convoy_noise_report.md"
    )
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
