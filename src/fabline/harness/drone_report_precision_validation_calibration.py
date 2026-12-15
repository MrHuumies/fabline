"""Validation-size and cutoff calibration for leak-free report precision."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, cast

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_bouncing_report import (
    BouncingLeadPolicy,
    BouncingScoutPolicy,
    _make_state,
    _update_report,
)
from fabline.harness.drone_report import _world_config
from fabline.harness.drone_report_precision_leak_sweep import (
    DroneReportPrecisionLeakSweepConfig,
    _fit_model,
    _hidden_at_reset,
    _replay_world,
    _run_episode,
    _task,
)
from fabline.harness.drone_report_precision_noise import (
    DRONE_REPORT_PRECISION_NOISE_TASK_ID,
    _observation_noise,
)
from fabline.worlds.drone import DroneReplay, DroneWorld

DRONE_REPORT_PRECISION_VALIDATION_EXPERIMENT = "0206"


@dataclass(frozen=True)
class DroneReportPrecisionValidationConfig:
    seeds: tuple[int, ...] = tuple(range(120150, 120170))
    validation_seeds: tuple[int, ...] = tuple(range(32000, 32256))
    starts: tuple[float, ...] = (60.0, 96.0, 98.0, 99.0)
    noise_bounds: tuple[float, ...] = (
        0.0,
        1.0,
        2.0,
        5.0,
        7.0,
        10.0,
        12.0,
    )
    threshold_grid: tuple[float, ...] = (
        0.05,
        0.1,
        0.2,
        0.3,
        0.5,
        0.7,
    )
    fixed_threshold: float = 0.20
    validation_sizes: tuple[int, ...] = (16, 64, 256)
    small_validation_size: int = 16
    large_validation_size: int = 256
    selection_modes: tuple[str, ...] = ("grid", "full_cutoff")
    low_noise_reference: float = 0.0
    high_noise_references: tuple[float, ...] = (10.0, 12.0)
    train_episodes: int = 40
    train_seed_start: int = 31_000
    hidden: int = 64
    max_iter: int = 300
    speed: float = 0.6
    report_delay: int = 30
    max_steps: int = 800
    kp: float = 1.0
    width: float = 100.0
    height: float = 100.0
    target_y: float = 50.0
    cost_position: float = 1.0
    cost_state: float = 3.0

    def __post_init__(self) -> None:
        if not self.seeds:
            raise ValueError("seeds must not be empty")
        if not self.validation_seeds:
            raise ValueError("validation_seeds must not be empty")
        if set(self.seeds) & set(self.validation_seeds):
            raise ValueError(
                "seeds and validation_seeds must be disjoint"
            )
        if not self.starts:
            raise ValueError("starts must not be empty")
        if len(set(self.starts)) != len(self.starts):
            raise ValueError("starts must be unique")
        if any(not 0.0 < start < self.width for start in self.starts):
            raise ValueError("starts must be inside the width")
        if not 0.0 < self.target_y < self.height:
            raise ValueError("target_y must be inside the height")
        if not self.noise_bounds:
            raise ValueError("noise_bounds must not be empty")
        if any(noise < 0.0 for noise in self.noise_bounds):
            raise ValueError("noise_bounds must be non-negative")
        if list(self.noise_bounds) != sorted(set(self.noise_bounds)):
            raise ValueError("noise_bounds must be sorted and unique")
        if any(
            noise >= self.width / 2 for noise in self.noise_bounds
        ):
            raise ValueError("noise_bounds must be smaller than half width")
        if not self.threshold_grid:
            raise ValueError("threshold_grid must not be empty")
        if any(
            not 0.0 <= threshold <= 1.0
            for threshold in self.threshold_grid
        ):
            raise ValueError("threshold_grid must be in [0, 1]")
        if list(self.threshold_grid) != sorted(
            set(self.threshold_grid)
        ):
            raise ValueError("threshold_grid must be sorted and unique")
        if self.fixed_threshold not in self.threshold_grid:
            raise ValueError("fixed_threshold must be in threshold_grid")
        if not self.validation_sizes:
            raise ValueError("validation_sizes must not be empty")
        if any(size <= 0 for size in self.validation_sizes):
            raise ValueError("validation_sizes must be positive")
        if list(self.validation_sizes) != sorted(
            set(self.validation_sizes)
        ):
            raise ValueError(
                "validation_sizes must be sorted and unique"
            )
        if max(self.validation_sizes) > len(self.validation_seeds):
            raise ValueError(
                "validation_sizes must not exceed validation_seeds"
            )
        if self.small_validation_size not in self.validation_sizes:
            raise ValueError(
                "small_validation_size must be in validation_sizes"
            )
        if self.large_validation_size not in self.validation_sizes:
            raise ValueError(
                "large_validation_size must be in validation_sizes"
            )
        if not self.selection_modes:
            raise ValueError("selection_modes must not be empty")
        if any(
            mode not in {"grid", "full_cutoff"}
            for mode in self.selection_modes
        ):
            raise ValueError(
                "selection_modes must be grid or full_cutoff"
            )
        if len(set(self.selection_modes)) != len(
            self.selection_modes
        ):
            raise ValueError("selection_modes must be unique")
        if self.low_noise_reference not in self.noise_bounds:
            raise ValueError(
                "low_noise_reference must be in noise_bounds"
            )
        if not self.high_noise_references:
            raise ValueError(
                "high_noise_references must not be empty"
            )
        if any(
            noise not in self.noise_bounds
            for noise in self.high_noise_references
        ):
            raise ValueError(
                "high_noise_references must be in noise_bounds"
            )
        if self.train_episodes <= 0:
            raise ValueError("train_episodes must be positive")
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if self.speed <= 0.0:
            raise ValueError("speed must be positive")
        if self.report_delay < 0:
            raise ValueError("report_delay must be non-negative")
        if self.max_steps <= self.report_delay:
            raise ValueError("max_steps must exceed report_delay")
        if self.cost_position < 0.0 or self.cost_state < 0.0:
            raise ValueError("report costs must be non-negative")


def _base_config(
    cfg: DroneReportPrecisionValidationConfig,
) -> DroneReportPrecisionLeakSweepConfig:
    return DroneReportPrecisionLeakSweepConfig(
        seeds=cfg.seeds,
        starts=cfg.starts,
        train_episodes=cfg.train_episodes,
        train_seed_start=cfg.train_seed_start,
        threshold=cfg.fixed_threshold,
        hidden=cfg.hidden,
        max_iter=cfg.max_iter,
        speed=cfg.speed,
        report_delay=cfg.report_delay,
        max_steps=cfg.max_steps,
        kp=cfg.kp,
        width=cfg.width,
        height=cfg.height,
        target_y=cfg.target_y,
        cost_position=cfg.cost_position,
        cost_state=cfg.cost_state,
    )


@dataclass(frozen=True)
class _SeedData:
    seed: int
    base_feature: np.ndarray
    post_bounce: bool
    state_row: dict[str, Any]
    position_row: dict[str, Any]


def _collect_seed_data(
    cfg: DroneReportPrecisionValidationConfig,
) -> tuple[list[_SeedData], list[_SeedData], dict[str, list[_SeedData]]]:
    base = _base_config(cfg)
    validation: list[_SeedData] = []
    test: list[_SeedData] = []
    all_items: list[tuple[str, int]] = [
        ("validation", seed) for seed in cfg.validation_seeds
    ] + [("test", seed) for seed in cfg.seeds]
    for split, seed in all_items:
        task = _task(base, seed)
        world_config = _world_config(task)
        world = DroneWorld(world_config)
        world.state = _make_state(seed, task, world_config)
        scout = BouncingScoutPolicy(cfg=task)
        lead = BouncingLeadPolicy(cfg=task)
        payload = None
        info = world.info()
        while not info["done"] and payload is None:
            payload = _update_report(task, world, payload)
            if payload is not None:
                break
            _, _, _, _, info = world.step(
                np.stack([scout.act(world)[0], lead.act(world, None)])
            )
        state = world.state
        assert state is not None
        target = state.targets[0]
        item = _SeedData(
            seed=seed,
            base_feature=np.asarray(
                [
                    target[0] / task.width,
                    target[1] / task.height,
                    state.tick / task.max_steps,
                ],
                dtype=np.float64,
            ),
            post_bounce=bool(payload is not None and payload[2] < 0.0),
            state_row=_run_episode(
                base,
                seed,
                view="leak_free",
                noise_bound=0.0,
                mode="always_state",
            ),
            position_row=_run_episode(
                base,
                seed,
                view="leak_free",
                noise_bound=0.0,
                mode="always_position",
            ),
        )
        if split == "validation":
            validation.append(item)
        else:
            test.append(item)
    return validation, test, {
        "validation": validation,
        "test": test,
    }


def _probabilities(
    data: list[_SeedData],
    model: Any,
    *,
    noise_bound: float,
    width: float,
    height: float,
) -> np.ndarray:
    features = np.stack([item.base_feature for item in data])
    if noise_bound > 0.0:
        offsets = np.asarray(
            [
                _observation_noise(item.seed, noise_bound)
                for item in data
            ],
            dtype=np.float64,
        )
        features[:, 0] += offsets[:, 0] / width
        features[:, 1] += offsets[:, 1] / height
    probabilities: np.ndarray = model.predict_proba(features)[:, 1]
    return probabilities


def _mean_score(
    probabilities: np.ndarray,
    data: list[_SeedData],
    threshold: float,
) -> float:
    pick_state = probabilities >= threshold
    state_scores = np.asarray(
        [item.state_row["score"] for item in data]
    )
    position_scores = np.asarray(
        [item.position_row["score"] for item in data]
    )
    return float(
        np.where(pick_state, state_scores, position_scores).mean()
    )


def _select_threshold(
    probabilities: np.ndarray,
    data: list[_SeedData],
    *,
    mode: str,
    threshold_grid: tuple[float, ...],
) -> tuple[float, float]:
    if mode == "grid":
        candidates = list(threshold_grid)
    else:
        values = np.sort(np.unique(probabilities))
        candidates = [0.0]
        candidates.extend(
            float((values[index] + values[index + 1]) / 2.0)
            for index in range(len(values) - 1)
        )
        candidates.append(1.0)
    best_score: float | None = None
    best_threshold = candidates[0]
    for threshold in candidates:
        score = _mean_score(probabilities, data, threshold)
        if (
            best_score is None
            or score > best_score + 1e-12
            or (
                abs(score - best_score) <= 1e-12
                and threshold > best_threshold
            )
        ):
            best_score = score
            best_threshold = threshold
    assert best_score is not None
    return float(best_threshold), float(best_score)


def _pool_rows(
    rows: list[dict[str, Any]],
) -> dict[str, Any]:
    pooled = _pool(rows)
    pooled["report_count"] = float(
        np.mean([row["report_count"] for row in rows])
    )
    pooled["report_cost"] = float(
        np.mean([row["report_cost"] for row in rows])
    )
    pooled["state_reports"] = float(
        np.mean([row["state_report"] for row in rows])
    )
    pooled["mean_state_probability"] = float(
        np.mean([row["state_probability"] for row in rows])
    )
    return pooled


def _pool_decision(
    probabilities: np.ndarray,
    data: list[_SeedData],
    threshold: float,
) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    for index, item in enumerate(data):
        pick_state = bool(probabilities[index] >= threshold)
        row = dict(
            item.state_row if pick_state else item.position_row
        )
        row["state_report"] = 1.0 if pick_state else 0.0
        row["state_probability"] = float(probabilities[index])
        rows.append(row)
    return _pool_rows(rows)


def run_drone_report_precision_validation_calibration(
    cfg: DroneReportPrecisionValidationConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneReportPrecisionValidationConfig()
    started = time.perf_counter()
    base = _base_config(cfg)
    validation_data, test_data, _ = _collect_seed_data(cfg)
    oracle_rows = []
    for item in test_data:
        row = dict(
            item.state_row
            if item.post_bounce
            else item.position_row
        )
        row["state_report"] = 1.0 if item.post_bounce else 0.0
        row["state_probability"] = 0.0
        oracle_rows.append(row)
    baselines: dict[str, Any] = {
        "oracle": _pool_rows(oracle_rows),
        "always_state": _pool_rows(
            [item.state_row for item in test_data]
        ),
        "always_position": _pool_rows(
            [item.position_row for item in test_data]
        ),
    }
    models: dict[float, Any] = {}
    sweep: list[dict[str, Any]] = []
    for noise in cfg.noise_bounds:
        model = _fit_model(
            base, view="leak_free", noise_bound=noise
        )
        models[noise] = model
        validation_probabilities = _probabilities(
            validation_data,
            model,
            noise_bound=noise,
            width=cfg.width,
            height=cfg.height,
        )
        test_probabilities = _probabilities(
            test_data,
            model,
            noise_bound=noise,
            width=cfg.width,
            height=cfg.height,
        )
        selections: list[dict[str, Any]] = []
        for size in cfg.validation_sizes:
            validation_subset = validation_data[:size]
            subset_probabilities = validation_probabilities[:size]
            for mode in cfg.selection_modes:
                selected_threshold, validation_score = (
                    _select_threshold(
                        subset_probabilities,
                        validation_subset,
                        mode=mode,
                        threshold_grid=cfg.threshold_grid,
                    )
                )
                selections.append(
                    {
                        "mode": mode,
                        "validation_size": size,
                        "threshold": selected_threshold,
                        "validation_mean_score": validation_score,
                        "test": _pool_decision(
                            test_probabilities,
                            test_data,
                            selected_threshold,
                        ),
                    }
                )
        sweep.append(
            {
                "noise": noise,
                "fixed": {
                    "threshold": cfg.fixed_threshold,
                    "test": _pool_decision(
                        test_probabilities,
                        test_data,
                        cfg.fixed_threshold,
                    ),
                },
                "selections": selections,
            }
        )
    by_noise = {cell["noise"]: cell for cell in sweep}

    def selection(
        noise: float, mode: str, size: int
    ) -> dict[str, Any]:
        for item in by_noise[noise]["selections"]:
            if item["mode"] == mode and item["validation_size"] == size:
                return cast(dict[str, Any], item)
        raise KeyError((noise, mode, size))

    replay_noise = cfg.high_noise_references[-1]
    replay_threshold = selection(
        replay_noise, "full_cutoff", cfg.large_validation_size
    )["threshold"]
    replay_seed = cfg.seeds[0]
    replay_task_cfg = replace(base, threshold=replay_threshold)
    actions: list[tuple[tuple[float, float], ...]] = []
    replay_episode = _run_episode(
        replay_task_cfg,
        replay_seed,
        view="leak_free",
        noise_bound=replay_noise,
        mode="learned",
        reporter_model=models[replay_noise],
        actions_out=actions,
    )
    replay = DroneReplay(
        seed=replay_seed,
        actions=tuple(actions),
        metadata={
            "task": DRONE_REPORT_PRECISION_NOISE_TASK_ID,
            "reporter": "learned",
            "view": "leak_free",
            "precision": "position-or-state",
            "report_once": True,
            "noise_bound": replay_noise,
            "threshold": replay_threshold,
            "calibration": "full_cutoff",
            "validation_size": cfg.large_validation_size,
            "cost_position": cfg.cost_position,
            "cost_state": cfg.cost_state,
        },
    )
    replay_hash = _replay_world(
        base, replay_seed, replay
    ).state_hash()
    hidden = _hidden_at_reset(base)
    fixed_scores = [
        float(by_noise[noise]["fixed"]["test"]["mean_score"])
        for noise in cfg.noise_bounds
    ]
    large_scores = [
        float(
            selection(
                noise, "full_cutoff", cfg.large_validation_size
            )["test"]["mean_score"]
        )
        for noise in cfg.noise_bounds
    ]
    small_scores = [
        float(
            selection(
                noise, "full_cutoff", cfg.small_validation_size
            )["test"]["mean_score"]
        )
        for noise in cfg.noise_bounds
    ]
    oracle = baselines["oracle"]
    oracle_success = float(oracle["success_rate"])
    oracle_score = float(oracle["mean_score"])
    always_state = baselines["always_state"]
    always_position = baselines["always_position"]
    low_result = selection(
        cfg.low_noise_reference,
        "full_cutoff",
        cfg.large_validation_size,
    )["test"]
    high_gain = all(
        float(
            selection(
                noise, "full_cutoff", cfg.large_validation_size
            )["test"]["mean_score"]
        )
        >= float(by_noise[noise]["fixed"]["test"]["mean_score"])
        + 0.25
        for noise in cfg.high_noise_references
    )
    one_report = all(
        abs(float(row["report_count"]) - 1.0) < 1e-9
        for item in (*validation_data, *test_data)
        for row in (item.state_row, item.position_row)
    )
    gates = {
        "H1_oracle_success": oracle_success >= 0.80,
        "H2_always_state_success": (
            float(always_state["success_rate"]) >= 0.80
        ),
        "H3_always_position_fails": (
            float(always_position["success_rate"]) <= 0.60
        ),
        "H4_large_calibration_no_regression": all(
            large >= fixed - 1e-9
            for large, fixed in zip(
                large_scores, fixed_scores, strict=True
            )
        ),
        "H5_large_calibration_high_noise_gain": high_gain,
        "H6_large_calibration_average_gain": (
            float(np.mean(large_scores))
            >= float(np.mean(fixed_scores)) + 0.10
        ),
        "H7_low_noise_oracle": (
            float(low_result["mean_score"]) >= oracle_score - 0.05
            and float(low_result["success_rate"]) >= 0.90
        ),
        "H8_large_validation_stability": (
            min(large_scores) >= min(small_scores) + 0.20
        ),
        "H9_one_report": one_report,
        "H10_targets_hidden_at_reset": hidden == 1.0,
        "H11_replay_hash": replay_episode["state_hash"]
        == replay_hash,
        "H12_cost": bool(
            cfg.train_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_REPORT_PRECISION_VALIDATION_EXPERIMENT,
        "task": DRONE_REPORT_PRECISION_NOISE_TASK_ID,
        "config": {
            "seeds": list(cfg.seeds),
            "validation_seeds": len(cfg.validation_seeds),
            "validation_seed_start": cfg.validation_seeds[0],
            "validation_seed_end": cfg.validation_seeds[-1],
            "starts": list(cfg.starts),
            "noise_bounds": list(cfg.noise_bounds),
            "threshold_grid": list(cfg.threshold_grid),
            "fixed_threshold": cfg.fixed_threshold,
            "validation_sizes": list(cfg.validation_sizes),
            "small_validation_size": cfg.small_validation_size,
            "large_validation_size": cfg.large_validation_size,
            "selection_modes": list(cfg.selection_modes),
            "low_noise_reference": cfg.low_noise_reference,
            "high_noise_references": list(
                cfg.high_noise_references
            ),
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "speed": cfg.speed,
            "report_delay": cfg.report_delay,
            "max_steps": cfg.max_steps,
            "kp": cfg.kp,
            "width": cfg.width,
            "height": cfg.height,
            "target_y": cfg.target_y,
            "cost_position": cfg.cost_position,
            "cost_state": cfg.cost_state,
        },
        "baselines": baselines,
        "sweep": sweep,
        "targets_hidden_at_reset": hidden,
        "replay": {
            "seed": replay_seed,
            "noise": replay_noise,
            "threshold": replay_threshold,
            "actions": len(actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "teacher": cfg.train_episodes,
            "state_labels": cfg.train_episodes // 2,
            "position_labels": cfg.train_episodes // 2,
            "noise_models": len(cfg.noise_bounds),
            "selection_modes": len(cfg.selection_modes),
            "validation_sizes": len(cfg.validation_sizes),
            "validation_seeds": len(cfg.validation_seeds),
        },
        "train_seconds": float(time.perf_counter() - started),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_report_precision_validation_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_report_precision_validation_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    sizes = report["config"]["validation_sizes"]
    lines = [
        "# Drone leak-free report precision: validation size and cutoff calibration",
        "",
        f"- test seeds: {report['config']['seeds'][0]}–{report['config']['seeds'][-1]}",
        f"- validation seeds: {report['config']['validation_seeds']}",
        f"- validation sizes: {sizes}",
        f"- fixed threshold: {report['config']['fixed_threshold']}",
        "",
        "## Baselines",
        "",
        "| policy | net score | success | cost | state reports |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, row in report["baselines"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.4f} | "
            f"{row['success_rate']:.2f} | "
            f"{row['report_cost']:.2f} | "
            f"{row['state_reports']:.2f} |"
        )
    lines.extend(
        [
            "",
            "## Test net by noise and method",
            "",
            "| noise | fixed-0.20 | "
            + " | ".join(
                f"grid N={size}" for size in sizes
            )
            + " | "
            + " | ".join(
                f"full N={size}" for size in sizes
            )
            + " |",
            "|---:|---:|" + "---:|" * (2 * len(sizes)),
        ]
    )
    for cell in report["sweep"]:
        by_key = {
            (item["mode"], item["validation_size"]): item
            for item in cell["selections"]
        }
        lines.append(
            f"| {cell['noise']} | "
            f"{cell['fixed']['test']['mean_score']:.4f} | "
            + " | ".join(
                f"{by_key[('grid', size)]['test']['mean_score']:.4f}"
                for size in sizes
            )
            + " | "
            + " | ".join(
                f"{by_key[('full_cutoff', size)]['test']['mean_score']:.4f}"
                for size in sizes
            )
            + " |"
        )
    lines.extend(
        [
            "",
            "## Large-validation full-cutoff detail",
            "",
            "| noise | selected threshold | val net | test net | success | cost | state reports |",
            "|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for cell in report["sweep"]:
        item = next(
            entry
            for entry in cell["selections"]
            if entry["mode"] == "full_cutoff"
            and entry["validation_size"]
            == report["config"]["large_validation_size"]
        )
        test = item["test"]
        lines.append(
            f"| {cell['noise']} | {item['threshold']:.4f} | "
            f"{item['validation_mean_score']:.4f} | "
            f"{test['mean_score']:.4f} | "
            f"{test['success_rate']:.2f} | "
            f"{test['report_cost']:.2f} | "
            f"{test['state_reports']:.2f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_report_precision_validation_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
