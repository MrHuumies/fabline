"""POMDP preventive maintenance with hidden wear and noisy sensors.

The canonical factory state keeps the target machine's wear, but the agent sees
only a noisy sensor window. The task layer ramps the hidden wear, samples a
seeded onset hazard, and exposes continue/inspect/repair. The default world and
the deterministic fault mechanic are unchanged.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Any

import numpy as np

from fabline.worlds.factory.config import FactoryConfig
from fabline.worlds.factory.faults import FaultConfig
from fabline.worlds.factory.generator import SCENARIOS
from fabline.worlds.factory.state import Entity, EntityType
from fabline.worlds.factory.world import FactoryWorld

POMDP_MAINTENANCE_TASK_ID = "factory.fault.pomdp-maintenance.v1"
POMDP_MAINTENANCE_TASK_VERSION = "0.1.0"

ACTION_NAMES = ("continue", "inspect", "repair")
N_ACTIONS = len(ACTION_NAMES)

# One observation frame. The three sensor channels are the only hidden-wear
# proxies; the action and inspection fields tell the policy what it just did.
FRAME_FEATURES = (
    "tick_norm",
    "score_norm",
    "temperature",
    "vibration",
    "acoustic",
    "crafting",
    "maintenance_remaining",
    "maintenance_active",
    "action_continue",
    "action_inspect",
    "action_repair",
    "inspection_wear",
    "inspection_active",
    "frame_valid",
)
FRAME_WIDTH = len(FRAME_FEATURES)
SENSOR_INDICES = (2, 3, 4)


@dataclass(frozen=True)
class POMDPMaintenanceConfig:
    episode_ticks: int = 500
    decision_interval: int = 10
    success_score: int = 180
    fault_threshold: int = 100
    repair_ticks: int = 60
    maintenance_ticks: int = 10
    wear_per_tick: int = 0
    wear_rate_min: float = 0.5
    wear_rate_max: float = 1.5
    hazard_start: float = 0.60
    hazard_scale: float = 0.02
    noise: float = 0.10
    window: int = 4
    inspect_cost: float = 1.0
    repair_cost: float = 5.0
    fault_penalty: float = 40.0
    target_type: str = "furnace"

    def __post_init__(self) -> None:
        if self.episode_ticks <= 0 or self.decision_interval <= 0:
            raise ValueError("episode and decision ticks must be positive")
        if self.success_score < 0:
            raise ValueError("success_score must be non-negative")
        if self.fault_threshold <= 0:
            raise ValueError("fault_threshold must be positive")
        if self.repair_ticks <= 0 or self.maintenance_ticks <= 0:
            raise ValueError("repair and maintenance ticks must be positive")
        if self.wear_per_tick < 0:
            raise ValueError("wear_per_tick must be non-negative")
        if not 0.0 < self.wear_rate_min <= self.wear_rate_max:
            raise ValueError("wear rate range must be positive and ordered")
        if not 0.0 <= self.hazard_start < 1.0:
            raise ValueError("hazard_start must be in [0, 1)")
        if self.hazard_scale < 0.0:
            raise ValueError("hazard_scale must be non-negative")
        if self.noise < 0.0:
            raise ValueError("noise must be non-negative")
        if self.window <= 0:
            raise ValueError("window must be positive")
        if (
            self.inspect_cost < 0.0
            or self.repair_cost < 0.0
            or self.fault_penalty < 0.0
        ):
            raise ValueError("action costs and fault penalty must be non-negative")
        if self.target_type not in ("furnace", "assembler", "miner"):
            raise ValueError("target_type must be furnace, assembler, or miner")


def _factory_config(cfg: POMDPMaintenanceConfig) -> FactoryConfig:
    return FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=cfg.episode_ticks,
        decision_interval=cfg.decision_interval,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
        emit_events=True,
    )


def _fault_config(cfg: POMDPMaintenanceConfig) -> FaultConfig:
    # Deterministic wear is disabled: the task layer owns the hidden ramp and
    # the stochastic onset. The world still owns downtime and auto-repair.
    return FaultConfig(
        enabled=True,
        wear_per_craft=0,
        miner_wear_per_ore=0,
        fault_threshold=cfg.fault_threshold,
        repair_ticks=cfg.repair_ticks,
        maintenance_ticks=cfg.maintenance_ticks,
    )


def hazard_probability(
    cfg: POMDPMaintenanceConfig, wear_ratio: float
) -> float:
    """Per-tick fault probability at a given hidden wear ratio."""

    if wear_ratio <= cfg.hazard_start:
        return 0.0
    span = max(1e-9, 1.0 - cfg.hazard_start)
    return cfg.hazard_scale * (wear_ratio - cfg.hazard_start) / span


def _target_entity(world: FactoryWorld, target_type: str) -> Entity:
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


class POMDPMaintenanceEnv:
    """Continue, inspect, or repair one machine with hidden wear."""

    n_actions = N_ACTIONS
    ACTION_NAMES = ACTION_NAMES

    def __init__(
        self,
        config: FactoryConfig | None = None,
        maintenance: POMDPMaintenanceConfig | None = None,
    ) -> None:
        self.maintenance = maintenance or POMDPMaintenanceConfig()
        self.config = config or _factory_config(self.maintenance)
        if self.maintenance.episode_ticks != self.config.ticks_per_episode:
            raise ValueError(
                "maintenance.episode_ticks must equal config.ticks_per_episode"
            )
        if not self.config.starter_line:
            raise ValueError("POMDP maintenance requires a starter line")
        self.faults = _fault_config(self.maintenance)
        self.world = FactoryWorld(self.config, self.faults)
        self.target = _target_entity(self.world, self.maintenance.target_type)
        self._window: deque[np.ndarray] = deque(
            maxlen=self.maintenance.window
        )
        self.reset(0)

    # -- lifecycle ------------------------------------------------------

    def reset(self, seed: int = 0) -> tuple[np.ndarray, dict[str, Any]]:
        self.world.reset(seed, SCENARIOS["gear"])
        self.target = _target_entity(self.world, self.maintenance.target_type)
        self.seed = seed
        self._wear_rng = np.random.default_rng(seed * 7_919 + 3)
        self.wear_rate = float(
            self._wear_rng.uniform(
                self.maintenance.wear_rate_min,
                self.maintenance.wear_rate_max,
            )
        )
        self._hazard_rng = np.random.default_rng(seed * 104_729 + 17)
        self._noise_rng = np.random.default_rng(seed * 1_000_003 + 29)
        self._window.clear()
        self._window.append(self._frame(action=0, inspection=None))
        self.total_reward = 0.0
        self.repairs = 0
        self.inspections = 0
        self.fault_count = 0
        self.penalty = 0.0
        self.steps = 0
        self.last_action = "continue"
        self.last_reward = 0.0
        return self._observation(), self._info(None)

    # -- actions --------------------------------------------------------

    def action_mask(self) -> np.ndarray:
        target = self.target
        repair_legal = (
            not target.faulted and target.maintenance_remaining == 0
        )
        return np.asarray([True, True, repair_legal], dtype=bool)

    def step(
        self,
        action: int,
    ) -> tuple[np.ndarray, float, bool, bool, dict[str, Any]]:
        if action < 0 or action >= self.n_actions:
            raise ValueError(f"action {action} is outside the action space")
        mask = self.action_mask()
        legal = bool(mask[action])
        target = self.target
        inspection: dict[str, Any] | None = None
        action_cost = 0.0

        if action == 1:
            inspection = {
                "wear": min(
                    1.0, target.wear / max(1, self.maintenance.fault_threshold)
                ),
                "faulted": bool(target.faulted),
                "maintenance": int(target.maintenance_remaining),
            }
            self.inspections += 1
            action_cost += self.maintenance.inspect_cost
        elif action == 2 and legal:
            self.world.maintain_entity(target)
            self.repairs += 1
            action_cost += self.maintenance.repair_cost

        score_before = self.world.state.score
        penalty_before = self.penalty
        self._run_interval()
        penalty = self.penalty - penalty_before
        reward = (
            float(self.world.state.score - score_before)
            - action_cost
            - penalty
        )
        self.total_reward += reward
        self.steps += 1
        self.last_action = self.ACTION_NAMES[action]
        self.last_reward = reward
        self._window.append(self._frame(action=action, inspection=inspection))
        info = self._info(inspection)
        info["illegal"] = not legal
        info["last_action"] = self.last_action
        info["last_reward"] = self.last_reward
        return (
            self._observation(),
            reward,
            self.world.done,
            False,
            info,
        )

    def _run_interval(self) -> None:
        target = self.target
        threshold = max(1, self.maintenance.fault_threshold)
        for _ in range(self.maintenance.decision_interval):
            if self.world.done:
                break
            if not target.faulted and target.maintenance_remaining == 0:
                step = self.maintenance.wear_per_tick + int(
                    self._wear_rng.poisson(self.wear_rate)
                )
                target.wear = min(threshold, target.wear + step)
                ratio = target.wear / threshold
                probability = self._hazard(ratio)
                if (
                    probability > 0.0
                    and float(self._hazard_rng.random()) < probability
                ):
                    self.world.fail_entity(target)
                    self.fault_count += 1
                    self.penalty += self.maintenance.fault_penalty
            self.world.tick()

    def _hazard(self, wear_ratio: float) -> float:
        return hazard_probability(self.maintenance, wear_ratio)

    # -- observation ----------------------------------------------------

    def _frame(
        self,
        action: int,
        inspection: dict[str, Any] | None,
    ) -> np.ndarray:
        cfg = self.maintenance
        target = self.target
        sensor_noise = self._noise_rng.normal(
            0.0, cfg.noise, size=len(SENSOR_INDICES)
        )
        sensors = (
            target.temperature / 100.0,
            target.vibration / 100.0,
            target.acoustic / 100.0,
        )
        noisy = np.clip(
            np.asarray(sensors, dtype=np.float32)
            + np.asarray(sensor_noise, dtype=np.float32),
            0.0,
            1.0,
        )
        action_one_hot = [0.0, 0.0, 0.0]
        action_one_hot[action] = 1.0
        inspection_wear = (
            float(inspection["wear"]) if inspection is not None else 0.0
        )
        inspection_active = 1.0 if inspection is not None else 0.0
        values = [
            self.world.state.tick / max(1, cfg.episode_ticks),
            self.world.state.score / 1000.0,
            float(noisy[0]),
            float(noisy[1]),
            float(noisy[2]),
            1.0 if target.craft_progress > 0 else 0.0,
            target.maintenance_remaining / max(1, cfg.maintenance_ticks),
            1.0 if target.maintenance_remaining > 0 else 0.0,
            *action_one_hot,
            inspection_wear,
            inspection_active,
            1.0,
        ]
        return np.asarray(values, dtype=np.float32)

    def _observation(self) -> np.ndarray:
        frames = list(self._window)
        missing = self.maintenance.window - len(frames)
        padding = [
            np.zeros(FRAME_WIDTH, dtype=np.float32) for _ in range(missing)
        ]
        return np.concatenate([*padding, *frames]).astype(np.float32)

    def latest_frame(self, observation: np.ndarray) -> np.ndarray:
        return observation[-FRAME_WIDTH:]

    # -- public diagnostics --------------------------------------------

    def true_wear_ratio(self) -> float:
        return min(
            1.0,
            self.target.wear / max(1, self.maintenance.fault_threshold),
        )

    def true_faulted(self) -> bool:
        return bool(self.target.faulted)

    def _info(
        self, inspection: dict[str, Any] | None
    ) -> dict[str, Any]:
        target = self.target
        return {
            "score": self.world.state.score,
            "tick": self.world.state.tick,
            "maintenance_remaining": int(target.maintenance_remaining),
            "maintenance_active": target.maintenance_remaining > 0,
            "repairs": self.repairs,
            "inspections": self.inspections,
            "faults": self.fault_count,
            "penalty": self.penalty,
            "steps": self.steps,
            "net_score": self.total_reward,
            "total_reward": self.total_reward,
            "last_action": self.last_action,
            "last_reward": self.last_reward,
            "inspection": inspection,
            "success": (
                self.total_reward >= self.maintenance.success_score
            ),
        }
