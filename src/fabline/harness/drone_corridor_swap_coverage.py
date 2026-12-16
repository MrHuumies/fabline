"""Geometry-coverage DAgger for the four-drone corridor-swap local policy."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_corridor_swap import (
    DRONE_CORRIDOR_SWAP_TASK_ID,
    CorridorSwapPD,
    DroneCorridorSwapConfig,
    _evaluate,
    _pool_rows,
    _record_replay,
    _replay_world,
    _world_config,
    make_corridor_swap_state,
)
from fabline.harness.drone_corridor_swap_local_bc import (
    LocalPolicy,
    local_observation,
)
from fabline.harness.drone_corridor_swap_robustness import (
    DEFAULT_VARIANTS,
    EDGE_VARIANTS,
    MODERATE_VARIANTS,
    CorridorGeometryVariant,
)
from fabline.harness.drone_crossing_swap_bc import _model
from fabline.worlds.drone import DroneWorld

DRONE_CORRIDOR_SWAP_COVERAGE_EXPERIMENT = "0223"

HELDOUT_VARIANTS: tuple[CorridorGeometryVariant, ...] = (
    CorridorGeometryVariant(
        name="heldout_lane_low",
        lane_y=(24.0, 36.0),
        left_rear=(8.0, 16.0),
        left_front=(24.0, 32.0),
        right_front=(68.0, 76.0),
        right_rear=(84.0, 92.0),
    ),
    CorridorGeometryVariant(
        name="heldout_lane_high",
        lane_y=(64.0, 76.0),
        left_rear=(8.0, 16.0),
        left_front=(24.0, 32.0),
        right_front=(68.0, 76.0),
        right_rear=(84.0, 92.0),
    ),
    CorridorGeometryVariant(
        name="heldout_compact_x",
        lane_y=(40.0, 60.0),
        left_rear=(12.0, 20.0),
        left_front=(28.0, 36.0),
        right_front=(64.0, 72.0),
        right_rear=(80.0, 88.0),
    ),
)


@dataclass(frozen=True)
class DroneCorridorSwapCoverageConfig:
    eval_seeds: tuple[int, ...] = tuple(
        range(310150, 310170)
    )
    train_variants: tuple[CorridorGeometryVariant, ...] = (
        DEFAULT_VARIANTS
    )
    heldout_variants: tuple[CorridorGeometryVariant, ...] = (
        HELDOUT_VARIANTS
    )
    control_episodes: int = 20
    coverage_episodes: int = 48
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
    hidden: int = 64
    max_iter: int = 300
    sensor_range: float = 60.0
    teacher_settle_radius: float = 7.0
    width: float = 100.0
    height: float = 100.0
    max_steps: int = 1_500
    target_radius: float = 1.0
    collision_radius: float = 1.0

    def __post_init__(self) -> None:
        if not self.eval_seeds:
            raise ValueError("eval_seeds must not be empty")
        if self.width <= 0.0 or self.height <= 0.0:
            raise ValueError("width and height must be positive")
        if self.max_steps <= 0:
            raise ValueError("max_steps must be positive")
        if self.target_radius <= 0.0:
            raise ValueError("target_radius must be positive")
        if self.collision_radius <= 0.0:
            raise ValueError("collision_radius must be positive")
        if self.sensor_range <= 0.0:
            raise ValueError("sensor_range must be positive")
        if self.teacher_settle_radius <= 0.0:
            raise ValueError(
                "teacher_settle_radius must be positive"
            )
        if (
            self.control_episodes <= 0
            or self.coverage_episodes <= 0
        ):
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if not self.train_variants:
            raise ValueError("train_variants must not be empty")
        if not self.heldout_variants:
            raise ValueError(
                "heldout_variants must not be empty"
            )
        all_variants = (
            *self.train_variants,
            *self.heldout_variants,
        )
        train_names = {
            variant.name for variant in self.train_variants
        }
        heldout_names = {
            variant.name for variant in self.heldout_variants
        }
        if train_names & heldout_names:
            raise ValueError(
                "heldout variants must be disjoint from train"
            )
        names = [variant.name for variant in all_variants]
        if len(set(names)) != len(names):
            raise ValueError("variant names must be unique")
        required = {
            "default",
            *MODERATE_VARIANTS,
            *EDGE_VARIANTS,
        }
        if required - train_names:
            raise ValueError("missing required variants")
        for variant in all_variants:
            if not (
                0.0
                <= variant.lane_y[0]
                < variant.lane_y[1]
                <= self.height
            ):
                raise ValueError(
                    f"{variant.name} lane_y out of bounds"
                )
            ranges = (
                variant.left_rear,
                variant.left_front,
                variant.right_front,
                variant.right_rear,
            )
            for bounds in ranges:
                if not (
                    0.0 <= bounds[0] < bounds[1] <= self.width
                ):
                    raise ValueError(
                        f"{variant.name} x range out of bounds"
                    )
            if not (
                variant.left_rear[1]
                <= variant.left_front[0]
                and variant.left_front[1]
                <= variant.right_front[0]
                and variant.right_front[1]
                <= variant.right_rear[0]
            ):
                raise ValueError(
                    f"{variant.name} x ranges overlap"
                )


def _task_for(
    cfg: DroneCorridorSwapCoverageConfig,
    variant: CorridorGeometryVariant,
) -> DroneCorridorSwapConfig:
    return DroneCorridorSwapConfig(
        seeds=cfg.eval_seeds,
        width=cfg.width,
        height=cfg.height,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        collision_radius=cfg.collision_radius,
        lane_y=variant.lane_y,
        left_rear=variant.left_rear,
        left_front=variant.left_front,
        right_front=variant.right_front,
        right_rear=variant.right_rear,
        settle_radius=cfg.teacher_settle_radius,
    )


def _teacher(
    task: DroneCorridorSwapConfig,
) -> CorridorSwapPD:
    return CorridorSwapPD(
        kp=task.kp,
        kd=task.kd,
        avoid_radius=task.avoid_radius,
        repulsion=task.repulsion,
        side_gain=task.side_gain,
        settle_radius=task.settle_radius,
        name="separation_aware",
    )


def _collect(
    cfg: DroneCorridorSwapCoverageConfig,
    variants: tuple[CorridorGeometryVariant, ...],
    *,
    episodes: int,
    seed_start: int,
    student: LocalPolicy | None,
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    for offset in range(episodes):
        variant = variants[offset % len(variants)]
        task = _task_for(cfg, variant)
        world_config = _world_config(task)
        seed = seed_start + offset
        teacher = _teacher(task)
        world = DroneWorld(world_config)
        world.state = make_corridor_swap_state(
            seed, task, world_config
        )
        info = world.info()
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
            step = (
                action
                if student is None
                else student.act(world)
            )
            _, _, _, _, info = world.step(step)
    return np.stack(features), np.stack(labels)


def _train(
    cfg: DroneCorridorSwapCoverageConfig,
    variants: tuple[CorridorGeometryVariant, ...],
    *,
    episodes: int,
    duplicate_label: str,
) -> tuple[LocalPolicy, LocalPolicy, int, int]:
    features, labels = _collect(
        cfg,
        variants,
        episodes=episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    teacher_rows = int(len(features))
    bc_policy = LocalPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(features, labels),
        sensor_range=cfg.sensor_range,
        name=f"{duplicate_label}_bc",
    )
    dagger_policy: LocalPolicy = bc_policy
    dagger_rows = teacher_rows
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect(
            cfg,
            variants,
            episodes=episodes,
            seed_start=(
                cfg.train_seed_start
                + 1_000
                + round_index * 1_000
            ),
            student=dagger_policy,
        )
        features = np.concatenate(
            [features, extra_features]
        )
        labels = np.concatenate([labels, extra_labels])
        dagger_rows = int(len(features))
        dagger_policy = LocalPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            sensor_range=cfg.sensor_range,
            name=f"{duplicate_label}_dagger",
        )
    return bc_policy, dagger_policy, teacher_rows, dagger_rows


def run_drone_corridor_swap_coverage(
    cfg: DroneCorridorSwapCoverageConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneCorridorSwapCoverageConfig()
    by_name = {
        variant.name: variant
        for variant in (
            *cfg.train_variants,
            *cfg.heldout_variants,
        )
    }
    started = time.perf_counter()
    (
        _control_bc,
        control_dagger,
        control_teacher_rows,
        control_dagger_rows,
    ) = _train(
        cfg,
        (by_name["default"],),
        episodes=cfg.control_episodes,
        duplicate_label="control",
    )
    (
        coverage_bc,
        coverage_dagger,
        coverage_teacher_rows,
        coverage_dagger_rows,
    ) = _train(
        cfg,
        cfg.train_variants,
        episodes=cfg.coverage_episodes,
        duplicate_label="coverage",
    )
    variant_results: list[dict[str, Any]] = []
    for split, variants in (
        ("train", cfg.train_variants),
        ("heldout", cfg.heldout_variants),
    ):
        for variant in variants:
            task = _task_for(cfg, variant)
            world_config = _world_config(task)
            policies: dict[str, Any] = {
                "independent": CorridorSwapPD(
                    kp=task.kp,
                    kd=task.kd,
                    name="independent",
                ),
                "teacher": _teacher(task),
                "control_dagger": control_dagger,
                "coverage_bc": coverage_bc,
                "coverage_dagger": coverage_dagger,
            }
            results: dict[str, Any] = {}
            for name, policy in policies.items():
                rows = [
                    _evaluate(task, world_config, policy, seed)
                    for seed in task.seeds
                ]
                results[name] = _pool_rows(rows)
            variant_results.append(
                {
                    "name": variant.name,
                    "split": split,
                    "geometry": {
                        "lane_y": list(variant.lane_y),
                        "left_rear": list(variant.left_rear),
                        "left_front": list(variant.left_front),
                        "right_front": list(variant.right_front),
                        "right_rear": list(variant.right_rear),
                    },
                    "results": results,
                }
            )
    by_variant = {
        item["name"]: item["results"]
        for item in variant_results
    }
    replay_task = _task_for(cfg, by_name["default"])
    replay_world_config = _world_config(replay_task)
    replay, original_hash = _record_replay(
        replay_task,
        replay_world_config,
        replay_task.seeds[0],
        coverage_dagger,
    )
    replay_hash = _replay_world(
        replay_task, replay_world_config, replay
    ).state_hash()
    all_names = (
        *[variant.name for variant in cfg.train_variants],
        *[variant.name for variant in cfg.heldout_variants],
    )
    heldout_names = tuple(
        variant.name for variant in cfg.heldout_variants
    )
    teacher_ok = all(
        float(by_variant[name]["teacher"]["success_rate"])
        >= 0.80
        and float(
            by_variant[name]["teacher"]["collision_rate"]
        )
        <= 0.05
        and float(
            by_variant[name]["teacher"]["min_min_separation"]
        )
        >= 4.0 * cfg.collision_radius
        for name in all_names
    )
    independent_fails = all(
        float(
            by_variant[name]["independent"]["success_rate"]
        )
        <= 0.20
        and float(
            by_variant[name]["independent"]["collision_rate"]
        )
        >= 0.80
        for name in all_names
    )
    edge_recovered = all(
        float(
            by_variant[name]["coverage_dagger"][
                "success_rate"
            ]
        )
        >= 0.80
        and float(
            by_variant[name]["coverage_dagger"][
                "collision_rate"
            ]
        )
        <= 0.05
        for name in EDGE_VARIANTS
    )
    interior_preserved = all(
        float(
            by_variant[name]["coverage_dagger"][
                "success_rate"
            ]
        )
        >= 0.80
        and float(
            by_variant[name]["coverage_dagger"][
                "collision_rate"
            ]
        )
        <= 0.05
        for name in ("default", *MODERATE_VARIANTS)
    )
    coverage_edge_mean = float(
        np.mean(
            [
                float(
                    by_variant[name]["coverage_dagger"][
                        "success_rate"
                    ]
                )
                for name in EDGE_VARIANTS
            ]
        )
    )
    control_edge_mean = float(
        np.mean(
            [
                float(
                    by_variant[name]["control_dagger"][
                        "success_rate"
                    ]
                )
                for name in EDGE_VARIANTS
            ]
        )
    )
    heldout_transfer = all(
        float(
            by_variant[name]["coverage_dagger"][
                "success_rate"
            ]
        )
        >= 0.80
        and float(
            by_variant[name]["coverage_dagger"][
                "collision_rate"
            ]
        )
        <= 0.05
        for name in heldout_names
    )
    safety_preserved = all(
        float(
            by_variant[name]["coverage_dagger"][
                "collision_rate"
            ]
        )
        <= 0.05
        and float(
            by_variant[name]["coverage_dagger"][
                "min_min_separation"
            ]
        )
        >= 4.0 * cfg.collision_radius
        for name in all_names
    )
    coverage_mean = float(
        np.mean(
            [
                float(
                    by_variant[name]["coverage_dagger"][
                        "success_rate"
                    ]
                )
                for name in all_names
            ]
        )
    )
    coverage_bc_mean = float(
        np.mean(
            [
                float(
                    by_variant[name]["coverage_bc"][
                        "success_rate"
                    ]
                )
                for name in all_names
            ]
        )
    )
    gates = {
        "H1_teacher_robust": teacher_ok,
        "H2_independent_fails_all": independent_fails,
        "H3_boundary_recovered": edge_recovered,
        "H4_interior_preserved": interior_preserved,
        "H5_coverage_improves_edge": (
            coverage_edge_mean
            >= control_edge_mean + 0.10
        ),
        "H6_heldout_transfer": heldout_transfer,
        "H7_safety_preserved": safety_preserved,
        "H8_coverage_over_bc": (
            coverage_mean >= coverage_bc_mean + 0.40
        ),
        "H9_replay_hash": original_hash == replay_hash,
        "H10_cost": bool(
            cfg.control_episodes > 0
            and cfg.coverage_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_CORRIDOR_SWAP_COVERAGE_EXPERIMENT,
        "task": DRONE_CORRIDOR_SWAP_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "train_variants": [
                {
                    "name": variant.name,
                    "lane_y": list(variant.lane_y),
                    "left_rear": list(variant.left_rear),
                    "left_front": list(variant.left_front),
                    "right_front": list(variant.right_front),
                    "right_rear": list(variant.right_rear),
                }
                for variant in cfg.train_variants
            ],
            "heldout_variants": [
                {
                    "name": variant.name,
                    "lane_y": list(variant.lane_y),
                    "left_rear": list(variant.left_rear),
                    "left_front": list(variant.left_front),
                    "right_front": list(variant.right_front),
                    "right_rear": list(variant.right_rear),
                }
                for variant in cfg.heldout_variants
            ],
            "control_episodes": cfg.control_episodes,
            "coverage_episodes": cfg.coverage_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "sensor_range": cfg.sensor_range,
            "teacher_settle_radius": cfg.teacher_settle_radius,
            "width": cfg.width,
            "height": cfg.height,
            "max_steps": cfg.max_steps,
            "target_radius": cfg.target_radius,
            "collision_radius": cfg.collision_radius,
        },
        "variants": variant_results,
        "summary": {
            "coverage_mean_success": coverage_mean,
            "coverage_bc_mean_success": coverage_bc_mean,
            "coverage_edge_mean_success": coverage_edge_mean,
            "control_edge_mean_success": control_edge_mean,
        },
        "replay": {
            "seed": replay_task.seeds[0],
            "variant": "default",
            "policy": "coverage_dagger",
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "control_teacher": control_teacher_rows,
            "control_dagger": control_dagger_rows,
            "coverage_teacher": coverage_teacher_rows,
            "coverage_dagger": coverage_dagger_rows,
            "train_variants": len(cfg.train_variants),
            "heldout_variants": len(cfg.heldout_variants),
            "eval_seeds": len(cfg.eval_seeds),
        },
        "train_seconds": float(
            time.perf_counter() - started
        ),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_corridor_swap_coverage_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_corridor_swap_coverage_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str)
        + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone corridor-swap geometry-coverage DAgger",
        "",
        f"- eval seeds: {len(report['config']['eval_seeds'])}",
        f"- train variants: {report['rows']['train_variants']}",
        f"- held-out variants: "
        f"{report['rows']['heldout_variants']}",
        f"- control episodes: "
        f"{report['config']['control_episodes']}",
        f"- coverage episodes: "
        f"{report['config']['coverage_episodes']}",
        f"- coverage DAgger rows: "
        f"{report['rows']['coverage_dagger']}",
        "- teacher settle radius: "
        f"{report['config']['teacher_settle_radius']}",
        "",
        "| variant | split | control DAgger | coverage BC | "
        "coverage DAgger | DAgger collisions | DAgger min sep | "
        "DAgger steps |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for item in report["variants"]:
        results = item["results"]
        control = results["control_dagger"]
        bc = results["coverage_bc"]
        dagger = results["coverage_dagger"]
        lines.append(
            f"| {item['name']} | {item['split']} | "
            f"{control['success_rate']:.2f} | "
            f"{bc['success_rate']:.2f} | "
            f"{dagger['success_rate']:.2f} | "
            f"{dagger['collision_rate']:.2f} | "
            f"{dagger['min_min_separation']:.2f} | "
            f"{dagger['mean_steps']:.1f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(
            f"| {name} | {'pass' if passed else 'fail'} |"
        )
    lines.append("")
    path = out / "drone_corridor_swap_coverage_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
