"""Draft `drone-v0.1` benchmark runner and expected-summary checks."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness import drone_collision_swap as collision_task
from fabline.harness import drone_crossing_swap as crossing_task
from fabline.harness import (
    drone_crossing_swap_local_bc as crossing_local_bc,
)
from fabline.harness import drone_gap as gap_task
from fabline.harness import drone_gap_bc as gap_bc
from fabline.harness import (
    drone_noisy_partial_report as noisy_task,
)
from fabline.harness import (
    drone_noisy_partial_report_bc as noisy_bc,
)
from fabline.harness import drone_random_search as random_task
from fabline.harness import (
    drone_random_search_bc as random_bc,
)
from fabline.harness.drone_block import _pool
from fabline.harness.drone_crossing_swap_bc import (
    _model as crossing_model,
)
from fabline.harness.drone_partial_report import (
    _hidden_at_reset as partial_hidden_at_reset,
)
from fabline.harness.drone_partial_report import (
    _replay_world as partial_replay_world,
)
from fabline.harness.drone_report import (
    _world_config as report_world_config,
)
from fabline.harness.drone_waypoint import (
    HoverPolicy,
    PDPolicy,
    RandomPolicy,
)

BENCHMARK_ID = "drone-v0.1"
BENCHMARK_VERSION = "0.1.0"
BENCHMARK_DATE = "2026-12-16"
BENCHMARK_STATUS = "draft"
DRONE_WORLD_VERSION = "0.1.0"
BENCHMARK_PLAN = "drone-control-v0.1"
EXPECTED_TOLERANCE = {"rtol": 0.03, "atol": 0.02}

TASK_VERSIONS = {
    "gap-waypoint": "0.1.0",
    "random-search": "0.1.0",
    "noisy-partial-report": "0.1.0",
    "collision-swap": "0.1.1",
}

METRIC_KEYS = (
    "mean_score",
    "success_rate",
    "world_success_rate",
    "collision_rate",
    "violation_rate",
    "mean_steps",
    "mean_final_distance",
    "mean_min_separation",
    "min_min_separation",
    "report_count",
)


@dataclass(frozen=True)
class DroneV01Config:
    train_seed_start: int = 300_000
    train_seed_range: tuple[int, int] = (300_000, 304_000)
    val_seed_range: tuple[int, int] = (310_000, 310_010)
    test_seed_range: tuple[int, int] = (311_000, 311_010)
    hidden: int = 64
    max_iter: int = 300
    gap_train_episodes: int = 5
    gap_dagger_rounds: int = 2
    gap_dagger_episodes: int = 5
    random_train_episodes: int = 20
    random_dagger_rounds: int = 1
    random_dagger_episodes: int = 10
    noisy_train_episodes: int = 5
    noisy_dagger_rounds: int = 1
    noisy_dagger_episodes: int = 5
    collision_train_episodes: int = 20
    collision_dagger_rounds: int = 2
    collision_dagger_episodes: int = 20

    def __post_init__(self) -> None:
        for name, value in (
            ("gap_train_episodes", self.gap_train_episodes),
            ("gap_dagger_episodes", self.gap_dagger_episodes),
            ("random_train_episodes", self.random_train_episodes),
            ("random_dagger_episodes", self.random_dagger_episodes),
            ("noisy_train_episodes", self.noisy_train_episodes),
            ("noisy_dagger_episodes", self.noisy_dagger_episodes),
            ("collision_train_episodes", self.collision_train_episodes),
            ("collision_dagger_episodes", self.collision_dagger_episodes),
            ("hidden", self.hidden),
            ("max_iter", self.max_iter),
        ):
            if value <= 0:
                raise ValueError(f"{name} must be positive")
        for name, rounds in (
            ("gap_dagger_rounds", self.gap_dagger_rounds),
            ("random_dagger_rounds", self.random_dagger_rounds),
            ("noisy_dagger_rounds", self.noisy_dagger_rounds),
            ("collision_dagger_rounds", self.collision_dagger_rounds),
        ):
            if rounds < 0:
                raise ValueError(f"{name} must be non-negative")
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
    cfg: DroneV01Config | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneV01Config()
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
            "gap-waypoint",
            (
                cfg.gap_train_episodes,
                cfg.gap_dagger_rounds,
                cfg.gap_dagger_episodes,
            ),
        ),
        (
            "random-search",
            (
                cfg.random_train_episodes,
                cfg.random_dagger_rounds,
                cfg.random_dagger_episodes,
            ),
        ),
        (
            "noisy-partial-report",
            (
                cfg.noisy_train_episodes,
                cfg.noisy_dagger_rounds,
                cfg.noisy_dagger_episodes,
            ),
        ),
        (
            "collision-swap",
            (
                cfg.collision_train_episodes,
                cfg.collision_dagger_rounds,
                cfg.collision_dagger_episodes,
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


def _compact_row(pooled: dict[str, Any]) -> dict[str, float]:
    return {
        key: float(pooled[key])
        for key in METRIC_KEYS
        if key in pooled
    }


def _compact_rows(
    rows: dict[str, list[dict[str, Any]]],
) -> dict[str, dict[str, float]]:
    return {
        name: _compact_row(_pool(values))
        for name, values in rows.items()
    }


def _evaluate_policy_matrix(
    seeds: tuple[int, ...] | list[int],
    policies: dict[str, Any],
    evaluate: Callable[[Any, int], dict[str, Any]],
    *,
    random_factory: Callable[[int], Any],
) -> dict[str, dict[str, float]]:
    rows: dict[str, list[dict[str, Any]]] = {
        name: [] for name in policies
    }
    for seed in seeds:
        for name, policy in policies.items():
            active = (
                random_factory(seed)
                if name == "random"
                else policy
            )
            rows[name].append(evaluate(active, seed))
    return _compact_rows(rows)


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


def _run_gap(
    cfg: DroneV01Config,
    test_seeds: list[int],
) -> dict[str, Any]:
    task = gap_task.DroneGapConfig(
        seeds=tuple(test_seeds)
    )
    world = gap_task._world_config(task)
    features, labels = gap_bc._collect(
        task,
        world,
        episodes=cfg.gap_train_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    teacher_rows = int(len(features))
    bc_policy = gap_bc.DroneGapBCPolicy(
        gap_bc._model(cfg.hidden, cfg.max_iter).fit(
            features, labels
        ),
        rays=task.rays,
        sensor_range=task.sensor_range,
    )
    dagger_policy = bc_policy
    for round_index in range(cfg.gap_dagger_rounds):
        extra_x, extra_y = gap_bc._collect(
            task,
            world,
            episodes=cfg.gap_dagger_episodes,
            seed_start=(
                cfg.train_seed_start
                + 1_000
                + round_index * 1_000
            ),
            student=dagger_policy,
        )
        features = np.concatenate([features, extra_x])
        labels = np.concatenate([labels, extra_y])
        dagger_policy = gap_bc.DroneGapBCPolicy(
            gap_bc._model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            rays=task.rays,
            sensor_range=task.sensor_range,
        )
    dagger_rows = int(len(features))
    policies: dict[str, Any] = {
        "hover": HoverPolicy(),
        "random": None,
        "pd": PDPolicy(),
        "local_potential": gap_bc._teacher(task),
        "bc": bc_policy,
        "dagger": dagger_policy,
    }

    def evaluate(policy: Any, seed: int) -> dict[str, Any]:
        return gap_task._evaluate(task, world, policy, seed)

    results = _evaluate_policy_matrix(
        test_seeds,
        policies,
        evaluate,
        random_factory=RandomPolicy,
    )
    replay, original_hash = gap_task._record_replay(
        task, world, test_seeds[0], dagger_policy
    )
    replay_hash = gap_task._replay_world(
        task, world, replay
    ).state_hash()
    return {
        "task": gap_task.DRONE_GAP_TASK_ID,
        "version": TASK_VERSIONS["gap-waypoint"],
        "test": results,
        "replay": _replay_record(
            test_seeds[0],
            "dagger",
            len(replay.actions),
            original_hash,
            replay_hash,
        ),
        "data": {
            "teacher_rows": teacher_rows,
            "dagger_rows": dagger_rows,
        },
    }


def _run_random_search(
    cfg: DroneV01Config,
    test_seeds: list[int],
) -> dict[str, Any]:
    task = random_task.DroneRandomSearchConfig(
        seeds=tuple(test_seeds)
    )
    world = gap_task._world_config(task)
    features, labels = random_bc._collect(
        task,
        world,
        episodes=cfg.random_train_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    teacher_rows = int(len(features))
    bc_policy = random_bc.DroneRandomSearchBCPolicy(
        random_bc._model(cfg.hidden, cfg.max_iter).fit(
            features, labels
        ),
        task=task,
    )
    dagger_policy = bc_policy
    for round_index in range(
        cfg.random_dagger_rounds
    ):
        extra_x, extra_y = random_bc._collect(
            task,
            world,
            episodes=cfg.random_dagger_episodes,
            seed_start=(
                cfg.train_seed_start
                + 1_000
                + round_index * 1_000
            ),
            student=dagger_policy,
        )
        features = np.concatenate([features, extra_x])
        labels = np.concatenate([labels, extra_y])
        dagger_policy = random_bc.DroneRandomSearchBCPolicy(
            random_bc._model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            task=task,
        )
    dagger_rows = int(len(features))
    policies: dict[str, Any] = {
        "hover": HoverPolicy(),
        "random": None,
        "pd_privileged": PDPolicy(),
        "sweep": None,
        "bc": bc_policy,
        "dagger": dagger_policy,
    }

    rows: dict[str, list[dict[str, Any]]] = {
        name: [] for name in policies
    }
    for seed in test_seeds:
        for name in policies:
            active: Any
            if name == "sweep":
                active = random_task._policy(task)
            elif name == "random":
                active = RandomPolicy(seed)
            else:
                active = policies[name]
            rows[name].append(
                random_task._evaluate(
                    task, world, active, seed
                )
            )
    results = _compact_rows(rows)
    hidden = random_task._target_hidden_at_reset(
        random_task.DroneRandomSearchConfig(
            seeds=tuple(test_seeds)
        ),
        world,
    )
    replay, original_hash = random_task._record_replay(
        task, world, test_seeds[0], dagger_policy
    )
    replay_hash = random_task._replay_random_search(
        task, world, replay
    ).state_hash()
    return {
        "task": random_task.DRONE_RANDOM_SEARCH_TASK_ID,
        "version": TASK_VERSIONS["random-search"],
        "test": results,
        "target_hidden_at_reset": hidden,
        "replay": _replay_record(
            test_seeds[0],
            "dagger",
            len(replay.actions),
            original_hash,
            replay_hash,
        ),
        "data": {
            "teacher_rows": teacher_rows,
            "dagger_rows": dagger_rows,
        },
    }


def _run_noisy_report(
    cfg: DroneV01Config,
    test_seeds: list[int],
) -> dict[str, Any]:
    task = noisy_task.DroneNoisyPartialReportConfig(
        seeds=tuple(test_seeds)
    )
    world = report_world_config(task)
    features, labels = noisy_bc._collect(
        task,
        world,
        episodes=cfg.noisy_train_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    teacher_rows = int(len(features))
    bc_policy = noisy_bc.NoisyPartialReportReceiverPolicy(
        noisy_bc._model(cfg.hidden, cfg.max_iter).fit(
            features, labels
        )
    )
    dagger_policy = bc_policy
    for round_index in range(
        cfg.noisy_dagger_rounds
    ):
        extra_x, extra_y = noisy_bc._collect(
            task,
            world,
            episodes=cfg.noisy_dagger_episodes,
            seed_start=(
                cfg.train_seed_start
                + 1_000
                + round_index * 1_000
            ),
            student=dagger_policy,
        )
        features = np.concatenate([features, extra_x])
        labels = np.concatenate([labels, extra_y])
        dagger_policy = (
            noisy_bc.NoisyPartialReportReceiverPolicy(
                noisy_bc._model(
                    cfg.hidden, cfg.max_iter
                ).fit(features, labels)
            )
        )
    dagger_rows = int(len(features))
    scripted = (
        ("hover", "hover", False),
        ("random", "random", False),
        ("band_noisy", "band", True),
        ("no_report", "band", False),
    )
    rows: dict[str, list[dict[str, Any]]] = {
        name: [] for name, _, _ in scripted
    }
    rows["bc"] = []
    rows["dagger"] = []
    for seed in test_seeds:
        for name, mode, enabled in scripted:
            rows[name].append(
                noisy_task._evaluate(
                    task,
                    world,
                    seed,
                    mode=mode,
                    report_enabled=enabled,
                )
            )
        for name, policy in (
            ("bc", bc_policy),
            ("dagger", dagger_policy),
        ):
            rows[name].append(
                noisy_bc._evaluate(
                    task,
                    world,
                    policy,
                    seed,
                    learned=True,
                )
            )
    results: dict[str, dict[str, float]] = {}
    for name, values in rows.items():
        pooled = _pool(values)
        pooled["report_count"] = float(
            np.mean(
                [row["report_count"] for row in values]
            )
        )
        results[name] = _compact_row(pooled)
    hidden = partial_hidden_at_reset(
        noisy_task.DroneNoisyPartialReportConfig(
            seeds=tuple(test_seeds)
        ),
        world,
    )
    replay, original_hash = noisy_task._record_replay(
        task, world, test_seeds[0]
    )
    replay_hash = partial_replay_world(
        task, world, replay
    ).state_hash()
    return {
        "task": noisy_task.DRONE_NOISY_PARTIAL_TASK_ID,
        "version": TASK_VERSIONS["noisy-partial-report"],
        "test": results,
        "target_hidden_at_reset": hidden,
        "replay": _replay_record(
            test_seeds[0],
            "scripted_band",
            len(replay.actions),
            original_hash,
            replay_hash,
        ),
        "data": {
            "teacher_rows": teacher_rows,
            "dagger_rows": dagger_rows,
        },
    }


def _run_collision_swap(
    cfg: DroneV01Config,
    test_seeds: list[int],
) -> dict[str, Any]:
    crossing = crossing_task.DroneCrossingSwapConfig()
    crossing_world = crossing_task._world_config(crossing)
    local_cfg = (
        crossing_local_bc.DroneCrossingSwapLocalBCConfig(
            train_episodes=cfg.collision_train_episodes,
            train_seed_start=cfg.train_seed_start,
            dagger_rounds=cfg.collision_dagger_rounds,
            dagger_episodes=cfg.collision_dagger_episodes,
            hidden=cfg.hidden,
            max_iter=cfg.max_iter,
            eval_seeds=tuple(test_seeds),
            sensor_range=60.0,
        )
    )
    features, labels = crossing_local_bc._collect(
        local_cfg,
        crossing,
        crossing_world,
        episodes=cfg.collision_train_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    teacher_rows = int(len(features))
    bc_policy = crossing_local_bc.LocalPolicy(
        crossing_model(cfg.hidden, cfg.max_iter).fit(
            features, labels
        ),
        sensor_range=60.0,
        name="local_bc",
    )
    dagger_policy = bc_policy
    for round_index in range(
        cfg.collision_dagger_rounds
    ):
        extra_x, extra_y = crossing_local_bc._collect(
            local_cfg,
            crossing,
            crossing_world,
            episodes=cfg.collision_dagger_episodes,
            seed_start=(
                cfg.train_seed_start
                + 1_000
                + round_index * 1_000
            ),
            student=dagger_policy,
        )
        features = np.concatenate([features, extra_x])
        labels = np.concatenate([labels, extra_y])
        dagger_policy = crossing_local_bc.LocalPolicy(
            crossing_model(cfg.hidden, cfg.max_iter).fit(
                features, labels
            ),
            sensor_range=60.0,
            name="local_dagger",
        )
    dagger_rows = int(len(features))
    task = collision_task.DroneCollisionSwapConfig(
        seeds=tuple(test_seeds)
    )
    world = collision_task._world_config(task)
    policies: dict[str, Any] = {
        "independent": crossing_task.CrossingSwapPD(
            kp=task.kp,
            kd=task.kd,
            name="independent",
        ),
        "separation_aware": crossing_task.CrossingSwapPD(
            kp=task.kp,
            kd=task.kd,
            avoid_radius=task.avoid_radius,
            repulsion=task.repulsion,
            side_gain=task.side_gain,
            name="separation_aware",
        ),
        "hover": HoverPolicy(),
        "random": None,
        "local_bc": bc_policy,
        "local_dagger": dagger_policy,
    }

    def evaluate(policy: Any, seed: int) -> dict[str, Any]:
        return collision_task._evaluate(
            task, world, policy, seed
        )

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
            rows[name].append(evaluate(active, seed))
    results = {
        name: _compact_row(
            collision_task._pool_rows(values)
        )
        for name, values in rows.items()
    }
    replay, original_hash = collision_task._record_replay(
        task, world, test_seeds[0], dagger_policy
    )
    replay_hash = collision_task._replay_world(
        task, world, replay
    ).state_hash()
    return {
        "task": collision_task.DRONE_COLLISION_SWAP_TASK_ID,
        "version": TASK_VERSIONS["collision-swap"],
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
    gap = tasks["gap-waypoint"]["test"]
    random = tasks["random-search"]["test"]
    random_data = tasks["random-search"]
    noisy = tasks["noisy-partial-report"]["test"]
    noisy_data = tasks["noisy-partial-report"]
    collision = tasks["collision-swap"]["test"]
    random_hidden = random_data["target_hidden_at_reset"]
    noisy_hidden = noisy_data["target_hidden_at_reset"]
    replay_exact = all(
        bool(block["replay"]["exact"])
        for block in tasks.values()
    )
    split_ok = (
        bool(splits["digest"])
        and bool(splits["train_range"])
        and bool(splits["val_seeds"])
        and bool(splits["test_seeds"])
    )
    return {
        "H1_gap_teacher": (
            gap["local_potential"]["success_rate"] >= 0.80
            and gap["local_potential"]["collision_rate"]
            <= 0.20
        ),
        "H2_gap_dagger": (
            gap["dagger"]["success_rate"] >= 0.90
            and gap["dagger"]["collision_rate"] <= 0.05
        ),
        "H3_random_teacher": (
            random["sweep"]["success_rate"] >= 0.80
            and random["sweep"]["collision_rate"] <= 0.20
            and random_hidden == 1.0
        ),
        "H4_random_dagger": (
            random["dagger"]["success_rate"] >= 0.90
            and random["dagger"]["collision_rate"]
            <= 0.05
        ),
        "H5_noisy_band": (
            noisy["band_noisy"]["success_rate"] >= 0.80
            and abs(
                noisy["band_noisy"]["report_count"] - 1.0
            )
            < 1e-9
            and noisy_hidden == 1.0
        ),
        "H6_noisy_dagger": (
            noisy["dagger"]["success_rate"] >= 0.80
            and noisy["dagger"]["collision_rate"]
            <= 0.05
            and abs(noisy["dagger"]["report_count"] - 1.0)
            < 1e-9
        ),
        "H7_collision_teacher": (
            collision["separation_aware"]["success_rate"]
            >= 0.80
            and collision["separation_aware"][
                "collision_rate"
            ]
            <= 0.05
        ),
        "H8_collision_dagger": (
            collision["local_dagger"]["success_rate"]
            >= 0.80
            and collision["local_dagger"]["collision_rate"]
            <= 0.05
        ),
        "H9_replay_exact": replay_exact,
        "H10_splits_valid": split_ok,
    }


def run_drone_v01(
    out_dir: str | Path,
    config: DroneV01Config | None = None,
) -> dict[str, Any]:
    cfg = config or DroneV01Config()
    splits = split_manifest(cfg)
    test_seeds = list(splits["test_seeds"])
    tasks = {
        "gap-waypoint": _run_gap(
            cfg, test_seeds
        ),
        "random-search": _run_random_search(
            cfg, test_seeds
        ),
        "noisy-partial-report": _run_noisy_report(
            cfg, test_seeds
        ),
        "collision-swap": _run_collision_swap(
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
    (out / "drone_v01_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return report


def build_drone_v01_expected_summary(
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
        if "target_hidden_at_reset" in block:
            tasks[name]["target_hidden_at_reset"] = block[
                "target_hidden_at_reset"
            ]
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


def write_expected_summary(
    path: str | Path,
    summary: dict[str, Any],
) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return target


def _format_path(path: tuple[str, ...]) -> str:
    return ".".join(path)


def compare_drone_expected_summary(
    expected: dict[str, Any],
    actual: dict[str, Any],
) -> list[str]:
    tolerance = expected.get("tolerance", EXPECTED_TOLERANCE)
    rtol = float(tolerance["rtol"])
    atol = float(tolerance["atol"])
    ignored = {"status", "date", "version", "tolerance", "freeze_note"}
    mismatches: list[str] = []

    def walk(
        left: Any,
        right: Any,
        path: tuple[str, ...],
    ) -> None:
        if path and path[-1] in ignored:
            return
        if isinstance(left, dict):
            if not isinstance(right, dict):
                mismatches.append(
                    f"{_format_path(path)}: expected dict, got "
                    f"{type(right).__name__}"
                )
                return
            for key, value in left.items():
                child = (*path, str(key))
                if key not in right:
                    mismatches.append(
                        f"{_format_path(child)}: missing"
                    )
                    continue
                walk(value, right[key], child)
            return
        if isinstance(left, list):
            if not isinstance(right, list):
                mismatches.append(
                    f"{_format_path(path)}: expected list, got "
                    f"{type(right).__name__}"
                )
                return
            if len(left) != len(right):
                mismatches.append(
                    f"{_format_path(path)}: length "
                    f"{len(right)} != {len(left)}"
                )
            for index, (a, b) in enumerate(
                zip(left, right, strict=False)
            ):
                walk(a, b, (*path, str(index)))
            return
        if isinstance(left, bool):
            if left != right:
                mismatches.append(
                    f"{_format_path(path)}: {right!r} != {left!r}"
                )
            return
        if isinstance(left, (int, float)):
            if not isinstance(right, (int, float)):
                mismatches.append(
                    f"{_format_path(path)}: expected number, got "
                    f"{type(right).__name__}"
                )
                return
            allowed = max(
                atol, rtol * abs(float(left))
            )
            if abs(float(right) - float(left)) > allowed:
                mismatches.append(
                    f"{_format_path(path)}: {right:.6g} != "
                    f"{left:.6g} (tol {allowed:.3g})"
                )
            return
        if left != right:
            mismatches.append(
                f"{_format_path(path)}: {right!r} != {left!r}"
            )

    for key, value in expected.items():
        if key not in actual:
            mismatches.append(f"{key}: missing section")
            continue
        walk(value, actual[key], (key,))
    return mismatches


def _format_policy_cell(
    row: dict[str, float],
) -> str:
    extras: list[str] = []
    if "violation_rate" in row:
        extras.append(
            f"viol={row['violation_rate']:.2f}"
        )
    if "mean_min_separation" in row:
        extras.append(
            f"minsep={row['mean_min_separation']:.2f}"
        )
    if "report_count" in row:
        extras.append(
            f"reports={row['report_count']:.1f}"
        )
    return ", ".join(extras)


def write_drone_v01_report(
    out_dir: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Drone benchmark report — drone-v0.1 (draft)",
        "",
        "- **Status:** draft; not frozen",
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
            ]
        )
        lines.extend(
            [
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
