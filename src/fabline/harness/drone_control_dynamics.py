"""Action-conditioned control-dynamics prediction for the drone world."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_crossing_swap_bc import _model
from fabline.harness.metrics import multi_output_metrics
from fabline.harness.stats import bootstrap_metric_ci
from fabline.worlds.drone import (
    DroneConfig,
    DroneReplay,
    DroneState,
    DroneWorld,
)

DRONE_CONTROL_DYNAMICS_TASK_ID = (
    "world.drone.control-dynamics.v1"
)
DRONE_CONTROL_DYNAMICS_EXPERIMENT = "0242"


@dataclass(frozen=True)
class DroneControlDynamicsConfig:
    train_seeds: tuple[int, ...] = tuple(
        range(710150, 710180)
    )
    test_seeds: tuple[int, ...] = tuple(
        range(710180, 710192)
    )
    shift_seeds: tuple[int, ...] = tuple(
        range(710192, 710204)
    )
    horizon: int = 5
    episode_ticks: int = 300
    n_drones: int = 4
    width: float = 100.0
    height: float = 100.0
    dt: float = 0.05
    thrust_max: float = 2.0
    drag: float = 0.10
    battery_capacity: float = 100.0
    battery_drain: float = 0.01
    target_radius: float = 1.0
    collision_radius: float = 1.0
    train_winds: tuple[tuple[float, float], ...] = (
        (0.0, 0.0),
        (0.2, 0.0),
        (-0.2, 0.0),
        (0.0, 0.2),
        (0.0, -0.2),
    )
    train_target_velocities: tuple[
        tuple[float, float], ...
    ] = (
        (0.0, 0.0),
        (0.6, 0.0),
        (0.3, 0.3),
    )
    shift_winds: tuple[tuple[float, float], ...] = (
        (0.4, 0.4),
        (-0.4, 0.4),
    )
    shift_target_velocities: tuple[
        tuple[float, float], ...
    ] = (
        (1.2, 0.0),
        (-0.6, 0.3),
    )
    action_seed_offset: int = 0x51F7
    hidden: int = 64
    max_iter: int = 300
    bootstrap_samples: int = 200

    def __post_init__(self) -> None:
        if not self.train_seeds:
            raise ValueError("train_seeds must not be empty")
        if not self.test_seeds:
            raise ValueError("test_seeds must not be empty")
        if not self.shift_seeds:
            raise ValueError("shift_seeds must not be empty")
        if len(set(self.train_seeds)) != len(
            self.train_seeds
        ):
            raise ValueError("train_seeds must be unique")
        if len(set(self.test_seeds)) != len(
            self.test_seeds
        ):
            raise ValueError("test_seeds must be unique")
        if len(set(self.shift_seeds)) != len(
            self.shift_seeds
        ):
            raise ValueError("shift_seeds must be unique")
        if (
            set(self.train_seeds)
            & set(self.test_seeds)
            or set(self.train_seeds)
            & set(self.shift_seeds)
            or set(self.test_seeds)
            & set(self.shift_seeds)
        ):
            raise ValueError("seed splits must be disjoint")
        if self.horizon <= 0:
            raise ValueError("horizon must be positive")
        if self.episode_ticks <= self.horizon:
            raise ValueError(
                "episode_ticks must exceed horizon"
            )
        if not 1 <= self.n_drones <= 64:
            raise ValueError("n_drones must be in 1..64")
        if self.width <= 0.0 or self.height <= 0.0:
            raise ValueError(
                "width and height must be positive"
            )
        if self.dt <= 0.0:
            raise ValueError("dt must be positive")
        if self.thrust_max <= 0.0 or self.drag < 0.0:
            raise ValueError("invalid thrust or drag")
        if (
            self.battery_capacity <= 0.0
            or self.battery_drain < 0.0
        ):
            raise ValueError(
                "invalid battery settings"
            )
        if (
            self.target_radius <= 0.0
            or self.collision_radius <= 0.0
        ):
            raise ValueError("radii must be positive")
        if not self.train_winds:
            raise ValueError("train_winds must not be empty")
        if not self.train_target_velocities:
            raise ValueError(
                "train_target_velocities must not be empty"
            )
        if not self.shift_winds:
            raise ValueError("shift_winds must not be empty")
        if not self.shift_target_velocities:
            raise ValueError(
                "shift_target_velocities must not be empty"
            )
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError("model budgets must be positive")
        if self.bootstrap_samples <= 0:
            raise ValueError(
                "bootstrap_samples must be positive"
            )


def _state_features(
    state: DroneState, config: DroneConfig
) -> np.ndarray:
    width = max(1.0, float(config.width))
    height = max(1.0, float(config.height))
    thrust = max(1.0, float(config.thrust_max))
    battery = max(1.0, float(config.battery_capacity))
    values: list[float] = []
    for drone in state.drones:
        values.extend(
            [
                drone.x / width,
                drone.y / height,
                drone.vx / thrust,
                drone.vy / thrust,
                drone.battery / battery,
                1.0 if drone.alive else 0.0,
            ]
        )
    for tx, ty in state.targets:
        values.extend([tx / width, ty / height])
    if state.target_velocities:
        for vx, vy in state.target_velocities:
            values.extend([vx / thrust, vy / thrust])
    else:
        values.extend([0.0] * (2 * len(state.targets)))
    values.extend(
        [
            state.wind[0] / thrust,
            state.wind[1] / thrust,
        ]
    )
    return np.asarray(values, dtype=np.float64)


def state_feature_names(n_drones: int) -> tuple[str, ...]:
    names: list[str] = []
    for index in range(n_drones):
        names.extend(
            [
                f"drone_{index}_x_norm",
                f"drone_{index}_y_norm",
                f"drone_{index}_vx_norm",
                f"drone_{index}_vy_norm",
                f"drone_{index}_battery_norm",
                f"drone_{index}_alive",
            ]
        )
    for index in range(n_drones):
        names.extend(
            [f"target_{index}_x_norm", f"target_{index}_y_norm"]
        )
    for index in range(n_drones):
        names.extend(
            [
                f"target_{index}_vx_norm",
                f"target_{index}_vy_norm",
            ]
        )
    names.extend(["wind_x_norm", "wind_y_norm"])
    return tuple(names)


def feature_names(
    n_drones: int, horizon: int
) -> tuple[str, ...]:
    names = list(state_feature_names(n_drones))
    for step in range(horizon):
        for index in range(n_drones):
            names.extend(
                [
                    f"action_{step}_{index}_x",
                    f"action_{step}_{index}_y",
                ]
            )
    return tuple(names)


def _episode_config(
    cfg: DroneControlDynamicsConfig,
    index: int,
    *,
    shift: bool,
) -> DroneConfig:
    if shift:
        wind = cfg.shift_winds[index % len(cfg.shift_winds)]
        target_velocity = cfg.shift_target_velocities[
            index % len(cfg.shift_target_velocities)
        ]
    else:
        wind = cfg.train_winds[index % len(cfg.train_winds)]
        target_velocity = cfg.train_target_velocities[
            index % len(cfg.train_target_velocities)
        ]
    return DroneConfig(
        width=cfg.width,
        height=cfg.height,
        n_drones=cfg.n_drones,
        dt=cfg.dt,
        max_steps=cfg.episode_ticks,
        thrust_max=cfg.thrust_max,
        drag=cfg.drag,
        wind=wind,
        battery_capacity=cfg.battery_capacity,
        battery_drain=cfg.battery_drain,
        target_radius=cfg.target_radius,
        obstacle_count=0,
        obstacle_radius=2.0,
        drone_collision_radius=cfg.collision_radius,
        target_velocities=(target_velocity,) * cfg.n_drones,
    )


def _collect_episode(
    cfg: DroneControlDynamicsConfig,
    seed: int,
    *,
    shift: bool,
    index: int,
) -> tuple[
    np.ndarray,
    np.ndarray,
    list[tuple[tuple[float, float], ...]],
    str,
]:
    world_config = _episode_config(
        cfg, index, shift=shift
    )
    world = DroneWorld(world_config)
    world.reset(seed)
    rng = np.random.default_rng(
        [int(seed), int(cfg.action_seed_offset)]
    )
    states: list[np.ndarray] = []
    actions: list[np.ndarray] = []
    done_flags: list[bool] = []
    while len(actions) < cfg.episode_ticks:
        state = world.state
        assert state is not None
        if state.done:
            break
        states.append(_state_features(state, world_config))
        action = rng.uniform(
            -1.0, 1.0, size=(cfg.n_drones, 2)
        )
        actions.append(action)
        _, _, _, _, info = world.step(action)
        done_flags.append(bool(info["done"]))
    final_state = world.state
    assert final_state is not None
    states.append(
        _state_features(final_state, world_config)
    )
    action_list = np.asarray(actions, dtype=np.float64)
    features: list[np.ndarray] = []
    targets: list[np.ndarray] = []
    limit = len(actions) - cfg.horizon
    for start in range(limit + 1):
        if any(done_flags[start : start + cfg.horizon]):
            continue
        action_window = action_list[
            start : start + cfg.horizon
        ].reshape(-1)
        features.append(
            np.concatenate(
                [states[start], action_window]
            )
        )
        targets.append(states[start + cfg.horizon])
    replay_actions = [
        tuple(
            (
                float(action[index, 0]),
                float(action[index, 1]),
            )
            for index in range(cfg.n_drones)
        )
        for action in actions
    ]
    if features:
        X = np.stack(features)
        y = np.stack(targets)
    else:
        X = np.zeros(
            (
                0,
                states[0].shape[0]
                + cfg.horizon * cfg.n_drones * 2,
            ),
            dtype=np.float64,
        )
        y = np.zeros(
            (0, states[0].shape[0]), dtype=np.float64
        )
    return (
        X,
        y,
        replay_actions,
        world.state_hash(),
    )


def _collect_split(
    cfg: DroneControlDynamicsConfig,
    seeds: tuple[int, ...],
    *,
    shift: bool,
    keep_replay: bool = False,
) -> tuple[
    np.ndarray,
    np.ndarray,
    dict[str, Any] | None,
]:
    xs: list[np.ndarray] = []
    ys: list[np.ndarray] = []
    replay_info: dict[str, Any] | None = None
    for index, seed in enumerate(seeds):
        X, y, actions, final_hash = _collect_episode(
            cfg, seed, shift=shift, index=index
        )
        xs.append(X)
        ys.append(y)
        if keep_replay and replay_info is None:
            replay_info = {
                "seed": seed,
                "actions": actions,
                "final_hash": final_hash,
                "episode": index,
            }
    return np.concatenate(xs), np.concatenate(ys), replay_info


class _LinearModel:
    name = "linear"

    def __init__(self) -> None:
        self.coef: np.ndarray | None = None

    def fit(self, X: np.ndarray, y: np.ndarray) -> None:
        design = np.column_stack(
            [np.ones(len(X)), X]
        ).astype(np.float64)
        solution, *_ = np.linalg.lstsq(
            design, y.astype(np.float64), rcond=None
        )
        self.coef = solution

    def predict(self, X: np.ndarray) -> np.ndarray:
        if self.coef is None:
            raise RuntimeError("baseline is not fitted")
        design = np.column_stack(
            [np.ones(len(X)), X]
        ).astype(np.float64)
        return np.asarray(design @ self.coef, dtype=np.float64)


class _CopyModel:
    name = "copy"

    def __init__(self, state_dim: int) -> None:
        self.state_dim = state_dim

    def fit(self, X: np.ndarray, y: np.ndarray) -> None:
        return None

    def predict(self, X: np.ndarray) -> np.ndarray:
        return np.asarray(
            X[:, : self.state_dim], dtype=np.float64
        )


class _MLPModel:
    name = "mlp"

    def __init__(self, cfg: DroneControlDynamicsConfig) -> None:
        self.model = _model(cfg.hidden, cfg.max_iter)

    def fit(self, X: np.ndarray, y: np.ndarray) -> None:
        self.model.fit(X, y)

    def predict(self, X: np.ndarray) -> np.ndarray:
        return np.asarray(
            self.model.predict(X), dtype=np.float64
        )


def _mse(truth: np.ndarray, pred: np.ndarray) -> float:
    return float(np.mean((pred - truth) ** 2))


def _mae(truth: np.ndarray, pred: np.ndarray) -> float:
    return float(np.mean(np.abs(pred - truth)))


def _cosine(
    truth: np.ndarray, pred: np.ndarray
) -> float:
    return float(
        multi_output_metrics(truth, pred)["cosine"]
    )


def _metrics_with_ci(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    *,
    bootstrap_samples: int,
) -> dict[str, Any]:
    metrics = multi_output_metrics(y_true, y_pred)
    cis = {}
    for name, metric in (
        ("mse", _mse),
        ("mae", _mae),
        ("cosine", _cosine),
    ):
        low, high = bootstrap_metric_ci(
            y_true,
            y_pred,
            metric,
            n_boot=bootstrap_samples,
            seed=0,
        )
        cis[name] = [low, high]
    return {"metrics": metrics, "ci": cis}


def run_drone_control_dynamics(
    cfg: DroneControlDynamicsConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneControlDynamicsConfig()
    started = time.perf_counter()
    X_train, y_train, _ = _collect_split(
        cfg, cfg.train_seeds, shift=False
    )
    X_test, y_test, replay_info = _collect_split(
        cfg,
        cfg.test_seeds,
        shift=False,
        keep_replay=True,
    )
    X_shift, y_shift, _ = _collect_split(
        cfg, cfg.shift_seeds, shift=True
    )
    assert replay_info is not None
    state_dim = y_train.shape[1]
    models: dict[str, Any] = {
        "copy": _CopyModel(state_dim),
        "linear": _LinearModel(),
        "mlp": _MLPModel(cfg),
    }
    results: dict[str, dict[str, Any]] = {}
    X_test_zero = X_test.copy()
    X_test_zero[:, state_dim:] = 0.0
    for name, model in models.items():
        model.fit(X_train, y_train)
        test_pred = model.predict(X_test)
        shift_pred = model.predict(X_shift)
        zero_pred = model.predict(X_test_zero)
        action_sensitivity = float(
            np.mean(np.abs(test_pred - zero_pred))
        )
        results[name] = {
            "test": _metrics_with_ci(
                y_test,
                test_pred,
                bootstrap_samples=cfg.bootstrap_samples,
            ),
            "shift": _metrics_with_ci(
                y_shift,
                shift_pred,
                bootstrap_samples=cfg.bootstrap_samples,
            ),
            "action_sensitivity": action_sensitivity,
        }
    replay_config = _episode_config(
        cfg, int(replay_info["episode"]), shift=False
    )
    replay = DroneReplay(
        seed=int(replay_info["seed"]),
        actions=tuple(replay_info["actions"]),
        metadata={
            "task": DRONE_CONTROL_DYNAMICS_TASK_ID,
            "wind": list(replay_config.wind),
            "target_velocity": list(
                replay_config.target_velocities[0]
            ),
            "horizon": cfg.horizon,
            "episode_ticks": cfg.episode_ticks,
        },
    )
    replay_hash = replay.run(replay_config).state_hash()
    original_hash = str(replay_info["final_hash"])
    copy_mse = float(
        results["copy"]["test"]["metrics"]["mse"]
    )
    linear_mse = float(
        results["linear"]["test"]["metrics"]["mse"]
    )
    linear_cos = float(
        results["linear"]["test"]["metrics"]["cosine"]
    )
    copy_cos = float(
        results["copy"]["test"]["metrics"]["cosine"]
    )
    linear_sens = float(
        results["linear"]["action_sensitivity"]
    )
    shift_linear_mse = float(
        results["linear"]["shift"]["metrics"]["mse"]
    )
    shift_copy_mse = float(
        results["copy"]["shift"]["metrics"]["mse"]
    )
    shift_linear_mae = float(
        results["linear"]["shift"]["metrics"]["mae"]
    )
    shift_copy_mae = float(
        results["copy"]["shift"]["metrics"]["mae"]
    )
    all_finite = all(
        np.isfinite(
            [
                float(results[name][split]["metrics"][metric])
                for name in results
                for split in ("test", "shift")
                for metric in ("mse", "mae", "cosine")
            ]
        ).all()
        for name in results
    )
    gates = {
        "H1_linear_beats_copy_mse": (
            linear_mse <= copy_mse * 0.80
        ),
        "H2_linear_beats_copy_cosine": (
            linear_cos >= copy_cos + 1e-4
        ),
        "H3_action_conditioning": linear_sens >= 1e-5,
        "H4_baselines_finite": all_finite,
        "H5_shift_linear_beats_copy_mae": (
            shift_linear_mae <= shift_copy_mae
        ),
        "H6_replay_hash": original_hash == replay_hash,
        "H7_cost": bool(
            len(X_train) > 0
            and len(X_test) > 0
            and len(X_shift) > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_CONTROL_DYNAMICS_EXPERIMENT,
        "task": DRONE_CONTROL_DYNAMICS_TASK_ID,
        "config": {
            "train_seeds": list(cfg.train_seeds),
            "test_seeds": list(cfg.test_seeds),
            "shift_seeds": list(cfg.shift_seeds),
            "horizon": cfg.horizon,
            "episode_ticks": cfg.episode_ticks,
            "n_drones": cfg.n_drones,
            "width": cfg.width,
            "height": cfg.height,
            "dt": cfg.dt,
            "thrust_max": cfg.thrust_max,
            "drag": cfg.drag,
            "collision_radius": cfg.collision_radius,
            "train_winds": [
                list(value) for value in cfg.train_winds
            ],
            "train_target_velocities": [
                list(value)
                for value in cfg.train_target_velocities
            ],
            "shift_winds": [
                list(value) for value in cfg.shift_winds
            ],
            "shift_target_velocities": [
                list(value)
                for value in cfg.shift_target_velocities
            ],
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "bootstrap_samples": cfg.bootstrap_samples,
        },
        "features": {
            "state": state_dim,
            "action": cfg.horizon * cfg.n_drones * 2,
            "input": int(X_train.shape[1]),
            "names": list(
                feature_names(cfg.n_drones, cfg.horizon)
            ),
        },
        "rows": {
            "train": int(len(X_train)),
            "test": int(len(X_test)),
            "shift": int(len(X_shift)),
            "train_episodes": len(cfg.train_seeds),
            "test_episodes": len(cfg.test_seeds),
            "shift_episodes": len(cfg.shift_seeds),
        },
        "results": results,
        "summary": {
            "copy_test_mse": copy_mse,
            "linear_test_mse": linear_mse,
            "linear_mse_ratio": linear_mse
            / max(copy_mse, 1e-30),
            "copy_test_cosine": copy_cos,
            "linear_test_cosine": linear_cos,
            "linear_action_sensitivity": linear_sens,
            "copy_shift_mse": shift_copy_mse,
            "linear_shift_mse": shift_linear_mse,
            "copy_shift_mae": shift_copy_mae,
            "linear_shift_mae": shift_linear_mae,
        },
        "replay": {
            "seed": replay_info["seed"],
            "task": DRONE_CONTROL_DYNAMICS_TASK_ID,
            "actions": len(replay_info["actions"]),
            "state_hash": replay_hash,
            "original_hash": original_hash,
        },
        "train_seconds": float(
            time.perf_counter() - started
        ),
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_control_dynamics_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_control_dynamics_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str)
        + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone action-conditioned control dynamics",
        "",
        f"- train rows: {report['rows']['train']} "
        f"({report['rows']['train_episodes']} episodes)",
        f"- test rows: {report['rows']['test']} "
        f"({report['rows']['test_episodes']} episodes)",
        f"- shift rows: {report['rows']['shift']} "
        f"({report['rows']['shift_episodes']} episodes)",
        f"- state features: {report['features']['state']} + "
        f"action features: {report['features']['action']} = "
        f"{report['features']['input']}",
        "",
        "| split | method | MSE | MAE | cosine | MSE 95% CI |",
        "|---|---|---:|---:|---:|---|",
    ]
    for split in ("test", "shift"):
        for name in ("copy", "linear", "mlp"):
            item = report["results"][name][split]
            metrics = item["metrics"]
            ci = item["ci"]["mse"]
            lines.append(
                f"| {split} | {name} | "
                f"{metrics['mse']:.8f} | "
                f"{metrics['mae']:.8f} | "
                f"{metrics['cosine']:.8f} | "
                f"[{ci[0]:.8f}, {ci[1]:.8f}] |"
            )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(
            f"| {name} | {'pass' if passed else 'fail'} |"
        )
    lines.append("")
    path = out / "drone_control_dynamics_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
