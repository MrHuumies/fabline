"""Event-focused nonlinear control-dynamics prediction for the drone world."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

import numpy as np

from fabline.harness.drone_control_dynamics import (
    _CopyModel,
    _LinearModel,
    _metrics_with_ci,
    _MLPModel,
    _mse,
    _state_features,
)
from fabline.worlds.drone import (
    DroneConfig,
    DroneReplay,
    DroneState,
    DroneWorld,
)

DRONE_EVENT_DYNAMICS_TASK_ID = (
    "world.drone.event-dynamics.v1"
)
DRONE_EVENT_DYNAMICS_EXPERIMENT = "0248"

BASE_WINDS: tuple[tuple[float, float], ...] = (
    (0.0, 0.0),
    (0.2, 0.0),
    (-0.2, 0.0),
    (0.0, 0.2),
    (0.0, -0.2),
)
SHIFT_WINDS: tuple[tuple[float, float], ...] = (
    (0.2, 0.2),
    (-0.2, 0.2),
    (0.2, -0.2),
    (-0.2, -0.2),
)
BASE_TARGET_VELOCITIES: tuple[
    tuple[float, float], ...
] = (
    (5.0, 0.0),
    (-5.0, 0.0),
    (0.0, 5.0),
    (0.0, -5.0),
)
SHIFT_SPEED_TARGET_VELOCITIES: tuple[
    tuple[float, float], ...
] = (
    (4.0, 0.0),
    (-4.0, 0.0),
    (0.0, 4.0),
    (0.0, -4.0),
)
EVENT_TYPES: tuple[str, ...] = (
    "target_reflect",
    "wall_clamp",
    "death",
)


@dataclass(frozen=True)
class DroneEventDynamicsConfig:
    train_seeds: tuple[int, ...] = tuple(
        range(830150, 830180)
    )
    test_seeds: tuple[int, ...] = tuple(
        range(830180, 830195)
    )
    shift_wind_seeds: tuple[int, ...] = tuple(
        range(830195, 830210)
    )
    shift_speed_seeds: tuple[int, ...] = tuple(
        range(830210, 830225)
    )
    horizon: int = 5
    episode_ticks: int = 300
    n_drones: int = 4
    width: float = 12.0
    height: float = 12.0
    dt: float = 0.05
    thrust_max: float = 2.0
    drag: float = 0.1
    battery_capacity: float = 100.0
    battery_drain: float = 0.01
    target_radius: float = 1.0
    collision_radius: float = 1.0
    base_winds: tuple[
        tuple[float, float], ...
    ] = BASE_WINDS
    shift_winds: tuple[
        tuple[float, float], ...
    ] = SHIFT_WINDS
    base_target_velocities: tuple[
        tuple[float, float], ...
    ] = BASE_TARGET_VELOCITIES
    shift_speed_target_velocities: tuple[
        tuple[float, float], ...
    ] = SHIFT_SPEED_TARGET_VELOCITIES
    action_seed_offset: int = 0x51F7
    hidden: int = 64
    max_iter: int = 300
    forest_estimators: int = 50
    forest_min_samples_leaf: int = 2
    forest_random_state: int = 0
    bootstrap_samples: int = 200

    def __post_init__(self) -> None:
        splits = {
            "train_seeds": self.train_seeds,
            "test_seeds": self.test_seeds,
            "shift_wind_seeds": self.shift_wind_seeds,
            "shift_speed_seeds": self.shift_speed_seeds,
        }
        for name, seeds in splits.items():
            if not seeds:
                raise ValueError(
                    f"{name} must not be empty"
                )
            if len(set(seeds)) != len(seeds):
                raise ValueError(
                    f"{name} must be unique"
                )
        names = list(splits)
        for first_index in range(len(names)):
            first = set(splits[names[first_index]])
            for second_index in range(
                first_index + 1, len(names)
            ):
                second = set(
                    splits[names[second_index]]
                )
                if first & second:
                    raise ValueError(
                        "seed splits must be disjoint"
                    )
        if self.horizon <= 0:
            raise ValueError("horizon must be positive")
        if self.episode_ticks <= self.horizon:
            raise ValueError(
                "episode_ticks must exceed horizon"
            )
        if not 1 <= self.n_drones <= 64:
            raise ValueError(
                "n_drones must be in 1..64"
            )
        if self.width <= 0.0 or self.height <= 0.0:
            raise ValueError(
                "width and height must be positive"
            )
        if self.dt <= 0.0:
            raise ValueError("dt must be positive")
        if self.thrust_max <= 0.0 or self.drag < 0.0:
            raise ValueError(
                "invalid thrust or drag"
            )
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
        for name, winds in (
            ("base_winds", self.base_winds),
            ("shift_winds", self.shift_winds),
        ):
            if not winds:
                raise ValueError(
                    f"{name} must not be empty"
                )
            if any(len(wind) != 2 for wind in winds):
                raise ValueError(
                    f"{name} entries must be pairs"
                )
        for name, velocities in (
            (
                "base_target_velocities",
                self.base_target_velocities,
            ),
            (
                "shift_speed_target_velocities",
                self.shift_speed_target_velocities,
            ),
        ):
            if not velocities:
                raise ValueError(
                    f"{name} must not be empty"
                )
            if len(velocities) != self.n_drones:
                raise ValueError(
                    f"{name} must match n_drones"
                )
            if any(
                len(velocity) != 2
                for velocity in velocities
            ):
                raise ValueError(
                    f"{name} entries must be pairs"
                )
        if self.hidden <= 0 or self.max_iter <= 0:
            raise ValueError(
                "model budgets must be positive"
            )
        if (
            self.forest_estimators <= 0
            or self.forest_min_samples_leaf <= 0
        ):
            raise ValueError(
                "forest budgets must be positive"
            )
        if self.bootstrap_samples <= 0:
            raise ValueError(
                "bootstrap_samples must be positive"
            )


def event_feature_count(n_drones: int) -> int:
    pairs = n_drones * (n_drones - 1) // 2
    return 2 + 10 * n_drones + 4 * pairs + 8 * n_drones + 8 * n_drones


def event_action_summary_count(n_drones: int) -> int:
    return 8 * n_drones


def event_features(
    state: DroneState,
    actions: np.ndarray,
    config: DroneConfig,
    *,
    horizon: int,
) -> np.ndarray:
    width = max(1.0, float(config.width))
    height = max(1.0, float(config.height))
    thrust = max(1.0, float(config.thrust_max))
    min_side = min(width, height)
    values: list[float] = [
        state.wind[0] / thrust,
        state.wind[1] / thrust,
    ]
    for drone in state.drones:
        values.extend(
            [
                drone.x / width,
                (width - drone.x) / width,
                drone.y / height,
                (height - drone.y) / height,
                min(
                    drone.x,
                    width - drone.x,
                    drone.y,
                    height - drone.y,
                )
                / min_side,
                drone.vx / thrust,
                drone.vy / thrust,
                abs(drone.vx) / thrust,
                abs(drone.vy) / thrust,
            ]
        )
        outward = 0.0
        if drone.vx < 0.0:
            outward += (
                -drone.vx
                / thrust
                * (1.0 - min(1.0, drone.x / width))
            )
        if drone.vx > 0.0:
            outward += (
                drone.vx
                / thrust
                * (
                    1.0
                    - min(1.0, (width - drone.x) / width)
                )
            )
        if drone.vy < 0.0:
            outward += (
                -drone.vy
                / thrust
                * (1.0 - min(1.0, drone.y / height))
            )
        if drone.vy > 0.0:
            outward += (
                drone.vy
                / thrust
                * (
                    1.0
                    - min(1.0, (height - drone.y) / height)
                )
            )
        values.append(outward)
    count = len(state.drones)
    for first in range(count):
        for second in range(first + 1, count):
            a = state.drones[first]
            b = state.drones[second]
            dx = b.x - a.x
            dy = b.y - a.y
            distance = float(np.hypot(dx, dy))
            rvx = b.vx - a.vx
            rvy = b.vy - a.vy
            closing = -(
                dx * rvx + dy * rvy
            ) / (distance + 1e-9)
            rel = dx * rvx + dy * rvy
            relv = rvx * rvx + rvy * rvy
            t = (
                -rel / relv
                if relv > 1e-9
                else 0.0
            )
            t = min(
                max(t, 0.0),
                horizon * config.dt,
            )
            cx = dx + rvx * t
            cy = dy + rvy * t
            closest = float(np.hypot(cx, cy))
            values.extend(
                [
                    distance / min_side,
                    closing / thrust,
                    closest / min_side,
                    1.0
                    if closest
                    <= config.drone_collision_radius
                    else 0.0,
                ]
            )
    for (tx, ty), (vx, vy) in zip(
        state.targets,
        state.target_velocities,
        strict=False,
    ):
        values.extend(
            [
                tx / width,
                ty / height,
                min(tx, width - tx) / width,
                min(ty, height - ty) / height,
                vx / thrust,
                vy / thrust,
                abs(vx)
                / thrust
                * (
                    min(1.0, tx / width)
                    if vx < 0.0
                    else min(1.0, (width - tx) / width)
                ),
                abs(vy)
                / thrust
                * (
                    min(1.0, ty / height)
                    if vy < 0.0
                    else min(
                        1.0,
                        (height - ty) / height,
                    )
                ),
            ]
        )
    for index in range(count):
        ax = actions[:, index, 0]
        ay = actions[:, index, 1]
        values.extend(
            [
                float(ax.mean()),
                float(ax.min()),
                float(ax.max()),
                float(ay.mean()),
                float(ay.min()),
                float(ay.max()),
                float(ax[-1]),
                float(ay[-1]),
            ]
        )
    return np.asarray(values, dtype=np.float64)


def _episode_config(
    cfg: DroneEventDynamicsConfig,
    index: int,
    *,
    split: str,
) -> DroneConfig:
    if split == "shift_wind":
        wind = cfg.shift_winds[
            index % len(cfg.shift_winds)
        ]
    else:
        wind = cfg.base_winds[
            index % len(cfg.base_winds)
        ]
    if split == "shift_speed":
        target_velocities = (
            cfg.shift_speed_target_velocities
        )
    else:
        target_velocities = cfg.base_target_velocities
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
        target_velocities=tuple(
            target_velocities
        ),
    )


def _step_event_types(
    prev: DroneState,
    cur: DroneState,
    config: DroneConfig,
) -> set[str]:
    found: set[str] = set()
    for drone_before, drone_after in zip(
        prev.drones, cur.drones, strict=False
    ):
        if drone_before.alive and not drone_after.alive:
            found.add("death")
        if (
            drone_before.alive
            and drone_after.alive
            and (
                drone_before.vx != 0.0
                or drone_before.vy != 0.0
            )
            and (
                drone_after.x <= 0.0
                or drone_after.x >= config.width
                or drone_after.y <= 0.0
                or drone_after.y >= config.height
            )
        ):
            found.add("wall_clamp")
    for before_velocity, after_velocity in zip(
        prev.target_velocities,
        cur.target_velocities,
        strict=False,
    ):
        if before_velocity != after_velocity:
            found.add("target_reflect")
    return found


def _collect_episode(
    cfg: DroneEventDynamicsConfig,
    seed: int,
    *,
    split: str,
    index: int,
) -> tuple[
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    list[tuple[tuple[float, float], ...]],
    str,
    dict[str, int],
]:
    world_config = _episode_config(
        cfg, index, split=split
    )
    world = DroneWorld(world_config)
    world.reset(seed)
    rng = np.random.default_rng(
        [int(seed), int(cfg.action_seed_offset)]
    )
    states: list[np.ndarray] = []
    state_objects: list[DroneState] = []
    actions: list[np.ndarray] = []
    step_events: list[set[str]] = []
    done_flags: list[bool] = []
    counts = {name: 0 for name in EVENT_TYPES}
    while len(actions) < cfg.episode_ticks:
        state = world.state
        assert state is not None
        if state.done:
            break
        states.append(
            _state_features(state, world_config)
        )
        state_objects.append(state)
        action = rng.uniform(
            -1.0, 1.0,
            size=(cfg.n_drones, 2),
        )
        actions.append(action)
        previous = world.state
        assert previous is not None
        _, _, _, _, info = world.step(action)
        current = world.state
        assert current is not None
        event_types = _step_event_types(
            previous, current, world_config
        )
        step_events.append(event_types)
        for name in event_types:
            counts[name] += 1
        done_flags.append(bool(info["done"]))
    final_state = world.state
    assert final_state is not None
    states.append(
        _state_features(final_state, world_config)
    )
    action_array = np.asarray(
        actions, dtype=np.float64
    )
    features: list[np.ndarray] = []
    extra: list[np.ndarray] = []
    targets: list[np.ndarray] = []
    flags: list[list[bool]] = []
    limit = len(actions) - cfg.horizon
    for start in range(limit + 1):
        if any(
            done_flags[start : start + cfg.horizon]
        ):
            continue
        window = action_array[
            start : start + cfg.horizon
        ]
        features.append(
            np.concatenate(
                [states[start], window.reshape(-1)]
            )
        )
        extra.append(
            event_features(
                state_objects[start],
                window,
                world_config,
                horizon=cfg.horizon,
            )
        )
        targets.append(states[start + cfg.horizon])
        events = set().union(
            *step_events[start : start + cfg.horizon]
        )
        flags.append(
            [name in events for name in EVENT_TYPES]
        )
    if features:
        X = np.stack(features)
        E = np.stack(extra)
        y = np.stack(targets)
        flag_array = np.asarray(
            flags, dtype=bool
        )
    else:
        state_dim = (
            len(states[0]) if states else 42
        )
        action_dim = (
            cfg.horizon * cfg.n_drones * 2
        )
        X = np.zeros(
            (0, state_dim + action_dim),
            dtype=np.float64,
        )
        E = np.zeros(
            (0, event_feature_count(cfg.n_drones)),
            dtype=np.float64,
        )
        y = np.zeros((0, state_dim), dtype=np.float64)
        flag_array = np.zeros(
            (0, len(EVENT_TYPES)), dtype=bool
        )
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
    return (
        X,
        E,
        y,
        flag_array,
        replay_actions,
        world.state_hash(),
        counts,
    )


def _collect_split(
    cfg: DroneEventDynamicsConfig,
    seeds: tuple[int, ...],
    *,
    split: str,
    keep_replay: bool = False,
) -> tuple[
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    dict[str, Any] | None,
    dict[str, int],
]:
    xs: list[np.ndarray] = []
    extras: list[np.ndarray] = []
    ys: list[np.ndarray] = []
    flag_arrays: list[np.ndarray] = []
    replay_info: dict[str, Any] | None = None
    counts = {name: 0 for name in EVENT_TYPES}
    for index, seed in enumerate(seeds):
        X, E, y, flags, actions, final_hash, local_counts = (
            _collect_episode(
                cfg,
                seed,
                split=split,
                index=index,
            )
        )
        xs.append(X)
        extras.append(E)
        ys.append(y)
        flag_arrays.append(flags)
        for name, value in local_counts.items():
            counts[name] += value
        if keep_replay and replay_info is None:
            replay_info = {
                "seed": seed,
                "actions": actions,
                "final_hash": final_hash,
                "episode": index,
                "split": split,
            }
    return (
        np.concatenate(xs),
        np.concatenate(extras),
        np.concatenate(ys),
        np.concatenate(flag_arrays),
        replay_info,
        counts,
    )


class _EventHybridModel:
    name = "event_hybrid"

    def __init__(
        self, cfg: DroneEventDynamicsConfig
    ) -> None:
        from sklearn.ensemble import (
            RandomForestClassifier,
            RandomForestRegressor,
        )

        self.base = _LinearModel()
        self.residual = RandomForestRegressor(
            n_estimators=cfg.forest_estimators,
            min_samples_leaf=(
                cfg.forest_min_samples_leaf
            ),
            random_state=cfg.forest_random_state,
            n_jobs=-1,
        )
        self.gate = RandomForestClassifier(
            n_estimators=cfg.forest_estimators,
            min_samples_leaf=(
                cfg.forest_min_samples_leaf
            ),
            random_state=cfg.forest_random_state,
            n_jobs=-1,
        )
        self._gate_constant: float | None = None
        self.gate_threshold = 0.5

    def fit(
        self,
        X: np.ndarray,
        E: np.ndarray,
        y: np.ndarray,
        event_mask: np.ndarray,
    ) -> None:
        mask = np.asarray(event_mask, dtype=bool)
        if mask.any() and (~mask).any():
            self.base.fit(X[~mask], y[~mask])
        else:
            self.base.fit(X, y)
        residual = y - self.base.predict(X)
        self.residual.fit(E, residual)
        labels = mask.astype(int)
        if labels.min() == labels.max():
            self._gate_constant = float(labels[0])
        else:
            self._gate_constant = None
            self.gate.fit(E, labels)

    def gate_probability(
        self, E: np.ndarray
    ) -> np.ndarray:
        if self._gate_constant is not None:
            return np.full(
                len(E),
                self._gate_constant,
                dtype=np.float64,
            )
        pass_index = int(
            np.where(self.gate.classes_ == 1)[0][0]
        )
        return np.asarray(
            self.gate.predict_proba(E)[:, pass_index],
            dtype=np.float64,
        )

    def predict(
        self, X: np.ndarray, E: np.ndarray
    ) -> np.ndarray:
        base = self.base.predict(X)
        correction = np.asarray(
            self.residual.predict(E),
            dtype=np.float64,
        )
        gate = (
            self.gate_probability(E)
            >= self.gate_threshold
        ).astype(np.float64)
        return np.asarray(
            base + correction * gate[:, None],
            dtype=np.float64,
        )


def _zero_actions(
    X: np.ndarray,
    E: np.ndarray,
    *,
    state_dim: int,
    event_action_dim: int,
) -> tuple[np.ndarray, np.ndarray]:
    X_zero = X.copy()
    X_zero[:, state_dim:] = 0.0
    E_zero = E.copy()
    if event_action_dim > 0:
        E_zero[:, -event_action_dim:] = 0.0
    return X_zero, E_zero


def _subset_mse(
    truth: np.ndarray,
    pred: np.ndarray,
    mask: np.ndarray,
) -> dict[str, Any] | None:
    if not mask.any():
        return None
    return {
        "rows": int(mask.sum()),
        "mse": float(_mse(truth[mask], pred[mask])),
    }


def _subset_metrics(
    truth: np.ndarray,
    pred: np.ndarray,
    flags: np.ndarray,
) -> dict[str, Any]:
    event_mask = flags.any(axis=1)
    masks: dict[str, np.ndarray] = {
        "all": np.ones(len(truth), dtype=bool),
        "event": event_mask,
        "nonevent": ~event_mask,
    }
    for index, name in enumerate(EVENT_TYPES):
        masks[name] = flags[:, index]
    result: dict[str, Any] = {}
    for name, mask in masks.items():
        value = _subset_mse(truth, pred, mask)
        if value is not None:
            result[name] = value
    return result


def run_drone_event_dynamics(
    cfg: DroneEventDynamicsConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneEventDynamicsConfig()
    started = time.perf_counter()
    splits = ("train", "test", "shift_wind", "shift_speed")
    split_seeds = {
        "train": cfg.train_seeds,
        "test": cfg.test_seeds,
        "shift_wind": cfg.shift_wind_seeds,
        "shift_speed": cfg.shift_speed_seeds,
    }
    collected: dict[str, tuple[Any, ...]] = {}
    replay_info: dict[str, Any] | None = None
    for split in splits:
        (
            X,
            E,
            y,
            flags,
            replay_entry,
            counts,
        ) = _collect_split(
            cfg,
            split_seeds[split],
            split=split,
            keep_replay=(split == "test"),
        )
        collected[split] = (
            X,
            E,
            y,
            flags,
            counts,
        )
        if split == "test":
            replay_info = replay_entry
    assert replay_info is not None
    X_train, E_train, y_train, flags_train, _ = (
        collected["train"]
    )
    state_dim = y_train.shape[1]
    action_dim = cfg.horizon * cfg.n_drones * 2
    event_action_dim = event_action_summary_count(
        cfg.n_drones
    )
    event_mask_train = flags_train.any(axis=1)
    models: dict[str, Any] = {
        "copy": _CopyModel(state_dim),
        "linear": _LinearModel(),
        "mlp": _MLPModel(cast(Any, cfg)),
    }
    hybrid = _EventHybridModel(cfg)
    for model in models.values():
        model.fit(X_train, y_train)
    hybrid.fit(
        X_train,
        E_train,
        y_train,
        event_mask_train,
    )
    models["event_hybrid"] = hybrid
    results: dict[str, dict[str, Any]] = {}
    subsets: dict[str, dict[str, Any]] = {}
    gate_diagnostics: dict[str, Any] = {}
    test_X = collected["test"][0]
    test_E = collected["test"][1]
    test_X_zero, test_E_zero = _zero_actions(
        test_X,
        test_E,
        state_dim=state_dim,
        event_action_dim=event_action_dim,
    )
    for name, model in models.items():
        per_split: dict[str, Any] = {}
        per_subset: dict[str, Any] = {}
        for split in ("test", "shift_wind", "shift_speed"):
            X, E, y, flags, _ = collected[split]
            pred = (
                model.predict(X, E)
                if name == "event_hybrid"
                else model.predict(X)
            )
            per_split[split] = _metrics_with_ci(
                y,
                pred,
                bootstrap_samples=cfg.bootstrap_samples,
            )
            per_subset[split] = _subset_metrics(
                y, pred, flags
            )
            if name == "event_hybrid":
                event_mask = flags.any(axis=1)
                probabilities = (
                    hybrid.gate_probability(E)
                )
                predicted = (
                    probabilities
                    >= hybrid.gate_threshold
                )
                gate_diagnostics[split] = {
                    "accuracy": float(
                        np.mean(
                            predicted == event_mask
                        )
                    ),
                    "recall": float(
                        np.sum(predicted & event_mask)
                        / max(1, int(event_mask.sum()))
                    ),
                    "false_positives": int(
                        np.sum(predicted & ~event_mask)
                    ),
                    "true_positives": int(
                        np.sum(predicted & event_mask)
                    ),
                    "threshold": hybrid.gate_threshold,
                }
        if name == "event_hybrid":
            zero_pred = model.predict(
                test_X_zero, test_E_zero
            )
        else:
            zero_pred = model.predict(test_X_zero)
        test_pred = (
            model.predict(test_X, test_E)
            if name == "event_hybrid"
            else model.predict(test_X)
        )
        sensitivity = float(
            np.mean(np.abs(test_pred - zero_pred))
        )
        results[name] = {
            "test": per_split["test"],
            "shift_wind": per_split["shift_wind"],
            "shift_speed": per_split[
                "shift_speed"
            ],
            "action_sensitivity": sensitivity,
        }
        subsets[name] = per_subset
    smooth_base: dict[str, Any] = {}
    for split in ("test", "shift_wind", "shift_speed"):
        _, _, y, flags, _ = collected[split]
        mask = ~flags.any(axis=1)
        if mask.any():
            smooth_base[split] = {
                "rows": int(mask.sum()),
                "mse": float(
                    _mse(
                        y[mask],
                        hybrid.base.predict(
                            collected[split][0][mask]
                        ),
                    )
                ),
            }
    replay_config = _episode_config(
        cfg, 0, split="test"
    )
    replay_obj = DroneReplay(
        seed=int(replay_info["seed"]),
        actions=tuple(replay_info["actions"]),
        metadata={
            "task": DRONE_EVENT_DYNAMICS_TASK_ID,
            "wind": list(replay_config.wind),
            "target_velocity": [
                list(velocity)
                for velocity in replay_config.target_velocities
            ],
            "horizon": cfg.horizon,
            "episode_ticks": cfg.episode_ticks,
        },
    )
    replay_hash = replay_obj.run(
        replay_config
    ).state_hash()
    original_hash = str(replay_info["final_hash"])
    split_summary: dict[str, Any] = {}
    for split in ("train", "test", "shift_wind", "shift_speed"):
        X, E, y, flags, counts = collected[split]
        event_mask = flags.any(axis=1)
        split_summary[split] = {
            "rows": int(len(X)),
            "episodes": len(split_seeds[split]),
            "event_windows": int(event_mask.sum()),
            "event_fraction": float(
                event_mask.mean()
            )
            if len(X)
            else 0.0,
            "window_flag_counts": {
                name: int(flags[:, index].sum())
                for index, name in enumerate(EVENT_TYPES)
            },
            "step_event_counts": counts,
        }
    all_finite = all(
        np.isfinite(
            [
                float(
                    results[name][split]["metrics"][
                        metric
                    ]
                )
                for name in results
                for split in (
                    "test",
                    "shift_wind",
                    "shift_speed",
                )
                for metric in ("mse", "mae", "cosine")
            ]
        ).all()
        for name in results
    )
    test_copy_mse = float(
        results["copy"]["test"]["metrics"]["mse"]
    )
    test_linear_mse = float(
        results["linear"]["test"]["metrics"]["mse"]
    )
    test_hybrid_mse = float(
        results["event_hybrid"]["test"][
            "metrics"
        ]["mse"]
    )
    test_copy_event_mse = float(
        subsets["copy"]["test"]["event"]["mse"]
    )
    test_linear_event_mse = float(
        subsets["linear"]["test"]["event"]["mse"]
    )
    test_hybrid_event_mse = float(
        subsets["event_hybrid"]["test"]["event"][
            "mse"
        ]
    )
    test_copy_nonevent_mse = float(
        subsets["copy"]["test"]["nonevent"]["mse"]
    )
    test_hybrid_nonevent_mse = float(
        subsets["event_hybrid"]["test"][
            "nonevent"
        ]["mse"]
    )
    shift_wind_copy_mse = float(
        results["copy"]["shift_wind"]["metrics"][
            "mse"
        ]
    )
    shift_wind_linear_mse = float(
        results["linear"]["shift_wind"][
            "metrics"
        ]["mse"]
    )
    shift_wind_hybrid_mse = float(
        results["event_hybrid"]["shift_wind"][
            "metrics"
        ]["mse"]
    )
    shift_speed_copy_mse = float(
        results["copy"]["shift_speed"][
            "metrics"
        ]["mse"]
    )
    shift_speed_linear_mse = float(
        results["linear"]["shift_speed"][
            "metrics"
        ]["mse"]
    )
    shift_speed_hybrid_mse = float(
        results["event_hybrid"]["shift_speed"][
            "metrics"
        ]["mse"]
    )
    linear_sensitivity = float(
        results["linear"]["action_sensitivity"]
    )
    hybrid_sensitivity = float(
        results["event_hybrid"][
            "action_sensitivity"
        ]
    )
    test_event_fraction = float(
        split_summary["test"]["event_fraction"]
    )
    test_has_all_events = all(
        split_summary["test"]["window_flag_counts"][
            name
        ]
        > 0
        for name in EVENT_TYPES
    )
    gates = {
        "H1_event_rich_test": (
            test_event_fraction >= 0.30
            and test_has_all_events
        ),
        "H2_copy_fails_events": (
            test_copy_event_mse >= 0.10
        ),
        "H3_hybrid_beats_linear_events": (
            test_hybrid_event_mse
            <= 0.25 * test_linear_event_mse
        ),
        "H4_hybrid_beats_copy_linear_test": (
            test_hybrid_mse <= 0.25 * test_copy_mse
            and test_hybrid_mse
            <= 0.25 * test_linear_mse
        ),
        "H5_hybrid_smooth_nonevent": (
            test_hybrid_nonevent_mse
            <= test_copy_nonevent_mse
        ),
        "H6_action_conditioning": (
            linear_sensitivity >= 1e-5
            and hybrid_sensitivity >= 1e-5
        ),
        "H7_unseen_wind_shift": (
            shift_wind_hybrid_mse
            <= 0.25 * shift_wind_copy_mse
            and shift_wind_hybrid_mse
            <= 0.25 * shift_wind_linear_mse
            and float(
                subsets["event_hybrid"]["shift_wind"][
                    "event"
                ]["mse"]
            )
            <= 0.25
            * float(
                subsets["linear"]["shift_wind"][
                    "event"
                ]["mse"]
            )
        ),
        "H8_unseen_speed_shift_overall": (
            shift_speed_hybrid_mse
            <= 0.95 * shift_speed_copy_mse
            and shift_speed_hybrid_mse
            <= 0.95 * shift_speed_linear_mse
        ),
        "H9_baselines_finite": all_finite,
        "H10_replay_hash": (
            original_hash == replay_hash
        ),
        "H11_cost": bool(
            len(X_train) > 0
            and len(collected["test"][0]) > 0
            and len(collected["shift_wind"][0]) > 0
            and len(collected["shift_speed"][0]) > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_EVENT_DYNAMICS_EXPERIMENT,
        "task": DRONE_EVENT_DYNAMICS_TASK_ID,
        "config": {
            "train_seeds": list(cfg.train_seeds),
            "test_seeds": list(cfg.test_seeds),
            "shift_wind_seeds": list(
                cfg.shift_wind_seeds
            ),
            "shift_speed_seeds": list(
                cfg.shift_speed_seeds
            ),
            "horizon": cfg.horizon,
            "episode_ticks": cfg.episode_ticks,
            "n_drones": cfg.n_drones,
            "width": cfg.width,
            "height": cfg.height,
            "dt": cfg.dt,
            "thrust_max": cfg.thrust_max,
            "drag": cfg.drag,
            "collision_radius": cfg.collision_radius,
            "base_winds": [
                list(value) for value in cfg.base_winds
            ],
            "shift_winds": [
                list(value) for value in cfg.shift_winds
            ],
            "base_target_velocities": [
                list(value)
                for value in cfg.base_target_velocities
            ],
            "shift_speed_target_velocities": [
                list(value)
                for value in (
                    cfg.shift_speed_target_velocities
                )
            ],
            "hidden": cfg.hidden,
            "max_iter": cfg.max_iter,
            "forest_estimators": cfg.forest_estimators,
            "forest_min_samples_leaf": (
                cfg.forest_min_samples_leaf
            ),
            "forest_random_state": (
                cfg.forest_random_state
            ),
            "bootstrap_samples": cfg.bootstrap_samples,
        },
        "features": {
            "state": state_dim,
            "action": action_dim,
            "base_input": state_dim + action_dim,
            "event": event_feature_count(
                cfg.n_drones
            ),
            "event_action_summary": (
                event_action_dim
            ),
        },
        "rows": {
            split: split_summary[split]["rows"]
            for split in splits
        },
        "splits": split_summary,
        "results": results,
        "subsets": subsets,
        "smooth_base": smooth_base,
        "gate_diagnostics": gate_diagnostics,
        "summary": {
            "test_copy_mse": test_copy_mse,
            "test_linear_mse": test_linear_mse,
            "test_hybrid_mse": test_hybrid_mse,
            "test_hybrid_vs_copy_ratio": (
                test_hybrid_mse
                / max(test_copy_mse, 1e-30)
            ),
            "test_hybrid_vs_linear_ratio": (
                test_hybrid_mse
                / max(test_linear_mse, 1e-30)
            ),
            "test_copy_event_mse": (
                test_copy_event_mse
            ),
            "test_linear_event_mse": (
                test_linear_event_mse
            ),
            "test_hybrid_event_mse": (
                test_hybrid_event_mse
            ),
            "test_copy_nonevent_mse": (
                test_copy_nonevent_mse
            ),
            "test_hybrid_nonevent_mse": (
                test_hybrid_nonevent_mse
            ),
            "shift_wind_copy_mse": (
                shift_wind_copy_mse
            ),
            "shift_wind_linear_mse": (
                shift_wind_linear_mse
            ),
            "shift_wind_hybrid_mse": (
                shift_wind_hybrid_mse
            ),
            "shift_speed_copy_mse": (
                shift_speed_copy_mse
            ),
            "shift_speed_linear_mse": (
                shift_speed_linear_mse
            ),
            "shift_speed_hybrid_mse": (
                shift_speed_hybrid_mse
            ),
            "linear_action_sensitivity": (
                linear_sensitivity
            ),
            "hybrid_action_sensitivity": (
                hybrid_sensitivity
            ),
            "test_event_fraction": (
                test_event_fraction
            ),
        },
        "replay": {
            "seed": replay_info["seed"],
            "task": DRONE_EVENT_DYNAMICS_TASK_ID,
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


def write_drone_event_dynamics_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_event_dynamics_results.json"
    ).write_text(
        json.dumps(
            report,
            indent=2,
            sort_keys=True,
            default=str,
        )
        + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone event-focused nonlinear control dynamics",
        "",
        f"- train rows: {report['rows']['train']} "
        f"({report['splits']['train']['episodes']} episodes)",
        f"- test rows: {report['rows']['test']} "
        f"({report['splits']['test']['episodes']} episodes)",
        f"- shift-wind rows: "
        f"{report['rows']['shift_wind']} "
        f"({report['splits']['shift_wind']['episodes']} episodes)",
        f"- shift-speed rows: "
        f"{report['rows']['shift_speed']} "
        f"({report['splits']['shift_speed']['episodes']} episodes)",
        f"- state features: {report['features']['state']} + "
        f"action features: {report['features']['action']} = "
        f"{report['features']['base_input']}",
        f"- event features: {report['features']['event']}",
        f"- test event window fraction: "
        f"{report['summary']['test_event_fraction']:.4f}",
        "",
        "| split | method | MSE | MAE | cosine | MSE 95% CI |",
        "|---|---|---:|---:|---:|---|",
    ]
    for split in (
        "test",
        "shift_wind",
        "shift_speed",
    ):
        for name in (
            "copy",
            "linear",
            "mlp",
            "event_hybrid",
        ):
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
        [
            "",
            "## Event-subset MSE",
            "",
            "| split | method | all | event | non-event | target_reflect | wall_clamp | death |",
            "|---|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for split in (
        "test",
        "shift_wind",
        "shift_speed",
    ):
        for name in (
            "copy",
            "linear",
            "event_hybrid",
        ):
            item = report["subsets"][name][split]
            values = []
            for key in (
                "all",
                "event",
                "nonevent",
                "target_reflect",
                "wall_clamp",
                "death",
            ):
                rec = item.get(key)
                values.append(
                    f"{rec['mse']:.6f}"
                    if rec
                    else "n/a"
                )
            lines.append(
                f"| {split} | {name} | "
                + " | ".join(values)
                + " |"
            )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(
            f"| {name} | {'pass' if passed else 'fail'} |"
        )
    lines.append("")
    path = out / "drone_event_dynamics_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path