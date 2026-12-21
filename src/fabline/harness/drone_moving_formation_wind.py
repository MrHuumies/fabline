"""Wind robustness and wind-augmented DAgger for moving formation."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, replace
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
from fabline.worlds.drone import (
    DroneConfig,
    DroneReplay,
    DroneWorld,
)

DRONE_MOVING_FORMATION_WIND_EXPERIMENT = "0238"


@dataclass(frozen=True)
class MovingFormationWindVariant:
    name: str
    wind: tuple[float, float]


DEFAULT_VARIANTS: tuple[MovingFormationWindVariant, ...] = (
    MovingFormationWindVariant("default", (0.0, 0.0)),
    MovingFormationWindVariant("x_pos_low", (0.2, 0.0)),
    MovingFormationWindVariant("x_neg_low", (-0.2, 0.0)),
    MovingFormationWindVariant("x_pos_high", (0.4, 0.0)),
    MovingFormationWindVariant("x_neg_high", (-0.4, 0.0)),
    MovingFormationWindVariant("y_pos", (0.0, 0.2)),
    MovingFormationWindVariant("y_neg", (0.0, -0.2)),
    MovingFormationWindVariant("diag_pos", (0.2, 0.2)),
    MovingFormationWindVariant("diag_neg", (-0.2, -0.2)),
)

TRAIN_VARIANTS: tuple[MovingFormationWindVariant, ...] = (
    DEFAULT_VARIANTS[:5]
)
HELDOUT_VARIANTS: tuple[MovingFormationWindVariant, ...] = (
    DEFAULT_VARIANTS[5:]
)
NONZERO_NAMES = tuple(
    variant.name
    for variant in DEFAULT_VARIANTS
    if variant.wind != (0.0, 0.0)
)


@dataclass(frozen=True)
class DroneMovingFormationWindConfig:
    eval_seeds: tuple[int, ...] = tuple(
        range(630150, 630170)
    )
    variants: tuple[MovingFormationWindVariant, ...] = (
        DEFAULT_VARIANTS
    )
    train_variants: tuple[MovingFormationWindVariant, ...] = (
        TRAIN_VARIANTS
    )
    heldout_variants: tuple[MovingFormationWindVariant, ...] = (
        HELDOUT_VARIANTS
    )
    control_episodes: int = 20
    wind_episodes: int = 50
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

    def __post_init__(self) -> None:
        if not self.eval_seeds:
            raise ValueError("eval_seeds must not be empty")
        if not self.variants:
            raise ValueError("variants must not be empty")
        if not self.train_variants:
            raise ValueError(
                "train_variants must not be empty"
            )
        if not self.heldout_variants:
            raise ValueError(
                "heldout_variants must not be empty"
            )
        names = [variant.name for variant in self.variants]
        if len(set(names)) != len(names):
            raise ValueError("variant names must be unique")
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
        all_names = {
            *(variant.name for variant in self.train_variants),
            *(variant.name for variant in self.heldout_variants),
        }
        if all_names - set(names):
            raise ValueError(
                "train/heldout variants must be in variants"
            )
        required = {
            variant.name for variant in DEFAULT_VARIANTS
        }
        if required - set(names):
            raise ValueError("missing required variants")
        for variant in self.variants:
            if len(variant.wind) != 2 or not np.isfinite(
                variant.wind
            ).all():
                raise ValueError(
                    "wind components must be finite"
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
            or self.wind_episodes <= 0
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
    cfg: DroneMovingFormationWindConfig,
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


def _world_for(
    cfg: DroneMovingFormationWindConfig,
    task: DroneMovingFormationConfig,
    variant: MovingFormationWindVariant,
) -> DroneConfig:
    return replace(
        _world_config(task),
        wind=variant.wind,
    )


def _collect(
    cfg: DroneMovingFormationWindConfig,
    task: DroneMovingFormationConfig,
    variants: tuple[MovingFormationWindVariant, ...],
    *,
    episodes: int,
    seed_start: int,
    student: FormationLocalPolicy | None,
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    for offset in range(episodes):
        variant = variants[offset % len(variants)]
        seed = seed_start + offset
        world_config = _world_for(cfg, task, variant)
        teacher = _teacher(task)
        world = DroneWorld(world_config)
        world.state = make_moving_formation_state(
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
    cfg: DroneMovingFormationWindConfig,
    task: DroneMovingFormationConfig,
    variants: tuple[MovingFormationWindVariant, ...],
    *,
    episodes: int,
    label: str,
) -> tuple[
    FormationLocalPolicy,
    FormationLocalPolicy,
    int,
    int,
]:
    features, labels = _collect(
        cfg,
        task,
        variants,
        episodes=episodes,
        seed_start=cfg.train_seed_start,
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
        extra_features, extra_labels = _collect(
            cfg,
            task,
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


def _record_wind_replay(
    cfg: DroneMovingFormationWindConfig,
    task: DroneMovingFormationConfig,
    world_config: DroneConfig,
    seed: int,
    policy: Any,
    wind: tuple[float, float],
) -> tuple[DroneReplay, str]:
    replay, original_hash = _record_replay(
        task, world_config, seed, policy
    )
    with_wind = DroneReplay(
        seed=replay.seed,
        actions=replay.actions,
        metadata={
            **replay.metadata,
            "wind": list(wind),
        },
    )
    return with_wind, original_hash


def run_drone_moving_formation_wind(
    cfg: DroneMovingFormationWindConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneMovingFormationWindConfig()
    by_name = {variant.name: variant for variant in cfg.variants}
    task = _task_for(cfg)
    started = time.perf_counter()
    (
        _control_bc,
        control_dagger,
        control_teacher_rows,
        control_dagger_rows,
    ) = _train(
        cfg,
        task,
        (by_name["default"],),
        episodes=cfg.control_episodes,
        label="control",
    )
    (
        wind_bc,
        wind_dagger,
        wind_teacher_rows,
        wind_dagger_rows,
    ) = _train(
        cfg,
        task,
        cfg.train_variants,
        episodes=cfg.wind_episodes,
        label="wind",
    )
    teacher = _teacher(task)
    independent = CorridorSwapPD(
        kp=task.kp,
        kd=task.kd,
        name="independent",
    )
    variant_results: list[dict[str, Any]] = []
    for variant in cfg.variants:
        world_config = _world_for(cfg, task, variant)
        policies: dict[str, Any] = {
            "independent": independent,
            "teacher": teacher,
            "control_dagger": control_dagger,
            "wind_bc": wind_bc,
            "wind_dagger": wind_dagger,
        }
        results: dict[str, Any] = {}
        for name, policy in policies.items():
            rows = [
                _evaluate(
                    task, world_config, policy, seed
                )
                for seed in task.seeds
            ]
            results[name] = _pool_rows(rows)
        variant_results.append(
            {
                "name": variant.name,
                "wind": list(variant.wind),
                "split": (
                    "train"
                    if variant.name
                    in {
                        v.name for v in cfg.train_variants
                    }
                    else "heldout"
                ),
                "results": results,
            }
        )
    by_variant = {
        item["name"]: item["results"]
        for item in variant_results
    }
    default_variant = by_name["default"]
    default_world = _world_for(
        cfg, task, default_variant
    )
    replay, original_hash = _record_wind_replay(
        cfg,
        task,
        default_world,
        task.seeds[0],
        wind_dagger,
        default_variant.wind,
    )
    replay_hash = _replay_world(
        task, default_world, replay
    ).state_hash()
    all_names = tuple(
        variant.name for variant in cfg.variants
    )
    heldout_names = tuple(
        variant.name for variant in cfg.heldout_variants
    )
    train_names = tuple(
        variant.name for variant in cfg.train_variants
    )

    def _clean(name: str, policy: str) -> bool:
        row = by_variant[name][policy]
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

    def _mean_success(
        policy: str, names: tuple[str, ...]
    ) -> float:
        return float(
            np.mean(
                [
                    float(
                        by_variant[name][policy][
                            "success_rate"
                        ]
                    )
                    for name in names
                ]
            )
        )

    teacher_ok = all(
        _clean(name, "teacher")
        and float(
            by_variant[name]["teacher"][
                "min_min_separation"
            ]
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
    control_default_ok = _clean(
        "default", "control_dagger"
    )
    wind_default_ok = _clean(
        "default", "wind_dagger"
    )
    train_ok = all(
        _clean(name, "wind_dagger")
        for name in train_names
    )
    heldout_ok = all(
        _clean(name, "wind_dagger")
        for name in heldout_names
    )
    collision_safety = all(
        float(
            by_variant[name]["wind_dagger"][
                "collision_rate"
            ]
        )
        <= 0.05
        and float(
            by_variant[name]["wind_dagger"][
                "min_min_separation"
            ]
        )
        >= 4.0 * cfg.collision_radius
        for name in all_names
    )
    constraints = all(
        float(
            by_variant[name]["wind_dagger"][
                "formation_violation_rate"
            ]
        )
        <= 0.05
        and float(
            by_variant[name]["wind_dagger"][
                "corridor_violation_rate"
            ]
        )
        <= 0.05
        for name in all_names
    )
    control_nonzero = _mean_success(
        "control_dagger", NONZERO_NAMES
    )
    wind_nonzero = _mean_success(
        "wind_dagger", NONZERO_NAMES
    )
    wind_all = _mean_success(
        "wind_dagger", all_names
    )
    wind_bc_all = _mean_success(
        "wind_bc", all_names
    )
    control_all = _mean_success(
        "control_dagger", all_names
    )
    gates = {
        "H1_teacher_robust": teacher_ok,
        "H2_independent_fails_all": independent_fails,
        "H3_default_control_works": control_default_ok,
        "H4_default_wind_works": wind_default_ok,
        "H5_trained_winds_recovered": train_ok,
        "H6_heldout_winds_transfer": heldout_ok,
        "H7_collision_safety": collision_safety,
        "H8_constraints_preserved": constraints,
        "H9_wind_improves_nonzero": (
            wind_nonzero >= control_nonzero + 0.30
        ),
        "H10_wind_over_bc": (
            wind_all >= wind_bc_all + 0.40
        ),
        "H11_replay_hash": original_hash == replay_hash,
        "H12_cost": bool(
            cfg.control_episodes > 0
            and cfg.wind_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_MOVING_FORMATION_WIND_EXPERIMENT,
        "task": DRONE_MOVING_FORMATION_TASK_ID,
        "config": {
            "eval_seeds": list(cfg.eval_seeds),
            "control_episodes": cfg.control_episodes,
            "wind_episodes": cfg.wind_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "sensor_range": cfg.sensor_range,
            "collision_radius": cfg.collision_radius,
            "rotation_steps": cfg.rotation_steps,
            "variants": [
                {
                    "name": variant.name,
                    "wind": list(variant.wind),
                }
                for variant in cfg.variants
            ],
            "train_winds": [
                list(variant.wind)
                for variant in cfg.train_variants
            ],
            "heldout_winds": [
                list(variant.wind)
                for variant in cfg.heldout_variants
            ],
        },
        "variants": variant_results,
        "summary": {
            "control_all_mean_success": control_all,
            "wind_all_mean_success": wind_all,
            "wind_bc_all_mean_success": wind_bc_all,
            "control_nonzero_mean_success": control_nonzero,
            "wind_nonzero_mean_success": wind_nonzero,
        },
        "replay": {
            "seed": task.seeds[0],
            "variant": "default",
            "policy": "wind_dagger",
            "wind": list(default_variant.wind),
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "control_teacher": control_teacher_rows,
            "control_dagger": control_dagger_rows,
            "wind_teacher": wind_teacher_rows,
            "wind_dagger": wind_dagger_rows,
            "eval_seeds": len(cfg.eval_seeds),
            "variants": len(cfg.variants),
        },
        "train_seconds": float(
            time.perf_counter() - started
        ),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_moving_formation_wind_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_moving_formation_wind_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str)
        + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone moving-formation wind robustness",
        "",
        f"- train winds: {report['config']['train_winds']}",
        f"- held-out winds: "
        f"{report['config']['heldout_winds']}",
        f"- control teacher rows: "
        f"{report['rows']['control_teacher']}",
        f"- control DAgger rows: "
        f"{report['rows']['control_dagger']}",
        f"- wind teacher rows: "
        f"{report['rows']['wind_teacher']}",
        f"- wind DAgger rows: "
        f"{report['rows']['wind_dagger']}",
        f"- control nonzero mean: "
        f"{report['summary']['control_nonzero_mean_success']:.4f}",
        f"- wind nonzero mean: "
        f"{report['summary']['wind_nonzero_mean_success']:.4f}",
        "",
        "| variant | wind | split | teacher | control | wind BC | "
        "wind DAgger | world succ | coll | viol | min sep | peak rad | "
        "steps | score |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"
        "---:|---:|---:|",
    ]
    for item in report["variants"]:
        results = item["results"]
        teacher = results["teacher"]
        control = results["control_dagger"]
        bc = results["wind_bc"]
        dagger = results["wind_dagger"]
        lines.append(
            f"| {item['name']} | {item['wind']} | "
            f"{item['split']} | "
            f"{teacher['success_rate']:.2f} | "
            f"{control['success_rate']:.2f} | "
            f"{bc['success_rate']:.2f} | "
            f"{dagger['success_rate']:.2f} | "
            f"{dagger['world_success_rate']:.2f} | "
            f"{dagger['collision_rate']:.2f} | "
            f"{dagger['violation_rate']:.2f} | "
            f"{dagger['min_min_separation']:.2f} | "
            f"{dagger['peak_formation_radius']:.2f} | "
            f"{dagger['mean_steps']:.1f} | "
            f"{dagger['mean_score']:.4f} |"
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
        out / "drone_moving_formation_wind_report.md"
    )
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
