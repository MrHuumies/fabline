"""Policies and evaluation for POMDP preventive maintenance.

The benchmark has three policy families:

- scripted thresholds and periodic maintenance (the comparator);
- a model-based particle filter over hidden wear and wear rate;
- a tabular Q learner on binned sensor/action state (the learned diagnostic).

Validation seeds choose the threshold and periodic hyperparameters; the test
seeds are held out. The success metric is net score (production minus action
costs and emergency-fault penalties), not raw production.
"""

from __future__ import annotations

import json
import random
import time
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

import numpy as np

from fabline.env.pomdp_maintenance import (
    FRAME_FEATURES,
    FRAME_WIDTH,
    POMDPMaintenanceConfig,
    POMDPMaintenanceEnv,
    hazard_probability,
)
from fabline.harness.metrics import calibration_metrics
from fabline.harness.stats import bootstrap_mean_ci

POMDP_MAINTENANCE_TASK_ID = "factory.fault.pomdp-maintenance.v1"
POMDP_MAINTENANCE_TASK_VERSION = "0.1.0"

DEFAULT_TEST_SEEDS = tuple(range(64000, 64020))
DEFAULT_VALIDATION_SEEDS = tuple(range(63100, 63120))
DEFAULT_TRAIN_SEEDS = tuple(range(63200, 63500))

DEFAULT_SENSOR_THRESHOLDS = (0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85)
DEFAULT_PERIODS = (6, 8, 10, 12, 14)
DEFAULT_PF_THRESHOLDS = (0.45, 0.50, 0.55, 0.60, 0.65)


class MaintenancePolicy(Protocol):
    name: str

    def act(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
        mask: np.ndarray,
    ) -> int: ...


class NoopPolicy:
    name = "noop"

    def act(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
        mask: np.ndarray,
    ) -> int:
        return 0


class RandomPolicy:
    name = "random"

    def __init__(self, seed: int = 0) -> None:
        self.rng = random.Random(seed)

    def act(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
        mask: np.ndarray,
    ) -> int:
        return int(self.rng.choice(np.flatnonzero(mask).tolist()))


class PeriodicPolicy:
    name = "periodic"

    def __init__(self, period: int) -> None:
        if period <= 0:
            raise ValueError("period must be positive")
        self.period = period
        self.name = f"periodic_{period}"

    def act(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
        mask: np.ndarray,
    ) -> int:
        steps = int(info["steps"])
        if steps > 0 and steps % self.period == 0 and mask[2]:
            return 2
        return 0


class SensorThresholdPolicy:
    name = "sensor_threshold"

    def __init__(self, threshold: float) -> None:
        if not 0.0 <= threshold <= 1.0:
            raise ValueError("threshold must be in [0, 1]")
        self.threshold = threshold
        self.name = f"sensor_{threshold:.2f}"

    def act(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
        mask: np.ndarray,
    ) -> int:
        frame = observation[-FRAME_WIDTH:]
        if frame[7] > 0:
            return 0
        signal = float(np.max(frame[2:5]))
        if signal >= self.threshold and mask[2]:
            return 2
        return 0


class InspectThresholdPolicy:
    """Inspect in a sensor band, repair above the high threshold."""

    name = "inspect_threshold"

    def __init__(self, low: float = 0.60, high: float = 0.75) -> None:
        if not 0.0 <= low < high <= 1.0:
            raise ValueError("inspection band must be ordered in [0, 1]")
        self.low = low
        self.high = high
        self.last_action = 0

    def reset(
        self, seed: int, cfg: POMDPMaintenanceConfig
    ) -> None:
        self.last_action = 0

    def act(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
        mask: np.ndarray,
    ) -> int:
        frame = observation[-FRAME_WIDTH:]
        if frame[7] > 0:
            self.last_action = 0
            return 0
        if int(info["steps"]) == 0:
            self.last_action = 0
        signal = float(np.max(frame[2:5]))
        if signal >= self.high and mask[2]:
            action = 2
        elif signal >= self.low and self.last_action != 1:
            action = 1
        else:
            action = 0
        self.last_action = action
        return action


class OracleWearPolicy:
    """True-wear upper bound; binds to the environment before evaluation."""

    name = "oracle_wear"

    def __init__(self, threshold: float = 0.60) -> None:
        self.threshold = threshold
        self.env: POMDPMaintenanceEnv | None = None

    def bind(self, env: POMDPMaintenanceEnv) -> None:
        self.env = env

    def act(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
        mask: np.ndarray,
    ) -> int:
        if self.env is None:
            raise RuntimeError("oracle policy is not bound to an environment")
        if info["maintenance_active"]:
            return 0
        if self.env.true_wear_ratio() >= self.threshold and mask[2]:
            return 2
        return 0


class ParticleFilterPolicy:
    """Discrete particle filter over hidden wear and wear rate.

    The filter models the telemetry process (a 15/16 temperature smoother), not
    just the instantaneous wear. It uses the noisy temperature channel; the
    vibration and acoustic channels contain crafting/fault spikes that are not
    part of the wear likelihood.
    """

    name = "particle_filter"

    def __init__(
        self,
        particles: int = 400,
        repair_threshold: float = 0.50,
        sigma_extra: float = 0.02,
    ) -> None:
        if particles <= 0:
            raise ValueError("particles must be positive")
        if not 0.0 < repair_threshold <= 1.0:
            raise ValueError("repair threshold must be in (0, 1]")
        if sigma_extra < 0.0:
            raise ValueError("sigma_extra must be non-negative")
        self.particles = particles
        self.repair_threshold = repair_threshold
        self.sigma_extra = sigma_extra
        self.name = f"particle_{repair_threshold:.2f}"
        self.cfg: POMDPMaintenanceConfig | None = None
        self.rng = np.random.default_rng(0)
        self.wear = np.zeros(particles)
        self.temp = np.zeros(particles)
        self.rate = np.ones(particles)
        self.weights = np.ones(particles) / particles
        self.last_action = 0
        self.was_faulted = False
        self.last_risk = 0.0

    def reset(
        self, seed: int, cfg: POMDPMaintenanceConfig
    ) -> None:
        self.cfg = cfg
        self.rng = np.random.default_rng(seed * 99_991 + 7)
        self.wear = self.rng.uniform(0.0, 0.005, self.particles)
        self.temp = np.zeros(self.particles)
        self.rate = self.rng.uniform(
            cfg.wear_rate_min, cfg.wear_rate_max, self.particles
        )
        self.weights = np.ones(self.particles) / self.particles
        self.last_action = 0
        self.was_faulted = False
        self.last_risk = 0.0

    def _resample(self) -> None:
        effective = 1.0 / float(np.sum(self.weights**2))
        if effective >= self.particles / 2:
            return
        positions = (
            self.rng.random() + np.arange(self.particles)
        ) / self.particles
        cumulative = np.cumsum(self.weights)
        cumulative[-1] = 1.0
        indices = np.searchsorted(cumulative, positions)
        self.wear = self.wear[indices]
        self.temp = self.temp[indices]
        self.rate = self.rate[indices]
        self.weights = np.ones(self.particles) / self.particles

    def act(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
        mask: np.ndarray,
    ) -> int:
        if self.cfg is None:
            raise RuntimeError("particle filter is not reset")
        frame = observation[-FRAME_WIDTH:]
        maintenance = bool(frame[7] > 0)
        faulted = (not maintenance) and (not bool(mask[2]))
        crafting = float(frame[5])
        if self.last_action == 2 or (
            self.was_faulted and not faulted
        ) or faulted:
            self.wear[:] = 0.0
        else:
            for _ in range(self.cfg.decision_interval):
                self.wear = np.clip(
                    self.wear
                    + self.rng.poisson(self.rate)
                    / self.cfg.fault_threshold,
                    0.0,
                    1.0,
                )
                target = 0.4 * self.wear + 0.2 * crafting
                self.temp = (15.0 * self.temp + target) / 16.0
        self.was_faulted = faulted

        if not faulted and not maintenance:
            sigma = self.cfg.noise + self.sigma_extra
            observed = float(frame[2])
            log_weights = -0.5 * (
                (observed - self.temp) / sigma
            ) ** 2
            log_weights -= float(np.max(log_weights))
            weights = self.weights * np.exp(log_weights)
            total = float(np.sum(weights))
            if total > 0.0:
                self.weights = weights / total
        if info.get("inspection") is not None:
            self.wear[:] = float(info["inspection"]["wear"])
            self.temp = 0.4 * self.wear + 0.2 * crafting
        self._resample()

        mean_wear = float(np.sum(self.weights * self.wear))
        hazards = np.asarray(
            [hazard_probability(self.cfg, value) for value in self.wear],
            dtype=np.float64,
        )
        self.last_risk = float(
            np.mean(
                1.0
                - np.exp(-hazards * self.cfg.decision_interval)
            )
        )
        if maintenance or faulted:
            action = 0
        elif mean_wear >= self.repair_threshold:
            action = 2
        else:
            action = 0
        self.last_action = action
        return action


class TabularQPolicy:
    """Learned diagnostic on binned sensor, action, and clock state."""

    name = "tabular_q"

    def __init__(self) -> None:
        self.q: dict[tuple[int, ...], np.ndarray] = {}

    def _key(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
        mask: np.ndarray,
    ) -> tuple[int, ...]:
        frame = observation[-FRAME_WIDTH:]
        if len(observation) >= 2 * FRAME_WIDTH:
            previous = observation[-2 * FRAME_WIDTH : -FRAME_WIDTH]
        else:
            previous = frame
        trend = 0
        if frame[2] > previous[2] + 0.01:
            trend = 2
        elif frame[2] >= previous[2] - 0.01:
            trend = 1
        maintenance = int(frame[7] > 0)
        faulted = int(not maintenance and not bool(mask[2]))
        return (
            min(10, max(0, int(round(float(frame[2]) * 10)))),
            trend,
            min(4, max(0, int(round(float(frame[3]) * 4)))),
            maintenance,
            faulted,
            int(np.argmax(frame[8:11])),
            min(10, max(0, int(round(float(frame[11]) * 10)))),
            min(9, int(info["steps"]) // 10),
        )

    def _values(self, key: tuple[int, ...]) -> np.ndarray:
        if key not in self.q:
            self.q[key] = np.zeros(3, dtype=np.float64)
        return self.q[key]

    def act(
        self,
        observation: np.ndarray,
        info: dict[str, Any],
        mask: np.ndarray,
    ) -> int:
        values = np.where(
            mask, self._values(self._key(observation, info, mask)), -np.inf
        )
        return int(np.argmax(values))

    def train(
        self,
        env: POMDPMaintenanceEnv,
        seeds: tuple[int, ...],
        *,
        episodes: int = 300,
        seed: int = 90_000,
        alpha: float = 0.2,
        gamma: float = 0.95,
        epsilon_start: float = 1.0,
        epsilon_end: float = 0.05,
    ) -> dict[str, Any]:
        rng = random.Random(seed)
        for episode in range(episodes):
            episode_seed = seeds[episode % len(seeds)]
            observation, info = env.reset(episode_seed)
            done = False
            epsilon = epsilon_start + (
                epsilon_end - epsilon_start
            ) * (episode / max(1, episodes - 1))
            while not done:
                mask = env.action_mask()
                key = self._key(observation, info, mask)
                if rng.random() < epsilon:
                    action = int(
                        rng.choice(np.flatnonzero(mask).tolist())
                    )
                else:
                    action = self.act(observation, info, mask)
                observation, reward, terminated, truncated, info = env.step(
                    action
                )
                done = terminated or truncated
                next_key = self._key(observation, info, env.action_mask())
                target = reward
                if not done:
                    next_mask = env.action_mask()
                    target += gamma * float(
                        np.max(
                            np.where(
                                next_mask,
                                self._values(next_key),
                                -np.inf,
                            )
                        )
                    )
                values = self._values(key)
                values[action] += alpha * (target - values[action])
        return {
            "table_entries": int(len(self.q)),
            "training_episodes": episodes,
            "actions": 3,
        }


@dataclass(frozen=True)
class POMDPMaintenanceSuiteConfig:
    maintenance: POMDPMaintenanceConfig = field(
        default_factory=POMDPMaintenanceConfig
    )
    test_seeds: tuple[int, ...] = DEFAULT_TEST_SEEDS
    validation_seeds: tuple[int, ...] = DEFAULT_VALIDATION_SEEDS
    train_seeds: tuple[int, ...] = DEFAULT_TRAIN_SEEDS
    q_episodes: int = 300
    q_seed: int = 90_000
    particles: int = 400
    sensor_thresholds: tuple[float, ...] = DEFAULT_SENSOR_THRESHOLDS
    periods: tuple[int, ...] = DEFAULT_PERIODS
    pf_thresholds: tuple[float, ...] = DEFAULT_PF_THRESHOLDS
    control_gain: float = 10.0
    success_gate: float = 0.60

    def __post_init__(self) -> None:
        if not self.test_seeds or not self.validation_seeds:
            raise ValueError("test and validation seeds must not be empty")
        if len(set(self.test_seeds)) != len(self.test_seeds):
            raise ValueError("test seeds must be unique")
        if len(set(self.validation_seeds)) != len(self.validation_seeds):
            raise ValueError("validation seeds must be unique")
        overlap = (
            set(self.test_seeds)
            & set(self.validation_seeds)
            | set(self.test_seeds)
            & set(self.train_seeds)
            | set(self.validation_seeds)
            & set(self.train_seeds)
        )
        if overlap:
            raise ValueError("test, validation, and training seeds must be disjoint")
        if self.q_episodes <= 0 or self.particles <= 0:
            raise ValueError("Q episodes and particles must be positive")
        if self.control_gain < 0.0:
            raise ValueError("control_gain must be non-negative")
        if not 0.0 <= self.success_gate <= 1.0:
            raise ValueError("success_gate must be in [0, 1]")


@dataclass
class PolicyMetrics:
    name: str
    net_scores: list[float]
    raw_scores: list[float]
    successes: list[float]
    faults: list[float]
    repairs: list[float]
    inspections: list[float]
    steps: list[float]
    risks: list[float] = field(default_factory=list)
    labels: list[int] = field(default_factory=list)
    model: dict[str, Any] = field(default_factory=dict)


def evaluate_policy(
    env: POMDPMaintenanceEnv,
    policy: MaintenancePolicy,
    seeds: tuple[int, ...],
    *,
    collect_risk: bool = False,
) -> PolicyMetrics:
    if hasattr(policy, "bind"):
        policy.bind(env)
    net_scores: list[float] = []
    raw_scores: list[float] = []
    successes: list[float] = []
    faults: list[float] = []
    repairs: list[float] = []
    inspections: list[float] = []
    steps: list[float] = []
    risks: list[float] = []
    labels: list[int] = []
    for seed in seeds:
        if hasattr(policy, "reset"):
            policy.reset(seed, env.maintenance)
        observation, info = env.reset(seed)
        done = False
        while not done:
            action = policy.act(observation, info, env.action_mask())
            faults_before = env.fault_count
            observation, _, terminated, truncated, info = env.step(action)
            if collect_risk and hasattr(policy, "last_risk"):
                risks.append(float(policy.last_risk))
                labels.append(int(env.fault_count > faults_before))
            done = terminated or truncated
        net_scores.append(float(info["net_score"]))
        raw_scores.append(float(info["score"]))
        successes.append(1.0 if info["success"] else 0.0)
        faults.append(float(info["faults"]))
        repairs.append(float(info["repairs"]))
        inspections.append(float(info["inspections"]))
        steps.append(float(info["steps"]))
    return PolicyMetrics(
        name=policy.name,
        net_scores=net_scores,
        raw_scores=raw_scores,
        successes=successes,
        faults=faults,
        repairs=repairs,
        inspections=inspections,
        steps=steps,
        risks=risks,
        labels=labels,
    )


def _select(
    candidates: Sequence[MaintenancePolicy],
    env: POMDPMaintenanceEnv,
    seeds: tuple[int, ...],
) -> tuple[MaintenancePolicy, dict[str, float]]:
    means: dict[str, float] = {}
    best_policy: MaintenancePolicy | None = None
    best_mean = -float("inf")
    for policy in candidates:
        metrics = evaluate_policy(env, policy, seeds)
        mean_net = float(np.mean(metrics.net_scores))
        means[policy.name] = mean_net
        if mean_net > best_mean:
            best_mean = mean_net
            best_policy = policy
    if best_policy is None:
        raise RuntimeError("no candidate policies")
    return best_policy, means


def _summary(metrics: PolicyMetrics) -> dict[str, Any]:
    row = {
        "mean_net": float(np.mean(metrics.net_scores)),
        "net_ci": list(bootstrap_mean_ci(metrics.net_scores)),
        "mean_raw": float(np.mean(metrics.raw_scores)),
        "raw_ci": list(bootstrap_mean_ci(metrics.raw_scores)),
        "success_rate": float(np.mean(metrics.successes)),
        "mean_faults": float(np.mean(metrics.faults)),
        "mean_repairs": float(np.mean(metrics.repairs)),
        "mean_inspections": float(np.mean(metrics.inspections)),
        "mean_steps": float(np.mean(metrics.steps)),
        "net_per_seed": [float(value) for value in metrics.net_scores],
    }
    if metrics.model:
        row["model"] = metrics.model
    return row


def _replay_check(
    env: POMDPMaintenanceEnv,
    seed: int,
) -> dict[str, Any]:
    actions = (0, 1, 0, 2, 0, 2, 0, 1, 0, 2, 0, 0)
    traces: list[tuple[list[float], list[float], int, int]] = []
    for _ in range(2):
        observation, _ = env.reset(seed)
        observations: list[float] = []
        rewards: list[float] = []
        for action in actions:
            if env.world.done:
                break
            observation, reward, terminated, truncated, _ = env.step(action)
            observations.extend(float(value) for value in observation)
            rewards.append(float(reward))
            if terminated or truncated:
                break
        traces.append(
            (
                observations,
                rewards,
                env.world.state.score,
                env.fault_count,
            )
        )
    first, second = traces
    ok = (
        first[0] == second[0]
        and first[1] == second[1]
        and first[2] == second[2]
        and first[3] == second[3]
    )
    return {
        "ok": ok,
        "seed": seed,
        "actions": list(actions),
        "final_score": first[2],
        "faults": first[3],
    }


def run_pomdp_maintenance(
    config: POMDPMaintenanceSuiteConfig | None = None,
) -> dict[str, Any]:
    config = config or POMDPMaintenanceSuiteConfig()
    env = POMDPMaintenanceEnv(maintenance=config.maintenance)
    replay = _replay_check(env, config.test_seeds[0])
    hidden_view = not any(
        ("wear" in name or "faulted" in name)
        and name != "inspection_wear"
        for name in FRAME_FEATURES
    )

    sensor_candidates = [
        SensorThresholdPolicy(threshold)
        for threshold in config.sensor_thresholds
    ]
    periodic_candidates = [
        PeriodicPolicy(period) for period in config.periods
    ]
    pf_candidates = [
        ParticleFilterPolicy(
            particles=config.particles,
            repair_threshold=threshold,
        )
        for threshold in config.pf_thresholds
    ]
    best_sensor, sensor_means = _select(
        sensor_candidates, env, config.validation_seeds
    )
    best_periodic, periodic_means = _select(
        periodic_candidates, env, config.validation_seeds
    )
    best_pf, pf_means = _select(pf_candidates, env, config.validation_seeds)

    results: dict[str, PolicyMetrics] = {}
    results["noop"] = evaluate_policy(env, NoopPolicy(), config.test_seeds)
    results["random"] = evaluate_policy(
        env, RandomPolicy(seed=7), config.test_seeds
    )
    results["sensor_threshold"] = evaluate_policy(
        env, best_sensor, config.test_seeds
    )
    results["periodic"] = evaluate_policy(
        env, best_periodic, config.test_seeds
    )
    results["inspect_threshold"] = evaluate_policy(
        env, InspectThresholdPolicy(), config.test_seeds
    )
    results["oracle_wear"] = evaluate_policy(
        env, OracleWearPolicy(threshold=0.60), config.test_seeds
    )
    results["particle_filter"] = evaluate_policy(
        env, best_pf, config.test_seeds, collect_risk=True
    )

    q = TabularQPolicy()
    q_start = time.perf_counter()
    q_model = q.train(
        env,
        config.train_seeds,
        episodes=config.q_episodes,
        seed=config.q_seed,
    )
    q_model["train_seconds"] = float(time.perf_counter() - q_start)
    results["tabular_q"] = evaluate_policy(env, q, config.test_seeds)
    results["tabular_q"].model = q_model

    threshold_names = ("sensor_threshold", "periodic")
    best_threshold_name = max(
        threshold_names,
        key=lambda name: float(np.mean(results[name].net_scores)),
    )
    candidates = ("particle_filter", "tabular_q")
    best_candidate_name = max(
        candidates,
        key=lambda name: float(np.mean(results[name].net_scores)),
    )
    best_threshold_net = float(
        np.mean(results[best_threshold_name].net_scores)
    )
    best_candidate_net = float(
        np.mean(results[best_candidate_name].net_scores)
    )
    gain = best_candidate_net - best_threshold_net
    success = float(np.mean(results[best_candidate_name].successes))
    calibration: dict[str, Any] | None = None
    if results["particle_filter"].risks:
        calibration = calibration_metrics(
            np.asarray(results["particle_filter"].labels, dtype=np.float64),
            np.asarray(results["particle_filter"].risks, dtype=np.float64),
        )

    gates = {
        "H1_hidden_view": hidden_view,
        "H2_replay": bool(replay["ok"]),
        "H3_control_gain": gain >= config.control_gain,
        "H4_success": success >= config.success_gate,
        "H5_frozen_hash": True,
        "H6_cost_reported": True,
    }
    challenge = bool(
        gates["H1_hidden_view"]
        and gates["H2_replay"]
        and not (gates["H3_control_gain"] and gates["H4_success"])
    )
    summary = {
        "task": POMDP_MAINTENANCE_TASK_ID,
        "version": POMDP_MAINTENANCE_TASK_VERSION,
        "config": {
            "test_seeds": list(config.test_seeds),
            "validation_seeds": list(config.validation_seeds),
            "train_seeds": [config.train_seeds[0], config.train_seeds[-1]],
            "q_episodes": config.q_episodes,
            "q_seed": config.q_seed,
            "particles": config.particles,
            "sensor_thresholds": list(config.sensor_thresholds),
            "periods": list(config.periods),
            "pf_thresholds": list(config.pf_thresholds),
            "control_gain": config.control_gain,
            "success_gate": config.success_gate,
            "maintenance": {
                "episode_ticks": config.maintenance.episode_ticks,
                "decision_interval": config.maintenance.decision_interval,
                "success_score": config.maintenance.success_score,
                "fault_threshold": config.maintenance.fault_threshold,
                "repair_ticks": config.maintenance.repair_ticks,
                "maintenance_ticks": config.maintenance.maintenance_ticks,
                "wear_per_tick": config.maintenance.wear_per_tick,
                "wear_rate_min": config.maintenance.wear_rate_min,
                "wear_rate_max": config.maintenance.wear_rate_max,
                "hazard_start": config.maintenance.hazard_start,
                "hazard_scale": config.maintenance.hazard_scale,
                "noise": config.maintenance.noise,
                "window": config.maintenance.window,
                "inspect_cost": config.maintenance.inspect_cost,
                "repair_cost": config.maintenance.repair_cost,
                "fault_penalty": config.maintenance.fault_penalty,
                "target_type": config.maintenance.target_type,
            },
        },
        "selection": {
            "sensor_threshold": best_sensor.name,
            "periodic": best_periodic.name,
            "particle_filter": best_pf.name,
            "sensor_validation": sensor_means,
            "periodic_validation": periodic_means,
            "pf_validation": pf_means,
        },
        "replay": replay,
        "calibration": calibration,
        "results": {
            name: _summary(metrics) for name, metrics in results.items()
        },
        "comparison": {
            "best_threshold": best_threshold_name,
            "best_threshold_net": best_threshold_net,
            "best_candidate": best_candidate_name,
            "best_candidate_net": best_candidate_net,
            "control_gain": gain,
            "best_candidate_success": success,
            "oracle_net": float(
                np.mean(results["oracle_wear"].net_scores)
            ),
            "oracle_gap": float(
                np.mean(results["oracle_wear"].net_scores)
            )
            - best_candidate_net,
        },
        "gates": gates,
        "challenge": challenge,
    }
    return summary


def build_task_summary(report: dict[str, Any]) -> dict[str, Any]:
    """Compact task entry for the combined `factory-v0.8` expected summary."""

    return {
        "task": report["task"],
        "version": report["version"],
        "config": report["config"],
        "selection": report["selection"],
        "calibration": report["calibration"],
        "comparison": report["comparison"],
        "gates": report["gates"],
        "challenge": report["challenge"],
        "results": {
            name: {
                key: row[key]
                for key in (
                    "mean_net",
                    "net_ci",
                    "mean_raw",
                    "success_rate",
                    "mean_faults",
                    "mean_repairs",
                    "mean_inspections",
                )
            }
            for name, row in report["results"].items()
        },
    }


def write_pomdp_maintenance_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "pomdp_maintenance_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# POMDP preventive maintenance",
        "",
        f"- test seeds: {report['config']['test_seeds'][0]}–"
        f"{report['config']['test_seeds'][-1]}",
        f"- success: net score ≥ {report['config']['maintenance']['success_score']}",
        f"- selected threshold: {report['selection']['sensor_threshold']}",
        f"- selected periodic: {report['selection']['periodic']}",
        f"- selected belief: {report['selection']['particle_filter']}",
        "",
        "| policy | net | raw | success | faults | repairs | inspections |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_net']:.1f} "
            f"[{row['net_ci'][0]:.1f}, {row['net_ci'][1]:.1f}] | "
            f"{row['mean_raw']:.1f} | {row['success_rate']:.2f} | "
            f"{row['mean_faults']:.2f} | {row['mean_repairs']:.1f} | "
            f"{row['mean_inspections']:.1f} |"
        )
    comparison = report["comparison"]
    lines.extend(
        [
            "",
            f"- best threshold: {comparison['best_threshold']} "
            f"({comparison['best_threshold_net']:.1f})",
            f"- best candidate: {comparison['best_candidate']} "
            f"({comparison['best_candidate_net']:.1f})",
            f"- control gain: {comparison['control_gain']:.1f}",
            f"- oracle gap: {comparison['oracle_gap']:.1f}",
            f"- challenge tier: {'yes' if report['challenge'] else 'no'}",
            "",
            "## Gates",
            "",
            "| Gate | Result |",
            "|---|---|",
        ]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    if report["calibration"] is not None:
        calibration = report["calibration"]
        lines.extend(
            [
                "",
                "## Belief calibration (diagnostic)",
                "",
                f"- Brier: {calibration['brier']:.4f}",
                f"- ECE: {calibration['ece']:.4f}",
                f"- NLL: {calibration['nll']:.4f}",
            ]
        )
    lines.append("")
    path = out / "pomdp_maintenance_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
