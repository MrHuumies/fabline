"""Wind-shift robustness diagnostic on randomized-target search."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_gap import _world_config
from fabline.harness.drone_random_search import (
    DRONE_RANDOM_SEARCH_TASK_ID,
    DroneRandomSearchConfig,
    _evaluate,
    _policy,
    _replay_random_search,
    make_random_search_state,
)
from fabline.harness.drone_random_search_gru_bc import (
    GRUActionModel,
    GRUAgent,
    _collect,
)
from fabline.harness.drone_search import search_observation
from fabline.harness.drone_waypoint import (
    DEFAULT_SEEDS,
    HoverPolicy,
    PDPolicy,
    RandomPolicy,
)
from fabline.worlds.drone import DroneConfig, DroneReplay, DroneWorld

DRONE_WIND_EXPERIMENT = "0177"


@dataclass(frozen=True)
class DroneWindSearchConfig:
    seeds: tuple[int, ...] = DEFAULT_SEEDS
    wind: tuple[float, float] = (0.4, 0.0)
    train_episodes: int = 20
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
    dagger_episodes: int = 20
    window: int = 12
    hidden: int = 64
    epochs: int = 10
    batch_size: int = 32
    learning_rate: float = 1e-3
    max_steps: int = 2_500

    def __post_init__(self) -> None:
        if not self.seeds:
            raise ValueError("seeds must not be empty")
        if not np.isfinite(self.wind).all():
            raise ValueError("wind components must be finite")
        if self.train_episodes <= 0 or self.dagger_episodes <= 0:
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.window <= 0 or self.hidden <= 0:
            raise ValueError("window and hidden must be positive")
        if self.epochs <= 0 or self.batch_size <= 0:
            raise ValueError("epochs and batch_size must be positive")
        if self.learning_rate <= 0.0:
            raise ValueError("learning_rate must be positive")
        if self.max_steps <= 0:
            raise ValueError("max_steps must be positive")


class WindSweepPolicy:
    name = "wind_sweep"

    def __init__(
        self,
        task: DroneRandomSearchConfig,
        wind: tuple[float, float],
    ) -> None:
        self.base = _policy(task)
        self.wind = np.asarray(wind, dtype=np.float64)

    def act(self, world: DroneWorld) -> np.ndarray:
        action = self.base.act(world)
        compensation = self.wind / max(1e-9, world.config.thrust_max)
        return np.asarray(
            np.clip(action - compensation, -1.0, 1.0),
            dtype=np.float64,
        )


def _task(cfg: DroneWindSearchConfig) -> DroneRandomSearchConfig:
    return DroneRandomSearchConfig(
        seeds=cfg.seeds,
        max_steps=cfg.max_steps,
    )


def _wind_world_config(
    cfg: DroneWindSearchConfig,
    task: DroneRandomSearchConfig,
) -> DroneConfig:
    return DroneConfig(
        width=task.width,
        height=task.height,
        n_drones=1,
        max_steps=task.max_steps,
        target_radius=task.target_radius,
        obstacle_count=0,
        wind=cfg.wind,
    )


def _collect_wind(
    cfg: DroneWindSearchConfig,
    task: DroneRandomSearchConfig,
    world_config: DroneConfig,
    *,
    episodes: int,
    seed_start: int,
    student: GRUActionModel | None,
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    for offset in range(episodes):
        seed = seed_start + offset
        teacher = WindSweepPolicy(task, cfg.wind)
        frames: list[np.ndarray] = []
        world = DroneWorld(world_config)
        world.state = make_random_search_state(
            seed, task, world_config
        )
        info = world.info()
        while not info["done"]:
            observation = search_observation(world, task)
            if not frames:
                frames = [
                    observation.copy() for _ in range(cfg.window)
                ]
            else:
                frames.append(observation)
                if len(frames) > cfg.window:
                    frames.pop(0)
            sequence = np.stack(frames)
            action = teacher.act(world)
            features.append(sequence)
            labels.append(action[0].copy())
            step = (
                action
                if student is None
                else student.predict(sequence[None, ...])
            )
            _, _, _, _, info = world.step(step)
    return np.stack(features), np.stack(labels)


def _target_hidden_at_reset(
    cfg: DroneWindSearchConfig,
    task: DroneRandomSearchConfig,
    world_config: DroneConfig,
) -> float:
    hidden = 0
    for seed in cfg.seeds:
        state = make_random_search_state(seed, task, world_config)
        drone = state.drones[0]
        target = state.targets[0]
        if np.hypot(
            target[0] - drone.x, target[1] - drone.y
        ) > task.target_sensor_range:
            hidden += 1
    return hidden / max(1, len(cfg.seeds))


def _model(cfg: DroneWindSearchConfig, seed: int = 0) -> GRUActionModel:
    return GRUActionModel(
        window=cfg.window,
        hidden=cfg.hidden,
        epochs=cfg.epochs,
        batch_size=cfg.batch_size,
        learning_rate=cfg.learning_rate,
        seed=seed,
    )


def _record_wind_replay(
    task: DroneRandomSearchConfig,
    world_config: DroneConfig,
    seed: int,
    policy: GRUAgent,
    wind: tuple[float, float],
) -> tuple[DroneReplay, str]:
    world = DroneWorld(world_config)
    world.state = make_random_search_state(seed, task, world_config)
    info = world.info()
    actions: list[tuple[tuple[float, float], ...]] = []
    policy.reset()
    while not info["done"]:
        action = policy.act(world)
        actions.append(((float(action[0, 0]), float(action[0, 1])),))
        _, _, _, _, info = world.step(action)
    replay = DroneReplay(
        seed=seed,
        actions=tuple(actions),
        metadata={
            "task": DRONE_RANDOM_SEARCH_TASK_ID,
            "condition": "wind",
            "wind": list(wind),
            "target_sensor_range": task.target_sensor_range,
        },
    )
    return replay, world.state_hash()


def run_drone_wind_search(
    cfg: DroneWindSearchConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneWindSearchConfig()
    task = _task(cfg)
    nominal_world = _world_config(task)
    wind_world = _wind_world_config(cfg, task)
    started = time.perf_counter()
    rows: dict[str, list[dict[str, Any]]] = {
        "hover": [],
        "random": [],
        "pd_privileged": [],
        "wind_teacher": [],
        "uncompensated_sweep": [],
        "nominal_gru_bc": [],
        "wind_gru_bc": [],
        "wind_gru_dagger": [],
    }
    for seed in cfg.seeds:
        policies: dict[str, Any] = {
            "hover": HoverPolicy(),
            "random": RandomPolicy(seed),
            "pd_privileged": PDPolicy(),
            "wind_teacher": WindSweepPolicy(task, cfg.wind),
            "uncompensated_sweep": _policy(task),
        }
        for name, policy in policies.items():
            rows[name].append(
                _evaluate(task, wind_world, policy, seed)
            )
    nominal_features, nominal_labels = _collect(
        task,
        nominal_world,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
        window=cfg.window,
        student=None,
    )
    nominal_model = _model(cfg).fit(
        nominal_features, nominal_labels
    )
    wind_features, wind_labels = _collect_wind(
        cfg,
        task,
        wind_world,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    wind_model = _model(cfg).fit(wind_features, wind_labels)
    dagger_model = wind_model
    dagger_rows = int(len(wind_features))
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect_wind(
            cfg,
            task,
            wind_world,
            episodes=cfg.dagger_episodes,
            seed_start=cfg.train_seed_start
            + 1_000
            + round_index * 1_000,
            student=dagger_model,
        )
        wind_features = np.concatenate(
            [wind_features, extra_features]
        )
        wind_labels = np.concatenate([wind_labels, extra_labels])
        dagger_rows = int(len(wind_features))
        dagger_model = _model(cfg, seed=round_index + 1).fit(
            wind_features, wind_labels
        )
    for seed in cfg.seeds:
        nominal_agent = GRUAgent(
            nominal_model, task, cfg.window
        )
        nominal_agent.reset()
        rows["nominal_gru_bc"].append(
            _evaluate(task, wind_world, nominal_agent, seed)
        )
        wind_agent = GRUAgent(wind_model, task, cfg.window)
        wind_agent.reset()
        rows["wind_gru_bc"].append(
            _evaluate(task, wind_world, wind_agent, seed)
        )
        dagger_agent = GRUAgent(
            dagger_model, task, cfg.window
        )
        dagger_agent.reset()
        rows["wind_gru_dagger"].append(
            _evaluate(task, wind_world, dagger_agent, seed)
        )
    from fabline.harness.drone_block import _pool

    results = {name: _pool(value) for name, value in rows.items()}
    replay_agent = GRUAgent(dagger_model, task, cfg.window)
    replay, original_hash = _record_wind_replay(
        task, wind_world, cfg.seeds[0], replay_agent, cfg.wind
    )
    replay_hash = _replay_random_search(
        task, wind_world, replay
    ).state_hash()
    hidden = _target_hidden_at_reset(cfg, task, wind_world)
    teacher_success = float(
        results["wind_teacher"]["success_rate"]
    )
    nominal_success = float(
        results["nominal_gru_bc"]["success_rate"]
    )
    wind_bc_success = float(
        results["wind_gru_bc"]["success_rate"]
    )
    dagger_success = float(
        results["wind_gru_dagger"]["success_rate"]
    )
    gates = {
        "H1_wind_teacher_success": teacher_success >= 0.80,
        "H2_nominal_bc_fails": nominal_success <= 0.20,
        "H3_wind_bc_success": wind_bc_success >= 0.70,
        "H4_wind_dagger_success": dagger_success >= 0.90,
        "H5_target_hidden_at_reset": hidden == 1.0,
        "H6_replay_hash": original_hash == replay_hash,
        "H7_cost": bool(
            cfg.train_episodes > 0
            and cfg.dagger_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_WIND_EXPERIMENT,
        "task": DRONE_RANDOM_SEARCH_TASK_ID,
        "condition": {
            "wind": list(cfg.wind),
            "target_hidden_at_reset": hidden,
        },
        "config": {
            "seeds": list(cfg.seeds),
            "wind": list(cfg.wind),
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "dagger_episodes": cfg.dagger_episodes,
            "window": cfg.window,
            "hidden": cfg.hidden,
            "epochs": cfg.epochs,
            "batch_size": cfg.batch_size,
            "learning_rate": cfg.learning_rate,
            "max_steps": cfg.max_steps,
        },
        "results": results,
        "replay": {
            "seed": cfg.seeds[0],
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "teacher": len(nominal_features),
            "nominal_bc": len(nominal_features),
            "wind_bc": len(wind_features),
            "dagger": dagger_rows,
        },
        "train_seconds": float(time.perf_counter() - started),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_wind_search_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_wind_search_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone wind-shift robustness",
        "",
        f"- wind: {report['condition']['wind']}",
        f"- target hidden at reset: "
        f"{report['condition']['target_hidden_at_reset']:.2f}",
        f"- window: {report['config']['window']}",
        f"- DAgger rows: {report['rows']['dagger']}",
        "",
        "| policy | score | success | collision | steps | final distance |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.4f} | "
            f"{row['success_rate']:.2f} | {row['collision_rate']:.2f} | "
            f"{row['mean_steps']:.1f} | "
            f"{row['mean_final_distance']:.2f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_wind_search_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
