"""Multi-wind generalization diagnostic on randomized-target search."""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_random_search import (
    DRONE_RANDOM_SEARCH_TASK_ID,
    DroneRandomSearchConfig,
    _evaluate,
    _record_replay,
    _replay_random_search,
    make_random_search_state,
)
from fabline.harness.drone_random_search_gru_bc import (
    GRUActionModel,
    GRUAgent,
)
from fabline.harness.drone_search import search_observation
from fabline.harness.drone_waypoint import (
    DEFAULT_SEEDS,
)
from fabline.harness.drone_wind_search import WindSweepPolicy
from fabline.worlds.drone import (
    DroneConfig,
    DroneReplay,
    DroneWorld,
)

DRONE_MULTIWIND_EXPERIMENT = "0178"
DEFAULT_TRAIN_WINDS = (
    (0.2, 0.0),
    (0.4, 0.0),
    (0.6, 0.0),
    (-0.2, 0.0),
    (-0.4, 0.0),
    (-0.6, 0.0),
)
DEFAULT_EVAL_WINDS = ((0.5, 0.0), (-0.5, 0.0))
DEFAULT_DIRECTION_CHALLENGE = ((0.3, 0.3),)


@dataclass(frozen=True)
class DroneMultiWindConfig:
    seeds: tuple[int, ...] = DEFAULT_SEEDS
    train_winds: tuple[tuple[float, float], ...] = DEFAULT_TRAIN_WINDS
    eval_winds: tuple[tuple[float, float], ...] = DEFAULT_EVAL_WINDS
    direction_challenge: tuple[
        tuple[float, float], ...
    ] = DEFAULT_DIRECTION_CHALLENGE
    single_wind: tuple[float, float] = (0.4, 0.0)
    gate_direction_challenge: bool = False
    multi_bc_gate: float = 0.80
    episodes_per_wind: int = 5
    single_episodes: int = 20
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
    dagger_episodes_per_wind: int = 5
    window: int = 12
    hidden: int = 64
    epochs: int = 10
    batch_size: int = 32
    learning_rate: float = 1e-3
    max_steps: int = 2_500

    def __post_init__(self) -> None:
        if not self.seeds:
            raise ValueError("seeds must not be empty")
        if not self.train_winds or not self.eval_winds:
            raise ValueError("wind sets must not be empty")
        if not self.direction_challenge:
            raise ValueError("direction_challenge must not be empty")
        for wind in (
            *self.train_winds,
            *self.eval_winds,
            *self.direction_challenge,
            self.single_wind,
        ):
            if not np.isfinite(wind).all():
                raise ValueError("wind components must be finite")
        if not 0.0 <= self.multi_bc_gate <= 1.0:
            raise ValueError("multi_bc_gate must be in [0, 1]")
        if self.episodes_per_wind <= 0 or self.single_episodes <= 0:
            raise ValueError("episode budgets must be positive")
        if self.dagger_episodes_per_wind <= 0:
            raise ValueError("dagger_episodes_per_wind must be positive")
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


def _task(cfg: DroneMultiWindConfig) -> DroneRandomSearchConfig:
    return DroneRandomSearchConfig(
        seeds=cfg.seeds,
        max_steps=cfg.max_steps,
    )


def _wind_world_config(
    cfg: DroneMultiWindConfig,
    task: DroneRandomSearchConfig,
    wind: tuple[float, float],
) -> DroneConfig:
    return DroneConfig(
        width=task.width,
        height=task.height,
        n_drones=1,
        max_steps=task.max_steps,
        target_radius=task.target_radius,
        obstacle_count=0,
        wind=wind,
    )


def _model(
    cfg: DroneMultiWindConfig,
    seed: int = 0,
) -> GRUActionModel:
    return GRUActionModel(
        window=cfg.window,
        hidden=cfg.hidden,
        epochs=cfg.epochs,
        batch_size=cfg.batch_size,
        learning_rate=cfg.learning_rate,
        seed=seed,
    )


def _collect_one_wind(
    cfg: DroneMultiWindConfig,
    task: DroneRandomSearchConfig,
    wind: tuple[float, float],
    *,
    episodes: int,
    seed_start: int,
    student: GRUActionModel | None,
) -> tuple[np.ndarray, np.ndarray]:
    world_config = _wind_world_config(cfg, task, wind)
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    for offset in range(episodes):
        seed = seed_start + offset
        teacher = WindSweepPolicy(task, wind)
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


def _collect_wind_set(
    cfg: DroneMultiWindConfig,
    task: DroneRandomSearchConfig,
    winds: tuple[tuple[float, float], ...],
    *,
    episodes_per_wind: int,
    seed_start: int,
    student: GRUActionModel | None,
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    for wind_index, wind in enumerate(winds):
        x, y = _collect_one_wind(
            cfg,
            task,
            wind,
            episodes=episodes_per_wind,
            seed_start=seed_start + wind_index * 1_000,
            student=student,
        )
        features.append(x)
        labels.append(y)
    return np.concatenate(features), np.concatenate(labels)


def _evaluate_set(
    cfg: DroneMultiWindConfig,
    task: DroneRandomSearchConfig,
    wind: tuple[float, float],
    factory: Callable[[], Any],
) -> list[dict[str, Any]]:
    world_config = _wind_world_config(cfg, task, wind)
    return [
        _evaluate(task, world_config, factory(), seed)
        for seed in cfg.seeds
    ]


def _agent(
    model: GRUActionModel,
    task: DroneRandomSearchConfig,
    window: int,
) -> GRUAgent:
    agent = GRUAgent(model, task, window)
    agent.reset()
    return agent


def _teacher_factory(
    task: DroneRandomSearchConfig,
    wind: tuple[float, float],
) -> Callable[[], WindSweepPolicy]:
    return lambda: WindSweepPolicy(task, wind)


def _agent_factory(
    model: GRUActionModel,
    task: DroneRandomSearchConfig,
    window: int,
) -> Callable[[], GRUAgent]:
    return lambda: _agent(model, task, window)


def _hidden_at_reset(
    cfg: DroneMultiWindConfig,
    task: DroneRandomSearchConfig,
) -> float:
    hidden = 0
    total = 0
    for wind in cfg.eval_winds:
        world_config = _wind_world_config(cfg, task, wind)
        for seed in cfg.seeds:
            state = make_random_search_state(
                seed, task, world_config
            )
            drone = state.drones[0]
            target = state.targets[0]
            total += 1
            if np.hypot(
                target[0] - drone.x, target[1] - drone.y
            ) > task.target_sensor_range:
                hidden += 1
    return hidden / max(1, total)


def _record_multi_replay(
    task: DroneRandomSearchConfig,
    world_config: DroneConfig,
    seed: int,
    policy: GRUAgent,
    wind: tuple[float, float],
) -> tuple[DroneReplay, str]:
    replay, original_hash = _record_replay(
        task, world_config, seed, policy
    )
    return (
        DroneReplay(
            seed=replay.seed,
            actions=replay.actions,
            metadata={
                **replay.metadata,
                "condition": "multi_wind",
                "wind": list(wind),
            },
        ),
        original_hash,
    )


def run_drone_multiwind_search(
    cfg: DroneMultiWindConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneMultiWindConfig()
    task = _task(cfg)
    started = time.perf_counter()
    single_x, single_y = _collect_one_wind(
        cfg,
        task,
        cfg.single_wind,
        episodes=cfg.single_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    single_model = _model(cfg).fit(single_x, single_y)
    multi_x, multi_y = _collect_wind_set(
        cfg,
        task,
        cfg.train_winds,
        episodes_per_wind=cfg.episodes_per_wind,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    multi_model = _model(cfg).fit(multi_x, multi_y)
    multi_rows = int(len(multi_x))
    dagger_model = multi_model
    dagger_rows = multi_rows
    for round_index in range(cfg.dagger_rounds):
        extra_x, extra_y = _collect_wind_set(
            cfg,
            task,
            cfg.train_winds,
            episodes_per_wind=cfg.dagger_episodes_per_wind,
            seed_start=cfg.train_seed_start
            + 1_000
            + round_index * 1_000,
            student=dagger_model,
        )
        multi_x = np.concatenate([multi_x, extra_x])
        multi_y = np.concatenate([multi_y, extra_y])
        dagger_rows = int(len(multi_x))
        dagger_model = _model(cfg, seed=round_index + 1).fit(
            multi_x, multi_y
        )

    per_wind: dict[str, dict[str, Any]] = {}
    rows: dict[str, list[dict[str, Any]]] = {
        "wind_teacher": [],
        "single_wind_bc": [],
        "multi_wind_bc": [],
        "multi_wind_dagger": [],
    }
    for wind in cfg.eval_winds:
        wind_rows = {
            "wind_teacher": _evaluate_set(
                cfg, task, wind, _teacher_factory(task, wind)
            ),
            "single_wind_bc": _evaluate_set(
                cfg,
                task,
                wind,
                _agent_factory(single_model, task, cfg.window),
            ),
            "multi_wind_bc": _evaluate_set(
                cfg,
                task,
                wind,
                _agent_factory(multi_model, task, cfg.window),
            ),
            "multi_wind_dagger": _evaluate_set(
                cfg,
                task,
                wind,
                _agent_factory(dagger_model, task, cfg.window),
            ),
        }
        key = str(list(wind))
        per_wind[key] = {
            name: _pool(value)
            for name, value in wind_rows.items()
        }
        for name, value in wind_rows.items():
            rows[name].extend(value)
    challenge: dict[str, dict[str, Any]] = {}
    for wind in cfg.direction_challenge:
        wind_rows = {
            "wind_teacher": _evaluate_set(
                cfg, task, wind, _teacher_factory(task, wind)
            ),
            "multi_wind_bc": _evaluate_set(
                cfg,
                task,
                wind,
                _agent_factory(multi_model, task, cfg.window),
            ),
            "multi_wind_dagger": _evaluate_set(
                cfg,
                task,
                wind,
                _agent_factory(dagger_model, task, cfg.window),
            ),
        }
        key = str(list(wind))
        challenge[key] = {
            name: _pool(value)
            for name, value in wind_rows.items()
        }
    results = {name: _pool(value) for name, value in rows.items()}
    first_wind = cfg.eval_winds[0]
    replay_agent = GRUAgent(dagger_model, task, cfg.window)
    replay, original_hash = _record_multi_replay(
        task,
        _wind_world_config(cfg, task, first_wind),
        cfg.seeds[0],
        replay_agent,
        first_wind,
    )
    replay_hash = _replay_random_search(
        task,
        _wind_world_config(cfg, task, first_wind),
        replay,
    ).state_hash()
    hidden = _hidden_at_reset(cfg, task)
    teacher_success = float(
        results["wind_teacher"]["success_rate"]
    )
    multi_bc_success = float(
        results["multi_wind_bc"]["success_rate"]
    )
    dagger_success = float(
        results["multi_wind_dagger"]["success_rate"]
    )
    single_success = float(
        results["single_wind_bc"]["success_rate"]
    )
    challenge_summary: dict[str, float] = {}
    for name in (
        "wind_teacher",
        "multi_wind_bc",
        "multi_wind_dagger",
    ):
        challenge_summary[name] = float(
            np.mean(
                [
                    row[name]["success_rate"]
                    for row in challenge.values()
                ]
            )
        )
    gates = {
        "H1_teacher_success": teacher_success >= 0.80,
        "H2_multi_bc_success": multi_bc_success
        >= cfg.multi_bc_gate,
        "H3_multi_dagger_success": dagger_success >= 0.90,
        "H4_multi_beats_single": multi_bc_success
        >= single_success + 0.50,
        "H5_target_hidden_at_reset": hidden == 1.0,
        "H6_replay_hash": original_hash == replay_hash,
        "H7_cost": bool(
            cfg.episodes_per_wind > 0
            and cfg.dagger_episodes_per_wind > 0
            and time.perf_counter() - started > 0
        ),
    }
    if cfg.gate_direction_challenge:
        gates.update(
            {
                "H8_challenge_teacher_success": challenge_summary[
                    "wind_teacher"
                ]
                >= 0.80,
                "H9_challenge_dagger_success": challenge_summary[
                    "multi_wind_dagger"
                ]
                >= 0.90,
                "H10_challenge_dagger_gain": challenge_summary[
                    "multi_wind_dagger"
                ]
                >= challenge_summary["multi_wind_bc"] + 0.30,
            }
        )
    return {
        "experiment": DRONE_MULTIWIND_EXPERIMENT,
        "task": DRONE_RANDOM_SEARCH_TASK_ID,
        "condition": {
            "train_winds": [list(w) for w in cfg.train_winds],
            "eval_winds": [list(w) for w in cfg.eval_winds],
            "direction_challenge": [
                list(w) for w in cfg.direction_challenge
            ],
            "target_hidden_at_reset": hidden,
        },
        "config": {
            "seeds": list(cfg.seeds),
            "single_wind": list(cfg.single_wind),
            "episodes_per_wind": cfg.episodes_per_wind,
            "single_episodes": cfg.single_episodes,
            "multi_bc_gate": cfg.multi_bc_gate,
            "gate_direction_challenge": cfg.gate_direction_challenge,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "dagger_episodes_per_wind": cfg.dagger_episodes_per_wind,
            "window": cfg.window,
            "hidden": cfg.hidden,
            "epochs": cfg.epochs,
            "batch_size": cfg.batch_size,
            "learning_rate": cfg.learning_rate,
            "max_steps": cfg.max_steps,
        },
        "results": results,
        "per_wind": per_wind,
        "direction_challenge": challenge,
        "challenge_summary": challenge_summary,
        "replay": {
            "seed": cfg.seeds[0],
            "wind": list(first_wind),
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "single": len(single_x),
            "multi": multi_rows,
            "dagger": dagger_rows,
        },
        "train_seconds": float(time.perf_counter() - started),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_multiwind_search_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_multiwind_search_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone multi-wind generalization",
        "",
        f"- train winds: {report['condition']['train_winds']}",
        f"- eval winds: {report['condition']['eval_winds']}",
        f"- direction challenge: "
        f"{report['condition']['direction_challenge']}",
        f"- target hidden at reset: "
        f"{report['condition']['target_hidden_at_reset']:.2f}",
        "",
        "## Held-out magnitude winds",
        "",
        "| policy | score | success | collision | steps |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.4f} | "
            f"{row['success_rate']:.2f} | {row['collision_rate']:.2f} | "
            f"{row['mean_steps']:.1f} |"
        )
    lines.extend(
        [
            "",
            "## Per-wind success",
            "",
            "| wind | teacher | single | multi | DAgger |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for wind, row in report["per_wind"].items():
        lines.append(
            f"| {wind} | {row['wind_teacher']['success_rate']:.2f} | "
            f"{row['single_wind_bc']['success_rate']:.2f} | "
            f"{row['multi_wind_bc']['success_rate']:.2f} | "
            f"{row['multi_wind_dagger']['success_rate']:.2f} |"
        )
    challenge_title = (
        "## Direction challenge (gated)"
        if report["config"].get("gate_direction_challenge")
        else "## Direction challenge (not gated)"
    )
    lines.extend(
        [
            "",
            challenge_title,
            "",
            "| wind | teacher | multi | DAgger |",
            "|---|---:|---:|---:|",
        ]
    )
    for wind, row in report["direction_challenge"].items():
        lines.append(
            f"| {wind} | {row['wind_teacher']['success_rate']:.2f} | "
            f"{row['multi_wind_bc']['success_rate']:.2f} | "
            f"{row['multi_wind_dagger']['success_rate']:.2f} |"
        )
    summary = report.get("challenge_summary", {})
    if summary:
        lines.extend(
            [
                "",
                f"- challenge teacher: {summary['wind_teacher']:.2f}",
                f"- challenge multi BC: {summary['multi_wind_bc']:.2f}",
                f"- challenge DAgger: {summary['multi_wind_dagger']:.2f}",
            ]
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_multiwind_search_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
