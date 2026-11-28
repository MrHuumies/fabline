from __future__ import annotations

from dataclasses import replace

import numpy as np

from fabline.env.pomdp_maintenance import (
    FRAME_FEATURES,
    FRAME_WIDTH,
    POMDPMaintenanceConfig,
    POMDPMaintenanceEnv,
    hazard_probability,
)
from fabline.harness.pomdp_maintenance import (
    POMDPMaintenanceSuiteConfig,
    run_pomdp_maintenance,
)
from fabline.worlds.factory.config import FactoryConfig
from fabline.worlds.factory.faults import FaultConfig
from fabline.worlds.factory.generator import SCENARIOS
from fabline.worlds.factory.world import FactoryWorld


def test_frame_has_no_unconditional_wear_or_fault_channel() -> None:
    assert "inspection_wear" in FRAME_FEATURES
    for name in FRAME_FEATURES:
        if name == "inspection_wear":
            continue
        assert "wear" not in name
        assert "faulted" not in name


def test_reset_observation_shape_and_mask() -> None:
    cfg = POMDPMaintenanceConfig()
    env = POMDPMaintenanceEnv(maintenance=cfg)
    observation, info = env.reset(64000)
    assert observation.shape == (cfg.window * FRAME_WIDTH,)
    assert env.action_mask().tolist() == [True, True, True]
    assert info["maintenance_active"] is False
    assert info["inspection"] is None
    latest = observation[-FRAME_WIDTH:]
    assert latest[-1] == 1.0


def test_inspect_reveals_true_wear_only_on_inspect_step() -> None:
    env = POMDPMaintenanceEnv(
        maintenance=POMDPMaintenanceConfig(success_score=0)
    )
    observation, _ = env.reset(64001)
    env.target.wear = 42
    observation, _, _, _, info = env.step(1)
    assert info["inspection"] is not None
    assert abs(info["inspection"]["wear"] - 0.42) < 1e-9
    latest = observation[-FRAME_WIDTH:]
    assert latest[FRAME_FEATURES.index("inspection_active")] == 1.0
    assert latest[FRAME_FEATURES.index("inspection_wear")] == 0.42
    _, _, _, _, info = env.step(0)
    assert info["inspection"] is None
    assert int(info["inspections"]) == 1


def test_repair_starts_and_completes_planned_maintenance() -> None:
    cfg = POMDPMaintenanceConfig(success_score=0)
    env = POMDPMaintenanceEnv(maintenance=cfg)
    env.reset(64002)
    env.target.wear = 50
    _, _, _, _, info = env.step(2)
    assert int(info["repairs"]) == 1
    # The 10-tick decision interval covers the 10-tick maintenance.
    assert env.target.maintenance_remaining == 0
    assert env.target.wear == 0


def test_same_seed_and_actions_replay() -> None:
    cfg = POMDPMaintenanceConfig(success_score=0)
    env = POMDPMaintenanceEnv(maintenance=cfg)
    actions = (0, 1, 0, 2, 0, 0, 1, 2, 0, 0)
    traces = []
    for _ in range(2):
        observation, _ = env.reset(64003)
        observations = [observation.copy()]
        rewards = []
        for action in actions:
            observation, reward, terminated, truncated, _ = env.step(action)
            observations.append(observation.copy())
            rewards.append(reward)
            if terminated or truncated:
                break
        traces.append(
            (
                np.concatenate(observations),
                np.asarray(rewards),
                env.world.state.score,
                env.fault_count,
            )
        )
    first, second = traces
    assert np.array_equal(first[0], second[0])
    assert np.array_equal(first[1], second[1])
    assert first[2] == second[2]
    assert first[3] == second[3]


def test_hazard_starts_above_wear_threshold() -> None:
    cfg = POMDPMaintenanceConfig()
    assert hazard_probability(cfg, 0.0) == 0.0
    assert hazard_probability(cfg, cfg.hazard_start) == 0.0
    assert hazard_probability(cfg, 0.8) > 0.0
    assert hazard_probability(cfg, 1.0) == cfg.hazard_scale


def test_task_layer_fault_injection_and_mask() -> None:
    cfg = replace(
        POMDPMaintenanceConfig(success_score=0),
        hazard_start=0.0,
        hazard_scale=1.0,
    )
    env = POMDPMaintenanceEnv(maintenance=cfg)
    env.reset(64004)
    env.target.wear = cfg.fault_threshold - 1
    env.step(0)
    assert env.fault_count >= 1
    assert env.true_faulted()
    assert env.action_mask().tolist() == [True, True, False]


def test_default_world_hash_is_unchanged_by_task_layer() -> None:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=100,
        decision_interval=10,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
    )

    def default_hash() -> str:
        world = FactoryWorld(config, FaultConfig(enabled=False))
        world.reset(64005, SCENARIOS["gear"])
        world.run_ticks(20)
        return world.state_hash()

    before = default_hash()
    env = POMDPMaintenanceEnv(maintenance=POMDPMaintenanceConfig())
    env.reset(64005)
    for action in (0, 1, 0, 2, 0):
        env.step(action)
    after = default_hash()
    assert before == after


def test_pomdp_harness_smoke() -> None:
    cfg = POMDPMaintenanceSuiteConfig(
        test_seeds=(64010, 64011),
        validation_seeds=(64110, 64111),
        train_seeds=(64210, 64211),
        q_episodes=2,
        particles=50,
        sensor_thresholds=(0.60, 0.70),
        periods=(6, 8),
        pf_thresholds=(0.45, 0.50),
    )
    report = run_pomdp_maintenance(cfg)
    assert report["gates"]["H1_hidden_view"] is True
    assert report["gates"]["H2_replay"] is True
    assert report["gates"]["H5_frozen_hash"] is True
    assert "particle_filter" in report["results"]
    assert "tabular_q" in report["results"]
    assert "periodic" in report["results"]
    assert report["comparison"]["best_candidate"] in (
        "particle_filter",
        "tabular_q",
    )
