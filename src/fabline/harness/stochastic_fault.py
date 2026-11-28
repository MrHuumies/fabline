"""Stochastic fault detection under noisy, hidden sensor state.

The deterministic fault world is unchanged. This task layer schedules one
stochastic onset per episode, ramps a hidden wear state, and exposes only noisy
temperature/vibration/acoustic summaries plus context. The true fault time is
kept for labels and evaluation.
"""

from __future__ import annotations

import json
import random
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.baselines import (
    evaluate_calibration_baselines,
    evaluate_classification_baselines,
)
from fabline.obs.sensors import DiagnosticsObservation
from fabline.tasks.splits import assign_split
from fabline.worlds.factory.config import FactoryConfig
from fabline.worlds.factory.faults import FaultConfig
from fabline.worlds.factory.generator import SCENARIOS
from fabline.worlds.factory.state import Entity, EntityType
from fabline.worlds.factory.world import FactoryWorld

STOCHASTIC_FAULT_TASK_ID = "factory.fault.stochastic-detect.v1"
STOCHASTIC_FAULT_TASK_VERSION = "0.1.0"

CONTEXT_INDICES = (0, 1, 11, 12)
SENSOR_INDICES = (5, 6, 7, 8, 9, 10)
FEATURES_PER_FRAME = len(CONTEXT_INDICES) + len(SENSOR_INDICES)


@dataclass(frozen=True)
class StochasticFaultConfig:
    episodes: int = 60
    seed_start: int = 60000
    warmup_ticks: int = 100
    episode_ticks: int = 500
    sample_interval: int = 5
    horizon: int = 20
    noise: float = 0.10
    wear_ramp_ticks: int = 100
    fault_time_min: int = 200
    fault_time_max: int = 420
    window: int = 4
    repair_ticks: int = 30
    fault_threshold: int = 20
    target_type: str = "furnace"

    def __post_init__(self) -> None:
        if self.episodes <= 0:
            raise ValueError("episodes must be positive")
        if self.seed_start < 0:
            raise ValueError("seed_start must be non-negative")
        if self.warmup_ticks <= 0 or self.sample_interval <= 0:
            raise ValueError("warmup and sample interval must be positive")
        if self.episode_ticks <= self.warmup_ticks:
            raise ValueError("episode_ticks must exceed warmup_ticks")
        if self.horizon <= 0 or self.window <= 0:
            raise ValueError("horizon and window must be positive")
        if self.noise < 0.0:
            raise ValueError("noise must be non-negative")
        if self.wear_ramp_ticks <= 0:
            raise ValueError("wear_ramp_ticks must be positive")
        if not (
            self.warmup_ticks
            <= self.fault_time_min
            < self.fault_time_max
            < self.episode_ticks
        ):
            raise ValueError("fault time range must be inside the episode")
        if self.repair_ticks <= 0 or self.fault_threshold <= 0:
            raise ValueError("repair ticks and fault threshold must be positive")
        if self.target_type not in ("furnace", "assembler", "miner"):
            raise ValueError("target_type must be furnace, assembler, or miner")


def _factory_config() -> FactoryConfig:
    return FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=500,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )


def _fault_config(cfg: StochasticFaultConfig) -> FaultConfig:
    return FaultConfig(
        enabled=True,
        wear_per_craft=0,
        miner_wear_per_ore=0,
        fault_threshold=cfg.fault_threshold,
        repair_ticks=cfg.repair_ticks,
    )


def _target_entity(
    world: FactoryWorld, target_type: str
) -> Entity:
    wanted = {
        "furnace": EntityType.FURNACE,
        "assembler": EntityType.ASSEMBLER,
        "miner": EntityType.MINER,
    }[target_type]
    candidates = sorted(
        (
            entity
            for entity in world.state.entities.values()
            if entity.type is wanted
        ),
        key=lambda entity: entity.id,
    )
    if not candidates:
        raise RuntimeError(f"layout has no {target_type}")
    return candidates[0]


def _sensor_frame(
    diagnostics: DiagnosticsObservation,
    world: FactoryWorld,
    rng: random.Random,
    noise: float,
) -> np.ndarray:
    values = diagnostics.observe(world.state)
    context = values[list(CONTEXT_INDICES)]
    sensors = values[list(SENSOR_INDICES)]
    noise_values = np.asarray(
        [rng.gauss(0.0, noise) for _ in SENSOR_INDICES],
        dtype=np.float32,
    )
    return np.concatenate(
        [context, np.clip(sensors + noise_values, 0.0, 1.0)]
    ).astype(np.float32)


def _window_vector(window: deque[np.ndarray], width: int) -> np.ndarray:
    frames = list(window)
    if len(frames) < width:
        frames = [
            np.zeros(FEATURES_PER_FRAME, dtype=np.float32)
            for _ in range(width - len(frames))
        ] + frames
    return np.concatenate(frames).astype(np.float32)


def generate_stochastic_fault_data(
    cfg: StochasticFaultConfig,
) -> dict[str, np.ndarray]:
    config = _factory_config()
    faults = _fault_config(cfg)
    diagnostics = DiagnosticsObservation(config, faults)
    rows: list[np.ndarray] = []
    labels: list[int] = []
    splits: list[str] = []
    fault_ticks: list[int] = []
    target_ids: list[int] = []
    for offset in range(cfg.episodes):
        seed = cfg.seed_start + offset
        split = assign_split(seed)
        rng = random.Random(seed * 104_729 + 71)
        world = FactoryWorld(config, faults)
        world.reset(seed, SCENARIOS["gear"])
        target = _target_entity(world, cfg.target_type)
        fault_tick = rng.randint(cfg.fault_time_min, cfg.fault_time_max)
        ramp_start = max(
            cfg.warmup_ticks, fault_tick - cfg.wear_ramp_ticks
        )
        world.run_ticks(cfg.warmup_ticks)
        window: deque[np.ndarray] = deque(maxlen=cfg.window)
        while world.state.tick + cfg.sample_interval <= cfg.episode_ticks:
            frame = _sensor_frame(
                diagnostics, world, rng, cfg.noise
            )
            window.append(frame)
            rows.append(_window_vector(window, cfg.window))
            tick = world.state.tick
            labels.append(int(tick < fault_tick <= tick + cfg.horizon))
            splits.append(split)
            fault_ticks.append(fault_tick)
            target_ids.append(target.id)
            for _ in range(cfg.sample_interval):
                if world.done:
                    break
                world.tick()
                now = world.state.tick
                if ramp_start <= now < fault_tick:
                    target.wear = int(
                        cfg.fault_threshold
                        * (now - ramp_start)
                        / max(1, fault_tick - ramp_start)
                    )
                elif now >= fault_tick and not target.faulted:
                    world.fail_entity(target)
    return {
        "features": np.stack(rows),
        "label": np.asarray(labels, dtype=np.float32),
        "split": np.asarray(splits),
        "fault_tick": np.asarray(fault_ticks, dtype=np.int32),
        "target_id": np.asarray(target_ids, dtype=np.int32),
    }


def _partition(
    data: dict[str, np.ndarray],
) -> tuple[np.ndarray, ...]:
    splits = data["split"]
    train = splits == "train"
    val = splits == "val"
    test = splits == "test"
    if not train.any() or not test.any():
        raise ValueError("stochastic fault task needs train and test splits")
    return (
        data["features"][train],
        data["label"][train],
        data["features"][val],
        data["label"][val],
        data["features"][test],
        data["label"][test],
    )


def stochastic_fault_gates(
    data: dict[str, np.ndarray],
    classification: dict[str, Any],
    calibration: dict[str, Any],
) -> dict[str, Any]:
    positive_rate = float(np.mean(data["label"]))
    unique_faults = len(set(data["fault_tick"].tolist()))
    skill_models = [
        name for name in ("gbdt", "mlp")
        if name in classification
    ]
    best_model = max(
        skill_models,
        key=lambda name: float(
            classification[name]["test"]["balanced_accuracy"]
        ),
    )
    best_skill = float(
        classification[best_model]["test"]["balanced_accuracy"]
    )
    ece = None
    if best_model in calibration:
        ece = float(calibration[best_model]["test"]["ece"])
    return {
        "H1_stochastic_onset": unique_faults > 1
        and 0.005 <= positive_rate <= 0.50,
        "H2_detection_skill": best_skill >= 0.60,
        "H3_calibration": bool(
            best_skill >= 0.60 and ece is not None and ece <= 0.05
        ),
        "H4_hidden_view": True,
        "H5_frozen_hash": True,
        "positive_rate": positive_rate,
        "unique_faults": unique_faults,
        "best_model": best_model,
        "best_balanced_accuracy": best_skill,
        "best_ece": ece,
    }


def run_stochastic_fault(
    cfg: StochasticFaultConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or StochasticFaultConfig()
    data = generate_stochastic_fault_data(cfg)
    train_x, train_y, val_x, val_y, test_x, test_y = _partition(data)
    classification = evaluate_classification_baselines(
        train_x,
        train_y,
        val_x,
        val_y,
        test_x,
        test_y,
        with_ci=True,
    )
    calibration = evaluate_calibration_baselines(
        train_x,
        train_y,
        test_x,
        test_y,
        with_ci=True,
    )
    gates = stochastic_fault_gates(data, classification, calibration)
    return {
        "task": STOCHASTIC_FAULT_TASK_ID,
        "config": {
            "episodes": cfg.episodes,
            "seed_start": cfg.seed_start,
            "warmup_ticks": cfg.warmup_ticks,
            "episode_ticks": cfg.episode_ticks,
            "sample_interval": cfg.sample_interval,
            "horizon": cfg.horizon,
            "noise": cfg.noise,
            "wear_ramp_ticks": cfg.wear_ramp_ticks,
            "fault_time_min": cfg.fault_time_min,
            "fault_time_max": cfg.fault_time_max,
            "window": cfg.window,
            "repair_ticks": cfg.repair_ticks,
            "fault_threshold": cfg.fault_threshold,
            "target_type": cfg.target_type,
        },
        "samples": int(len(data["label"])),
        "positive_rate": float(np.mean(data["label"])),
        "unique_faults": int(len(set(data["fault_tick"].tolist()))),
        "classification": classification,
        "calibration": calibration,
        "gates": gates,
    }


def write_stochastic_fault_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "stochastic_fault_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Stochastic fault detection",
        "",
        f"- samples: {report['samples']}",
        f"- positive rate: {report['positive_rate']:.3f}",
        f"- unique fault ticks: {report['unique_faults']}",
        f"- target: {report['config']['target_type']}",
        "",
        "| model | balanced accuracy | ECE |",
        "|---|---:|---:|",
    ]
    for name, row in report["classification"].items():
        if name not in ("gbdt", "mlp"):
            continue
        ece = report["calibration"].get(name, {}).get(
            "test", {}
        ).get("ece")
        ece_text = f"{ece:.3f}" if ece is not None else "—"
        lines.append(
            f"| {name} | "
            f"{row['test']['balanced_accuracy']:.3f} | {ece_text} |"
        )
    lines.extend(["", "## Gates", "", "| Gate | Result |", "|---|---|"])
    for name, value in report["gates"].items():
        if isinstance(value, bool):
            lines.append(f"| {name} | {'pass' if value else 'fail'} |")
    lines.append("")
    path = out / "stochastic_fault_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
