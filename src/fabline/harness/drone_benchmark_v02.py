"""Draft `drone-v0.2` benchmark runner and expected-summary checks."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness import (
    drone_corridor_swap as corridor_task,
)
from fabline.harness import (
    drone_corridor_swap_local_bc as corridor_local,
)
from fabline.harness import (
    drone_formation_convoy as formation_task,
)
from fabline.harness import (
    drone_formation_convoy_local_bc as formation_local,
)
from fabline.harness import (
    drone_moving_formation as moving_task,
)
from fabline.harness import (
    drone_moving_formation_local_bc as moving_local,
)
from fabline.harness.drone_benchmark import (
    EXPECTED_TOLERANCE,
    write_expected_summary,
)
from fabline.harness.drone_corridor_swap import CorridorSwapPD
from fabline.harness.drone_crossing_swap_bc import _model
from fabline.harness.drone_waypoint import (
    HoverPolicy,
    RandomPolicy,
)

BENCHMARK_ID = "drone-v0.2"
BENCHMARK_VERSION = "0.2.0"
BENCHMARK_DATE = "2026-12-25"
BENCHMARK_STATUS = "frozen"
DRONE_WORLD_VERSION = "0.1.0"
BENCHMARK_PLAN = "drone-multiagent-v0.2"

TASK_VERSIONS = {
    "corridor-swap": "0.1.3",
    "formation-convoy": "0.1.6",
    "moving-formation": "0.1.0",
}

METRIC_KEYS = (
    "mean_score",
    "success_rate",
    "world_success_rate",
    "collision_rate",
    "violation_rate",
    "formation_violation_rate",
    "corridor_violation_rate",
    "mean_steps",
    "mean_final_distance",
    "mean_min_separation",
    "min_min_separation",
    "mean_max_formation_radius",
    "peak_formation_radius",
)


@dataclass(frozen=True)
class DroneV02Config:
    train_seed_start: int = 320_000
    train_seed_range: tuple[int, int] = (320_000, 324_000)
    val_seed_range: tuple[int, int] = (326_000, 326_010)
    test_seed_range: tuple[int, int] = (328_000, 328_010)
    hidden: int = 64
    max_iter: int = 300
    sensor_range: float = 60.0
    corridor_train_episodes: int = 20
    corridor_dagger_rounds: int = 2
    corridor_dagger_episodes: int = 20
    corridor_teacher_settle_radius: float = 7.0
    formation_train_episodes: int = 20
    formation_dagger_rounds: int = 2
    formation_dagger_episodes: int = 20
    moving_train_episodes: int = 20
    moving_dagger_rounds: int = 2
    moving_dagger_episodes: int = 20

    def __post_init__(self) -> None:
        for name, value in (
            (
                "corridor_train_episodes",
                self.corridor_train_episodes,
            ),
            (
                "corridor_dagger_episodes",
                self.corridor_dagger_episodes,
            ),
            (
                "formation_train_episodes",
                self.formation_train_episodes,
            ),
            (
                "formation_dagger_episodes",
                self.formation_dagger_episodes,
            ),
            (
                "moving_train_episodes",
                self.moving_train_episodes,
            ),
            (
                "moving_dagger_episodes",
                self.moving_dagger_episodes,
            ),
            ("hidden", self.hidden),
            ("max_iter", self.max_iter),
        ):
            if value <= 0:
                raise ValueError(
                    f"{name} must be positive"
                )
        for name, rounds in (
            (
                "corridor_dagger_rounds",
                self.corridor_dagger_rounds,
            ),
            (
                "formation_dagger_rounds",
                self.formation_dagger_rounds,
            ),
            (
                "moving_dagger_rounds",
                self.moving_dagger_rounds,
            ),
        ):
            if rounds < 0:
                raise ValueError(
                    f"{name} must be non-negative"
                )
        if self.sensor_range <= 0.0:
            raise ValueError(
                "sensor_range must be positive"
            )
        if self.corridor_teacher_settle_radius <= 0.0:
            raise ValueError(
                "corridor_teacher_settle_radius must be positive"
            )
        ranges = (
            ("train_seed_range", self.train_seed_range),
            ("val_seed_range", self.val_seed_range),
            ("test_seed_range", self.test_seed_range),
        )
        for name, bounds in ranges:
            if bounds[0] >= bounds[1]:
                raise ValueError(
                    f"{name} must be a non-empty ordered range"
                )
        for first in range(len(ranges)):
            for second in range(first + 1, len(ranges)):
                a = ranges[first][1]
                b = ranges[second][1]
                if max(a[0], b[0]) < min(a[1], b[1]):
                    raise ValueError(
                        f"{ranges[first][0]} and "
                        f"{ranges[second][0]} overlap"
                    )


def _seed_budget(
    start: int,
    teacher_episodes: int,
    dagger_rounds: int,
    dagger_episodes: int,
) -> tuple[list[int], list[int]]:
    teacher = list(
        range(start, start + teacher_episodes)
    )
    dagger: list[int] = []
    for round_index in range(dagger_rounds):
        offset = start + 1_000 * (round_index + 1)
        dagger.extend(
            range(offset, offset + dagger_episodes)
        )
    return teacher, dagger


def split_manifest(
    cfg: DroneV02Config | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneV02Config()
    val_seeds = list(
        range(cfg.val_seed_range[0], cfg.val_seed_range[1])
    )
    test_seeds = list(
        range(cfg.test_seed_range[0], cfg.test_seed_range[1])
    )
    train_teacher: dict[str, list[int]] = {}
    train_dagger: dict[str, list[int]] = {}
    for name, args in (
        (
            "corridor-swap",
            (
                cfg.corridor_train_episodes,
                cfg.corridor_dagger_rounds,
                cfg.corridor_dagger_episodes,
            ),
        ),
        (
            "formation-convoy",
            (
                cfg.formation_train_episodes,
                cfg.formation_dagger_rounds,
                cfg.formation_dagger_episodes,
            ),
        ),
        (
            "moving-formation",
            (
                cfg.moving_train_episodes,
                cfg.moving_dagger_rounds,
                cfg.moving_dagger_episodes,
            ),
        ),
    ):
        teacher, dagger = _seed_budget(
            cfg.train_seed_start, *args
        )
        train_teacher[name] = teacher
        train_dagger[name] = dagger
    train_used = sorted(
        {
            seed
            for values in (
                list(train_teacher.values())
                + list(train_dagger.values())
            )
            for seed in values
        }
    )
    lower, upper = cfg.train_seed_range
    outside = [
        seed
        for seed in train_used
        if not lower <= seed < upper
    ]
    if outside:
        raise ValueError(
            "training seeds outside train_seed_range: "
            f"{outside[:5]}"
        )
    overlap = (
        set(train_used) & set(val_seeds)
        or set(train_used) & set(test_seeds)
        or set(val_seeds) & set(test_seeds)
    )
    if overlap:
        raise ValueError(
            "train/val/test seed splits overlap"
        )
    payload: dict[str, Any] = {
        "train_range": [lower, upper],
        "val_seeds": val_seeds,
        "test_seeds": test_seeds,
        "train_teacher_seeds": train_teacher,
        "train_dagger_seeds": train_dagger,
    }
    digest = hashlib.sha256(
        json.dumps(
            payload,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
    ).hexdigest()
    payload["digest"] = digest
    return payload


def _compact_row(
    pooled: dict[str, Any],
) -> dict[str, float]:
    return {
        key: float(pooled[key])
        for key in METRIC_KEYS
        if key in pooled
    }


def _replay_record(
    seed: int,
    policy: str,
    actions: int,
    original_hash: str,
    replay_hash: str,
) -> dict[str, Any]:
    return {
        "seed": seed,
        "policy": policy,
        "actions": actions,
        "original_hash": original_hash,
        "state_hash": replay_hash,
        "exact": original_hash == replay_hash,
    }


def _run_corridor_swap(
    cfg: DroneV02Config,
    test_seeds: list[int],
) -> dict[str, Any]:
    local_cfg = (
        corridor_local.DroneCorridorSwapLocalBCConfig(
            train_episodes=cfg.corridor_train_episodes,
            train_seed_start=cfg.train_seed_start,
            dagger_rounds=cfg.corridor_dagger_rounds,
            dagger_episodes=cfg.corridor_dagger_episodes,
            hidden=cfg.hidden,
            max_iter=cfg.max_iter,
            eval_seeds=tuple(test_seeds),
            sensor_range=cfg.sensor_range,
            teacher_settle_radius=(
                cfg.corridor_teacher_settle_radius
            ),
        )
    )
    task = corridor_task.DroneCorridorSwapConfig(
        seeds=tuple(test_seeds),
        settle_radius=cfg.corridor_teacher_settle_radius,
    )
    world_config = corridor_task._world_config(task)
    features, labels = corridor_local._collect(
        local_cfg,
        task,
        world_config,
        episodes=cfg.corridor_train_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    teacher_rows = int(len(features))
    bc_policy = corridor_local.LocalPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(
            features, labels
        ),
        sensor_range=cfg.sensor_range,
        name="local_bc",
    )
    dagger_policy = bc_policy
    for round_index in range(
        cfg.corridor_dagger_rounds
    ):
        extra_x, extra_y = corridor_local._collect(
            local_cfg,
            task,
            world_config,
            episodes=cfg.corridor_dagger_episodes,
            seed_start=(
                cfg.train_seed_start
                + 1_000
                + round_index * 1_000
            ),
            student=dagger_policy,
        )
        features = np.concatenate([features, extra_x])
        labels = np.concatenate([labels, extra_y])
        dagger_policy = corridor_local.LocalPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            sensor_range=cfg.sensor_range,
            name="local_dagger",
        )
    dagger_rows = int(len(features))
    teacher = corridor_local._teacher(task)
    policies: dict[str, Any] = {
        "independent": CorridorSwapPD(
            kp=task.kp,
            kd=task.kd,
            name="independent",
        ),
        "teacher": teacher,
        "hover": HoverPolicy(),
        "random": None,
        "local_bc": bc_policy,
        "local_dagger": dagger_policy,
    }
    rows: dict[str, list[dict[str, Any]]] = {
        name: [] for name in policies
    }
    for seed in test_seeds:
        for name, policy in policies.items():
            active = (
                RandomPolicy(seed)
                if name == "random"
                else policy
            )
            rows[name].append(
                corridor_task._evaluate(
                    task, world_config, active, seed
                )
            )
    results = {
        name: _compact_row(
            corridor_task._pool_rows(values)
        )
        for name, values in rows.items()
    }
    replay, original_hash = corridor_task._record_replay(
        task,
        world_config,
        test_seeds[0],
        dagger_policy,
    )
    replay_hash = corridor_task._replay_world(
        task, world_config, replay
    ).state_hash()
    return {
        "task": corridor_task.DRONE_CORRIDOR_SWAP_TASK_ID,
        "version": TASK_VERSIONS["corridor-swap"],
        "test": results,
        "replay": _replay_record(
            test_seeds[0],
            "local_dagger",
            len(replay.actions),
            original_hash,
            replay_hash,
        ),
        "data": {
            "teacher_rows": teacher_rows,
            "dagger_rows": dagger_rows,
        },
    }


def _run_formation_convoy(
    cfg: DroneV02Config,
    test_seeds: list[int],
) -> dict[str, Any]:
    local_cfg = (
        formation_local.DroneFormationConvoyLocalBCConfig(
            train_episodes=cfg.formation_train_episodes,
            train_seed_start=cfg.train_seed_start,
            dagger_rounds=cfg.formation_dagger_rounds,
            dagger_episodes=cfg.formation_dagger_episodes,
            hidden=cfg.hidden,
            max_iter=cfg.max_iter,
            eval_seeds=tuple(test_seeds),
            sensor_range=cfg.sensor_range,
        )
    )
    task = local_cfg.task_config(
        seeds=tuple(test_seeds)
    )
    world_config = formation_task._world_config(task)
    features, labels = formation_local._collect(
        local_cfg,
        task,
        world_config,
        episodes=cfg.formation_train_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
        feature_mode="local",
    )
    teacher_rows = int(len(features))
    bc_policy = formation_local.FormationLocalPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(
            features, labels
        ),
        sensor_range=cfg.sensor_range,
        feature_mode="local",
        name="local_bc",
    )
    dagger_policy = bc_policy
    for round_index in range(
        cfg.formation_dagger_rounds
    ):
        extra_x, extra_y = formation_local._collect(
            local_cfg,
            task,
            world_config,
            episodes=cfg.formation_dagger_episodes,
            seed_start=(
                cfg.train_seed_start
                + 1_000
                + round_index * 1_000
            ),
            student=dagger_policy,
            feature_mode="local",
        )
        features = np.concatenate([features, extra_x])
        labels = np.concatenate([labels, extra_y])
        dagger_policy = formation_local.FormationLocalPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            sensor_range=cfg.sensor_range,
            feature_mode="local",
            name="local_dagger",
        )
    dagger_rows = int(len(features))
    teacher = formation_local._teacher(task)
    policies: dict[str, Any] = {
        "independent": CorridorSwapPD(
            kp=task.kp,
            kd=task.kd,
            name="independent",
        ),
        "separation_aware": CorridorSwapPD(
            kp=task.kp,
            kd=task.kd,
            avoid_radius=task.avoid_radius,
            repulsion=task.repulsion,
            side_gain=task.side_gain,
            settle_radius=task.settle_radius,
            name="separation_aware",
        ),
        "teacher": teacher,
        "hover": HoverPolicy(),
        "random": None,
        "local_bc": bc_policy,
        "local_dagger": dagger_policy,
    }
    rows: dict[str, list[dict[str, Any]]] = {
        name: [] for name in policies
    }
    for seed in test_seeds:
        for name, policy in policies.items():
            active = (
                RandomPolicy(seed)
                if name == "random"
                else policy
            )
            rows[name].append(
                formation_task._evaluate(
                    task, world_config, active, seed
                )
            )
    results = {
        name: _compact_row(
            formation_task._pool_rows(values)
        )
        for name, values in rows.items()
    }
    replay, original_hash = formation_task._record_replay(
        task,
        world_config,
        test_seeds[0],
        dagger_policy,
    )
    replay_hash = formation_task._replay_world(
        task, world_config, replay
    ).state_hash()
    return {
        "task": formation_task.DRONE_FORMATION_CONVOY_TASK_ID,
        "version": TASK_VERSIONS["formation-convoy"],
        "test": results,
        "replay": _replay_record(
            test_seeds[0],
            "local_dagger",
            len(replay.actions),
            original_hash,
            replay_hash,
        ),
        "data": {
            "teacher_rows": teacher_rows,
            "dagger_rows": dagger_rows,
        },
    }


def _run_moving_formation(
    cfg: DroneV02Config,
    test_seeds: list[int],
) -> dict[str, Any]:
    local_cfg = (
        moving_local.DroneMovingFormationLocalBCConfig(
            train_episodes=cfg.moving_train_episodes,
            train_seed_start=cfg.train_seed_start,
            dagger_rounds=cfg.moving_dagger_rounds,
            dagger_episodes=cfg.moving_dagger_episodes,
            hidden=cfg.hidden,
            max_iter=cfg.max_iter,
            eval_seeds=tuple(test_seeds),
            sensor_range=cfg.sensor_range,
        )
    )
    task = local_cfg.task_config(
        seeds=tuple(test_seeds)
    )
    world_config = moving_task._world_config(task)
    features, labels = moving_local._collect(
        local_cfg,
        task,
        world_config,
        episodes=cfg.moving_train_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
        feature_mode="local",
    )
    teacher_rows = int(len(features))
    bc_policy = formation_local.FormationLocalPolicy(
        _model(cfg.hidden, cfg.max_iter).fit(
            features, labels
        ),
        sensor_range=cfg.sensor_range,
        feature_mode="local",
        name="local_bc",
    )
    dagger_policy = bc_policy
    for round_index in range(cfg.moving_dagger_rounds):
        extra_x, extra_y = moving_local._collect(
            local_cfg,
            task,
            world_config,
            episodes=cfg.moving_dagger_episodes,
            seed_start=(
                cfg.train_seed_start
                + 1_000
                + round_index * 1_000
            ),
            student=dagger_policy,
            feature_mode="local",
        )
        features = np.concatenate([features, extra_x])
        labels = np.concatenate([labels, extra_y])
        dagger_policy = formation_local.FormationLocalPolicy(
            _model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            sensor_range=cfg.sensor_range,
            feature_mode="local",
            name="local_dagger",
        )
    dagger_rows = int(len(features))
    teacher = moving_local._teacher(task)
    policies: dict[str, Any] = {
        "independent": CorridorSwapPD(
            kp=task.kp,
            kd=task.kd,
            name="independent",
        ),
        "separation_aware": CorridorSwapPD(
            kp=task.kp,
            kd=task.kd,
            avoid_radius=task.avoid_radius,
            repulsion=task.repulsion,
            side_gain=task.side_gain,
            settle_radius=task.settle_radius,
            name="separation_aware",
        ),
        "teacher": teacher,
        "hover": HoverPolicy(),
        "random": None,
        "local_bc": bc_policy,
        "local_dagger": dagger_policy,
    }
    rows: dict[str, list[dict[str, Any]]] = {
        name: [] for name in policies
    }
    for seed in test_seeds:
        for name, policy in policies.items():
            active = (
                RandomPolicy(seed)
                if name == "random"
                else policy
            )
            rows[name].append(
                moving_task._evaluate(
                    task, world_config, active, seed
                )
            )
    results = {
        name: _compact_row(
            formation_task._pool_rows(values)
        )
        for name, values in rows.items()
    }
    replay, original_hash = moving_task._record_replay(
        task,
        world_config,
        test_seeds[0],
        dagger_policy,
    )
    replay_hash = moving_task._replay_world(
        task, world_config, replay
    ).state_hash()
    return {
        "task": moving_task.DRONE_MOVING_FORMATION_TASK_ID,
        "version": TASK_VERSIONS["moving-formation"],
        "test": results,
        "replay": _replay_record(
            test_seeds[0],
            "local_dagger",
            len(replay.actions),
            original_hash,
            replay_hash,
        ),
        "data": {
            "teacher_rows": teacher_rows,
            "dagger_rows": dagger_rows,
        },
    }


def _benchmark_gates(
    tasks: dict[str, dict[str, Any]],
    splits: dict[str, Any],
) -> dict[str, bool]:
    corridor = tasks["corridor-swap"]["test"]
    formation = tasks["formation-convoy"]["test"]
    moving = tasks["moving-formation"]["test"]
    replay_exact = all(
        bool(block["replay"]["exact"])
        for block in tasks.values()
    )
    split_ok = (
        len(str(splits.get("digest", ""))) == 64
        and bool(splits.get("train_range"))
        and bool(splits.get("val_seeds"))
        and bool(splits.get("test_seeds"))
    )
    trivial_floors_fail = all(
        float(block["test"][floor]["success_rate"])
        <= 0.20
        for block in tasks.values()
        for floor in ("hover", "random")
    )
    return {
        "H1_corridor_teacher": (
            float(corridor["teacher"]["success_rate"])
            >= 0.80
            and float(corridor["teacher"]["collision_rate"])
            <= 0.05
            and float(
                corridor["teacher"]["min_min_separation"]
            )
            >= 4.0
        ),
        "H2_corridor_collision_active": (
            float(corridor["independent"]["success_rate"])
            <= 0.20
            and float(
                corridor["independent"]["collision_rate"]
            )
            >= 0.80
        ),
        "H3_formation_teacher": (
            float(formation["teacher"]["success_rate"])
            >= 0.80
            and float(
                formation["teacher"][
                    "world_success_rate"
                ]
            )
            >= 0.80
            and float(
                formation["teacher"]["collision_rate"]
            )
            <= 0.05
            and float(
                formation["teacher"][
                    "formation_violation_rate"
                ]
            )
            <= 0.05
            and float(
                formation["teacher"][
                    "corridor_violation_rate"
                ]
            )
            <= 0.05
            and float(
                formation["teacher"]["min_min_separation"]
            )
            >= 4.0
        ),
        "H4_formation_avoidance_fails": (
            float(
                formation["independent"]["success_rate"]
            )
            <= 0.20
            and float(
                formation["independent"]["collision_rate"]
            )
            >= 0.80
            and float(
                formation["separation_aware"][
                    "success_rate"
                ]
            )
            <= 0.20
            and float(
                formation["separation_aware"][
                    "violation_rate"
                ]
            )
            >= 0.80
        ),
        "H5_moving_teacher": (
            float(moving["teacher"]["success_rate"])
            >= 0.80
            and float(
                moving["teacher"]["world_success_rate"]
            )
            >= 0.80
            and float(moving["teacher"]["collision_rate"])
            <= 0.05
            and float(
                moving["teacher"][
                    "formation_violation_rate"
                ]
            )
            <= 0.05
            and float(
                moving["teacher"]["corridor_violation_rate"]
            )
            <= 0.05
            and float(
                moving["teacher"]["min_min_separation"]
            )
            >= 4.0
        ),
        "H6_moving_avoidance_fails": (
            float(moving["independent"]["success_rate"])
            <= 0.20
            and float(
                moving["independent"]["collision_rate"]
            )
            >= 0.80
            and float(
                moving["separation_aware"]["success_rate"]
            )
            <= 0.20
            and float(
                moving["separation_aware"]["violation_rate"]
            )
            >= 0.80
        ),
        "H7_trivial_floors_fail": trivial_floors_fail,
        "H8_replay_exact": replay_exact,
        "H9_splits_valid": split_ok,
    }


def run_drone_v02(
    out_dir: str | Path,
    config: DroneV02Config | None = None,
) -> dict[str, Any]:
    cfg = config or DroneV02Config()
    splits = split_manifest(cfg)
    test_seeds = list(splits["test_seeds"])
    tasks = {
        "corridor-swap": _run_corridor_swap(
            cfg, test_seeds
        ),
        "formation-convoy": _run_formation_convoy(
            cfg, test_seeds
        ),
        "moving-formation": _run_moving_formation(
            cfg, test_seeds
        ),
    }
    gates = _benchmark_gates(tasks, splits)
    report: dict[str, Any] = {
        "benchmark": BENCHMARK_ID,
        "status": BENCHMARK_STATUS,
        "version": BENCHMARK_VERSION,
        "date": BENCHMARK_DATE,
        "world": "drone",
        "world_version": DRONE_WORLD_VERSION,
        "plan": BENCHMARK_PLAN,
        "config": asdict(cfg),
        "splits": splits,
        "tasks": tasks,
        "gates": gates,
        "gates_passed": all(gates.values()),
    }
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "config.json").write_text(
        json.dumps(
            {
                "benchmark": BENCHMARK_ID,
                "version": BENCHMARK_VERSION,
                "status": BENCHMARK_STATUS,
                "config": asdict(cfg),
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    (out / "splits.json").write_text(
        json.dumps(splits, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (out / "drone_v02_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return report


def build_drone_v02_expected_summary(
    report: dict[str, Any],
) -> dict[str, Any]:
    splits = report["splits"]
    tasks: dict[str, Any] = {}
    for name, block in report["tasks"].items():
        tasks[name] = {
            "task": block["task"],
            "version": block["version"],
            "test": block["test"],
            "replay": block["replay"],
            "data": block["data"],
        }
    return {
        "benchmark": report["benchmark"],
        "status": report["status"],
        "version": report["version"],
        "date": report["date"],
        "world": report["world"],
        "world_version": report["world_version"],
        "plan": report["plan"],
        "tolerance": EXPECTED_TOLERANCE,
        "config": json.loads(
            json.dumps(report["config"])
        ),
        "splits": {
            "train_range": splits["train_range"],
            "val_seeds": splits["val_seeds"],
            "test_seeds": splits["test_seeds"],
            "digest": splits["digest"],
        },
        "tasks": tasks,
        "gates": report["gates"],
    }


def compare_drone_v02_expected_summary(
    expected: dict[str, Any],
    actual: dict[str, Any],
) -> list[str]:
    from fabline.harness.drone_benchmark import (
        compare_drone_expected_summary,
    )

    return compare_drone_expected_summary(
        expected, actual
    )


def _format_policy_cell(
    row: dict[str, float],
) -> str:
    extras: list[str] = []
    if "violation_rate" in row:
        extras.append(
            f"viol={row['violation_rate']:.2f}"
        )
    if "formation_violation_rate" in row:
        extras.append(
            "form_viol="
            f"{row['formation_violation_rate']:.2f}"
        )
    if "corridor_violation_rate" in row:
        extras.append(
            "corr_viol="
            f"{row['corridor_violation_rate']:.2f}"
        )
    if "mean_min_separation" in row:
        extras.append(
            f"minsep={row['mean_min_separation']:.2f}"
        )
    if "peak_formation_radius" in row:
        extras.append(
            "peak_form="
            f"{row['peak_formation_radius']:.2f}"
        )
    return ", ".join(extras)


def write_drone_v02_report(
    out_dir: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    status = str(report.get("status", BENCHMARK_STATUS))
    lines = [
        f"# Drone benchmark report — drone-v0.2 ({status})",
        "",
        f"- **Status:** {status}",
        f"- **World:** drone {report['world_version']}",
        f"- **Split digest:** `{report['splits']['digest']}`",
        f"- **Gates passed:** "
        f"{bool(report.get('gates_passed', all(report['gates'].values())))}",
        "",
    ]
    for name, block in report["tasks"].items():
        lines.extend(
            [
                f"## {name} — `{block['task']}` v{block['version']}",
                "",
                "### test",
                "",
                "| method | score | success | collision | steps | final dist | notes |",
                "|---|---:|---:|---:|---:|---:|---|",
            ]
        )
        for method, row in block["test"].items():
            lines.append(
                f"| {method} | "
                f"{row['mean_score']:.4f} | "
                f"{row['success_rate']:.2f} | "
                f"{row['collision_rate']:.2f} | "
                f"{row['mean_steps']:.1f} | "
                f"{row['mean_final_distance']:.2f} | "
                f"{_format_policy_cell(row)} |"
            )
        lines.append("")
        replay = block["replay"]
        lines.extend(
            [
                f"- Replay: seed {replay['seed']}, "
                f"{replay['actions']} actions, exact={replay['exact']}",
                f"- State hash: `{replay['state_hash']}`",
                "",
            ]
        )
    lines.extend(
        ["## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(
            f"| {name} | {'pass' if passed else 'fail'} |"
        )
    lines.append("")
    path = out / "report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


# Re-export the generic expected-summary writer for package callers.
__all__ = [
    "BENCHMARK_DATE",
    "BENCHMARK_ID",
    "BENCHMARK_PLAN",
    "BENCHMARK_STATUS",
    "BENCHMARK_VERSION",
    "DroneV02Config",
    "TASK_VERSIONS",
    "build_drone_v02_expected_summary",
    "compare_drone_v02_expected_summary",
    "run_drone_v02",
    "split_manifest",
    "write_drone_v02_report",
    "write_expected_summary",
]
