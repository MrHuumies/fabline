"""Layout-shift pilot: train on base layouts, test on larger/random layouts."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.baselines import evaluate_baselines
from fabline.harness.metrics import regression_metrics
from fabline.harness.models import (
    CNNRegressor,
    MPNNRegressor,
    TorchTrainConfig,
    torch_available,
)
from fabline.obs import build_observation
from fabline.obs.entities import EntitiesObservation
from fabline.obs.layout import (
    LayoutSummaryObservation,
    PaddedGridObservation,
)
from fabline.tasks.throughput import ThroughputConfig, ThroughputTask
from fabline.worlds.factory.config import FactoryConfig
from fabline.worlds.factory.generator import SCENARIOS
from fabline.worlds.factory.labels import future_score
from fabline.worlds.factory.world import FactoryWorld


@dataclass(frozen=True)
class LayoutSpec:
    name: str
    width: int
    height: int
    scenario: str
    rock_density: float
    ore_patches: int
    entity_budget: int
    normalizer: int = 0

    def line_count(self) -> int:
        scenario = SCENARIOS[self.scenario]
        if scenario.line_count > 1:
            return scenario.line_count
        return 2 if scenario.twin_line else 1

    def normalizer_value(self) -> int:
        if self.normalizer > 0:
            return self.normalizer
        return max(1, self.line_count())

    def factory_config(self) -> FactoryConfig:
        return FactoryConfig(
            width=self.width,
            height=self.height,
            ticks_per_episode=500,
            decision_interval=10,
            entity_budget=self.entity_budget,
            rock_density=self.rock_density,
            ore_patches=self.ore_patches,
            starter_line=True,
            emit_events=True,
        )


@dataclass(frozen=True)
class ShiftSpec:
    layout: LayoutSpec
    seed_start: int
    count: int


@dataclass(frozen=True)
class LayoutShiftConfig:
    base_specs: tuple[LayoutSpec, ...] = (
        LayoutSpec(
            name="base-16x8",
            width=16,
            height=8,
            scenario="gear",
            rock_density=0.02,
            ore_patches=2,
            entity_budget=32,
        ),
        LayoutSpec(
            name="base-20x12",
            width=20,
            height=12,
            scenario="gear",
            rock_density=0.04,
            ore_patches=3,
            entity_budget=48,
        ),
        LayoutSpec(
            name="base-24x16-twin",
            width=24,
            height=16,
            scenario="random_gear",
            rock_density=0.06,
            ore_patches=3,
            entity_budget=64,
        ),
    )
    shifts: tuple[ShiftSpec, ...] = (
        ShiftSpec(
            LayoutSpec(
                name="large-32x24",
                width=32,
                height=24,
                scenario="spread_gear",
                rock_density=0.06,
                ore_patches=4,
                entity_budget=64,
            ),
            seed_start=210_000,
            count=8,
        ),
        ShiftSpec(
            LayoutSpec(
                name="random-24x20",
                width=24,
                height=20,
                scenario="random_gear",
                rock_density=0.10,
                ore_patches=3,
                entity_budget=64,
            ),
            seed_start=220_000,
            count=8,
        ),
        ShiftSpec(
            LayoutSpec(
                name="obstacles-24x20",
                width=24,
                height=20,
                scenario="shift_gear",
                rock_density=0.15,
                ore_patches=1,
                entity_budget=64,
            ),
            seed_start=230_000,
            count=8,
        ),
    )
    train_seeds: tuple[int, ...] = tuple(range(200_000, 200_012))
    val_seeds: tuple[int, ...] = tuple(range(200_012, 200_016))
    test_seeds: tuple[int, ...] = tuple(range(200_016, 200_020))
    task_config: ThroughputConfig = field(
        default_factory=lambda: ThroughputConfig(
            horizon=100,
            warmup_ticks=200,
            episode_ticks=500,
            sample_interval=10,
        )
    )
    observation: str = "vector"
    normalize_target: bool = False
    target_name: str = "score"
    primary_shifts: tuple[str, ...] = ()
    gate_model: str = ""
    cnn_epochs: int = 50
    cnn_hidden: int = 32

    @classmethod
    def formal(cls) -> LayoutShiftConfig:
        """Fresh layout seeds for the registered layout-shift block."""
        return cls(
            shifts=(
                ShiftSpec(
                    LayoutSpec(
                        "large-32x24",
                        32,
                        24,
                        "spread_gear",
                        0.06,
                        4,
                        64,
                    ),
                    seed_start=310_000,
                    count=10,
                ),
                ShiftSpec(
                    LayoutSpec(
                        "random-24x20",
                        24,
                        20,
                        "random_gear",
                        0.10,
                        3,
                        64,
                    ),
                    seed_start=320_000,
                    count=10,
                ),
                ShiftSpec(
                    LayoutSpec(
                        "obstacles-24x20",
                        24,
                        20,
                        "shift_gear",
                        0.15,
                        1,
                        64,
                    ),
                    seed_start=330_000,
                    count=10,
                ),
            ),
            train_seeds=tuple(range(300_000, 300_016)),
            val_seeds=tuple(range(300_016, 300_022)),
            test_seeds=tuple(range(300_022, 300_028)),
            observation="padded-grid",
            normalize_target=True,
        )

    @classmethod
    def spatial_v2(cls) -> LayoutShiftConfig:
        """Topology-shift preset: train straight, test unseen merge/bend layouts."""

        return cls(
            base_specs=(
                LayoutSpec(
                    name="base-16x8",
                    width=16,
                    height=8,
                    scenario="gear",
                    rock_density=0.02,
                    ore_patches=2,
                    entity_budget=32,
                    normalizer=1,
                ),
                LayoutSpec(
                    name="base-20x12",
                    width=20,
                    height=12,
                    scenario="gear",
                    rock_density=0.04,
                    ore_patches=3,
                    entity_budget=48,
                    normalizer=1,
                ),
                LayoutSpec(
                    name="base-24x16-twin",
                    width=24,
                    height=16,
                    scenario="random_gear",
                    rock_density=0.06,
                    ore_patches=3,
                    entity_budget=64,
                    normalizer=2,
                ),
            ),
            shifts=(
                ShiftSpec(
                    LayoutSpec(
                        name="merge-furnace-24x20",
                        width=24,
                        height=20,
                        scenario="merge_furnace_gear",
                        rock_density=0.04,
                        ore_patches=2,
                        entity_budget=64,
                        normalizer=2,
                    ),
                    seed_start=510_000,
                    count=10,
                ),
                ShiftSpec(
                    LayoutSpec(
                        name="merge-assembler-24x20",
                        width=24,
                        height=20,
                        scenario="merge_gear",
                        rock_density=0.04,
                        ore_patches=2,
                        entity_budget=64,
                        normalizer=2,
                    ),
                    seed_start=520_000,
                    count=10,
                ),
                ShiftSpec(
                    LayoutSpec(
                        name="bend-24x20",
                        width=24,
                        height=20,
                        scenario="bend_gear",
                        rock_density=0.04,
                        ore_patches=2,
                        entity_budget=64,
                        normalizer=1,
                    ),
                    seed_start=530_000,
                    count=10,
                ),
                ShiftSpec(
                    LayoutSpec(
                        name="wall-24x20",
                        width=24,
                        height=20,
                        scenario="wall_gear",
                        rock_density=0.04,
                        ore_patches=2,
                        entity_budget=64,
                        normalizer=1,
                    ),
                    seed_start=540_000,
                    count=10,
                ),
            ),
            train_seeds=tuple(range(500_000, 500_016)),
            val_seeds=tuple(range(500_016, 500_022)),
            test_seeds=tuple(range(500_022, 500_028)),
            observation="padded-grid",
            normalize_target=True,
            target_name="score_per_miner",
            primary_shifts=(
                "merge-furnace-24x20",
                "merge-assembler-24x20",
            ),
            gate_model="cnn",
        )

    @classmethod
    def spatial_v2_formal(cls) -> LayoutShiftConfig:
        """Fresh-seed topology-shift block for the formal experiment."""

        return cls._formalize(cls.spatial_v2())

    @classmethod
    def _formalize(cls, base: LayoutShiftConfig) -> LayoutShiftConfig:
        return replace(
            base,
            shifts=tuple(
                ShiftSpec(
                    shift.layout,
                    shift.seed_start + 100_000,
                    shift.count,
                )
                for shift in base.shifts
            ),
            train_seeds=tuple(range(600_000, 600_016)),
            val_seeds=tuple(range(600_016, 600_022)),
            test_seeds=tuple(range(600_022, 600_028)),
        )

    @classmethod
    def spatial_v2_path(cls) -> LayoutShiftConfig:
        """Standard task: straight-line training, bent/wall layouts at test."""

        base = cls.spatial_v2()
        shifts = tuple(
            shift
            for shift in base.shifts
            if shift.layout.name in ("bend-24x20", "wall-24x20")
        )
        return replace(
            base,
            shifts=shifts,
            primary_shifts=("bend-24x20", "wall-24x20"),
            gate_model="cnn",
        )

    @classmethod
    def spatial_v2_path_formal(cls) -> LayoutShiftConfig:
        return cls._formalize(cls.spatial_v2_path())

    @classmethod
    def spatial_v2_merge(cls) -> LayoutShiftConfig:
        """Challenge task: straight-line training, unseen merge bottlenecks."""

        base = cls.spatial_v2()
        shifts = tuple(
            shift
            for shift in base.shifts
            if shift.layout.name
            in ("merge-furnace-24x20", "merge-assembler-24x20")
        )
        return replace(
            base,
            shifts=shifts,
            primary_shifts=(
                "merge-furnace-24x20",
                "merge-assembler-24x20",
            ),
            gate_model="mpnn",
        )

    @classmethod
    def spatial_v2_merge_formal(cls) -> LayoutShiftConfig:
        return cls._formalize(cls.spatial_v2_merge())

    def __post_init__(self) -> None:
        if not self.base_specs:
            raise ValueError("at least one base layout is required")
        if not self.train_seeds or not self.val_seeds or not self.test_seeds:
            raise ValueError("base seed splits must not be empty")
        if not self.shifts:
            raise ValueError("at least one shift layout is required")
        if self.cnn_epochs <= 0 or self.cnn_hidden <= 0:
            raise ValueError("CNN budget must be positive")


def _adapter(spec: LayoutSpec, config: LayoutShiftConfig) -> Any:
    factory_config = spec.factory_config()
    if config.observation == "layout-summary":
        return LayoutSummaryObservation(
            factory_config, line_count=spec.line_count()
        )
    if config.observation == "padded-grid":
        return PaddedGridObservation(
            factory_config, line_count=spec.line_count()
        )
    return build_observation(config.observation, factory_config)


def _collect(
    spec: LayoutSpec,
    seeds: tuple[int, ...],
    split: str,
    config: LayoutShiftConfig,
) -> tuple[np.ndarray, np.ndarray]:
    factory_config = spec.factory_config()
    adapter = _adapter(spec, config)
    task = ThroughputTask(
        factory_config,
        config.task_config,
        adapter,
        scenario=SCENARIOS[spec.scenario],
        flatten=config.observation != "padded-grid",
    )
    observations: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    for seed in seeds:
        episode = task.generate_episode(seed, split=split)
        observations.append(episode.observations)
        labels.append(episode.labels)
    y = np.concatenate(labels)
    if config.normalize_target:
        y = y / spec.normalizer_value()
    return np.concatenate(observations), y


def _best_model(
    results: dict[str, dict[str, Any]],
    names: tuple[str, ...],
) -> tuple[str, float]:
    available = [name for name in names if name in results]
    if not available:
        raise RuntimeError("no regression models were available")
    name = max(
        available,
        key=lambda item: float(results[item]["test"]["r2"]),
    )
    return name, float(results[name]["test"]["r2"])


def _cnn_results(
    train_x: np.ndarray,
    train_y: np.ndarray,
    test_x: np.ndarray,
    test_y: np.ndarray,
    shift_data: dict[str, tuple[np.ndarray, np.ndarray]],
    config: LayoutShiftConfig,
) -> tuple[dict[str, Any], dict[str, Any]]:
    if not torch_available():
        raise RuntimeError(
            "padded-grid layout shift requires the optional Torch dependency"
        )
    model = CNNRegressor(
        TorchTrainConfig(
            epochs=config.cnn_epochs,
            hidden=config.cnn_hidden,
        )
    )
    model.fit(train_x, train_y)
    test_metrics = regression_metrics(test_y, model.predict(test_x))
    base = {
        "cnn": {
            "test": test_metrics,
            "model": asdict(model.report) if model.report is not None else None,
        }
    }
    shifts: dict[str, Any] = {}
    for name, (shift_x, shift_y) in shift_data.items():
        shift_metrics = regression_metrics(
            shift_y, model.predict(shift_x)
        )
        shifts[name] = {
            "cnn": {
                "test": test_metrics,
                "shift": shift_metrics,
            }
        }
    return base, shifts


def _collect_graph(
    spec: LayoutSpec,
    seeds: tuple[int, ...],
    split: str,
    config: LayoutShiftConfig,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    factory_config = spec.factory_config()
    adapter = EntitiesObservation(factory_config)
    features: list[np.ndarray] = []
    masks: list[np.ndarray] = []
    adjacency: list[np.ndarray] = []
    labels: list[float] = []
    for seed in seeds:
        world = FactoryWorld(factory_config)
        world.reset(seed, SCENARIOS[spec.scenario])
        world.run_ticks(config.task_config.warmup_ticks)
        while (
            world.state.tick + config.task_config.horizon
            <= config.task_config.episode_ticks
        ):
            graph = adapter.observe(world.state)
            features.append(graph.entity_features)
            masks.append(graph.entity_mask)
            adjacency.append(graph.adjacency)
            label = float(future_score(world, config.task_config.horizon))
            if config.normalize_target:
                label = label / spec.normalizer_value()
            labels.append(label)
            if (
                world.state.tick
                + config.task_config.sample_interval
                + config.task_config.horizon
                > config.task_config.episode_ticks
            ):
                break
            world.run_ticks(config.task_config.sample_interval)
    return (
        np.stack(features),
        np.stack(masks),
        np.stack(adjacency),
        np.asarray(labels, dtype=np.float32),
    )


def _graph_results(
    train: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray],
    test: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray],
    shift_data: dict[
        str, tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]
    ],
    config: LayoutShiftConfig,
) -> tuple[dict[str, Any], dict[str, Any]]:
    if not torch_available():
        raise RuntimeError(
            "graph layout shift requires the optional Torch dependency"
        )
    model = MPNNRegressor(
        TorchTrainConfig(
            epochs=config.cnn_epochs,
            hidden=config.cnn_hidden,
        )
    )
    train_x, train_mask, train_adj, train_y = train
    test_x, test_mask, test_adj, test_y = test
    model.fit(train_x, train_mask, train_adj, train_y)
    test_metrics = regression_metrics(
        test_y, model.predict(test_x, test_mask, test_adj)
    )
    base = {
        "mpnn": {
            "test": test_metrics,
            "model": asdict(model.report)
            if model.report is not None
            else None,
        }
    }
    shifts: dict[str, Any] = {}
    for name, (x, mask, adj, y) in shift_data.items():
        shift_metrics = regression_metrics(
            y, model.predict(x, mask, adj)
        )
        shifts[name] = {
            "mpnn": {
                "test": test_metrics,
                "shift": shift_metrics,
            }
        }
    return base, shifts


def _run_graph_shift(config: LayoutShiftConfig) -> dict[str, Any]:
    train_parts = [
        _collect_graph(spec, config.train_seeds, "train", config)
        for spec in config.base_specs
    ]
    test_parts = [
        _collect_graph(spec, config.test_seeds, "test", config)
        for spec in config.base_specs
    ]
    train: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray] = (
        np.concatenate([part[0] for part in train_parts], axis=0),
        np.concatenate([part[1] for part in train_parts], axis=0),
        np.concatenate([part[2] for part in train_parts], axis=0),
        np.concatenate([part[3] for part in train_parts], axis=0),
    )
    test: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray] = (
        np.concatenate([part[0] for part in test_parts], axis=0),
        np.concatenate([part[1] for part in test_parts], axis=0),
        np.concatenate([part[2] for part in test_parts], axis=0),
        np.concatenate([part[3] for part in test_parts], axis=0),
    )
    shift_data: dict[
        str, tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]
    ] = {}
    shift_sizes: dict[str, int] = {}
    for shift in config.shifts:
        seeds = tuple(
            range(shift.seed_start, shift.seed_start + shift.count)
        )
        data = _collect_graph(shift.layout, seeds, "shift", config)
        shift_data[shift.layout.name] = data
        shift_sizes[shift.layout.name] = int(len(data[3]))
    base_results, shift_results = _graph_results(
        train, test, shift_data, config
    )
    gates = layout_shift_gates(base_results, shift_results, config)
    feature_names = EntitiesObservation(
        config.base_specs[0].factory_config()
    ).spec.feature_names
    return {
        "config": {
            "base": [spec.name for spec in config.base_specs],
            "observation": config.observation,
            "target": config.target_name
            if config.target_name != "score" or not config.normalize_target
            else "score_per_line",
            "cnn_epochs": config.cnn_epochs,
            "cnn_hidden": config.cnn_hidden,
            "train_seeds": list(config.train_seeds),
            "val_seeds": list(config.val_seeds),
            "test_seeds": list(config.test_seeds),
            "shifts": [
                {
                    "name": shift.layout.name,
                    "seed_start": shift.seed_start,
                    "count": shift.count,
                }
                for shift in config.shifts
            ],
            "task": {
                "horizon": config.task_config.horizon,
                "warmup_ticks": config.task_config.warmup_ticks,
                "episode_ticks": config.task_config.episode_ticks,
                "sample_interval": config.task_config.sample_interval,
            },
        },
        "dataset": {
            "train": int(len(train[3])),
            "val": 0,
            "test": int(len(test[3])),
            "shift": shift_sizes,
            "features": len(feature_names) if feature_names else 0,
            "shape": [int(train[0].shape[1]), int(train[0].shape[2])],
        },
        "metrics": {"base": base_results, "shift": shift_results},
        "gates": gates,
    }


def run_layout_shift(
    config: LayoutShiftConfig | None = None,
) -> dict[str, Any]:
    cfg = config or LayoutShiftConfig()
    if cfg.observation == "entities":
        return _run_graph_shift(cfg)
    train_parts: list[np.ndarray] = []
    train_labels: list[np.ndarray] = []
    for spec in cfg.base_specs:
        x, y = _collect(spec, cfg.train_seeds, "train", cfg)
        train_parts.append(x)
        train_labels.append(y)
    val_parts: list[np.ndarray] = []
    val_labels: list[np.ndarray] = []
    for spec in cfg.base_specs:
        x, y = _collect(spec, cfg.val_seeds, "val", cfg)
        val_parts.append(x)
        val_labels.append(y)
    test_parts: list[np.ndarray] = []
    test_labels: list[np.ndarray] = []
    for spec in cfg.base_specs:
        x, y = _collect(spec, cfg.test_seeds, "test", cfg)
        test_parts.append(x)
        test_labels.append(y)
    train_x = np.concatenate(train_parts)
    train_y = np.concatenate(train_labels)
    val_x = np.concatenate(val_parts)
    val_y = np.concatenate(val_labels)
    test_x = np.concatenate(test_parts)
    test_y = np.concatenate(test_labels)
    adapter = _adapter(cfg.base_specs[0], cfg)
    feature_names = adapter.spec.feature_names
    shift_data: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    shift_sizes: dict[str, int] = {}
    for shift in cfg.shifts:
        seeds = tuple(
            range(shift.seed_start, shift.seed_start + shift.count)
        )
        shift_x, shift_y = _collect(
            shift.layout, seeds, "shift", cfg
        )
        shift_data[shift.layout.name] = (shift_x, shift_y)
        shift_sizes[shift.layout.name] = int(len(shift_y))
    if cfg.observation == "padded-grid":
        base_results, shift_results = _cnn_results(
            train_x, train_y, test_x, test_y, shift_data, cfg
        )
    else:
        base_results = evaluate_baselines(
            train_x,
            train_y,
            val_x,
            val_y,
            test_x,
            test_y,
            feature_names,
            include_models=True,
        )
        shift_results = {
            name: evaluate_baselines(
                train_x,
                train_y,
                val_x,
                val_y,
                test_x,
                test_y,
                feature_names,
                include_models=True,
                X_extra=shift_x,
                y_extra=shift_y,
            )
            for name, (shift_x, shift_y) in shift_data.items()
        }
    gates = layout_shift_gates(
        base_results, shift_results, cfg
    )
    return {
        "config": {
            "base": [spec.name for spec in cfg.base_specs],
            "observation": cfg.observation,
            "target": "score_per_line" if cfg.normalize_target else "score",
            "cnn_epochs": cfg.cnn_epochs,
            "cnn_hidden": cfg.cnn_hidden,
            "train_seeds": list(cfg.train_seeds),
            "val_seeds": list(cfg.val_seeds),
            "test_seeds": list(cfg.test_seeds),
            "shifts": [
                {
                    "name": shift.layout.name,
                    "seed_start": shift.seed_start,
                    "count": shift.count,
                }
                for shift in cfg.shifts
            ],
            "task": {
                "horizon": cfg.task_config.horizon,
                "warmup_ticks": cfg.task_config.warmup_ticks,
                "episode_ticks": cfg.task_config.episode_ticks,
                "sample_interval": cfg.task_config.sample_interval,
            },
        },
        "dataset": {
            "train": int(len(train_y)),
            "val": int(len(val_y)),
            "test": int(len(test_y)),
            "shift": shift_sizes,
            "features": len(feature_names) if feature_names else 0,
            "shape": list(adapter.spec.shape) if adapter.spec.shape else None,
        },
        "metrics": {
            "base": base_results,
            "shift": shift_results,
        },
        "gates": gates,
    }


def layout_shift_gates(
    base_results: dict[str, dict[str, Any]],
    shift_results: dict[str, dict[str, Any]],
    config: LayoutShiftConfig,
) -> dict[str, Any]:
    if config.gate_model:
        model = config.gate_model
        if model not in base_results:
            raise RuntimeError(f"gate model {model!r} is not in base results")
        base_r2 = float(base_results[model]["test"]["r2"])
    else:
        model, base_r2 = _best_model(
            base_results, ("linear", "gradient_boosting", "mlp", "cnn", "mpnn")
        )
    gaps = {
        name: base_r2 - float(results[model]["shift"]["r2"])
        for name, results in shift_results.items()
    }
    primary = config.primary_shifts
    primary_gaps = [gaps[name] for name in primary if name in gaps]
    if primary_gaps:
        gate_gap = float(np.mean(primary_gaps))
        primary_pass = gate_gap >= 0.10 and all(
            gap > 0.0 for gap in primary_gaps
        )
    else:
        primary_gaps = list(gaps.values())
        gate_gap = max(primary_gaps) if primary_gaps else 0.0
        primary_pass = gate_gap >= 0.10
    train = set(config.train_seeds)
    val = set(config.val_seeds)
    test = set(config.test_seeds)
    shift = {
        seed
        for spec in config.shifts
        for seed in range(spec.seed_start, spec.seed_start + spec.count)
    }
    no_leakage = (
        train.isdisjoint(val)
        and train.isdisjoint(test)
        and train.isdisjoint(shift)
        and val.isdisjoint(test)
        and val.isdisjoint(shift)
        and test.isdisjoint(shift)
    )
    complete = all(
        model in results for results in shift_results.values()
    )
    return {
        "H1_base_skill": base_r2 >= 0.20,
        "H2_ood_gap": primary_pass,
        "H3_no_seed_leakage": no_leakage,
        "H4_metrics_complete": complete,
        "base_model": model,
        "base_r2": base_r2,
        "gaps": gaps,
        "primary_gaps": primary_gaps,
        "primary_gap": gate_gap,
    }


def write_layout_shift_report(
    out: str | Path, report: dict[str, Any]
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "layout_shift_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Layout shift pilot",
        "",
        f"- base: {', '.join(report['config']['base'])}",
        f"- observation: {report['config']['observation']}",
        f"- train/val/test: {report['dataset']['train']}/"
        f"{report['dataset']['val']}/{report['dataset']['test']}",
        "",
        "| layout | model | test R² | shift R² | gap |",
        "|---|---|---:|---:|---:|",
    ]
    base = report["metrics"]["base"]
    for name, row in report["metrics"]["shift"].items():
        for model in ("linear", "gradient_boosting", "mlp", "cnn", "mpnn"):
            if model not in row:
                continue
            lines.append(
                f"| {name} | {model} | "
                f"{base[model]['test']['r2']:.3f} | "
                f"{row[model]['shift']['r2']:.3f} | "
                f"{base[model]['test']['r2'] - row[model]['shift']['r2']:.3f} |"
            )
    lines.extend(["", "## Gates", "", "| Gate | Result |", "|---|---|"])
    for name, value in report["gates"].items():
        if isinstance(value, bool):
            lines.append(f"| {name} | {'pass' if value else 'fail'} |")
    lines.append("")
    path = out / "layout_shift_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
