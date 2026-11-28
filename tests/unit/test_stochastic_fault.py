from __future__ import annotations

import numpy as np

from fabline.harness.stochastic_fault import (
    StochasticFaultConfig,
    generate_stochastic_fault_data,
    run_stochastic_fault,
)
from fabline.worlds.factory.config import FactoryConfig
from fabline.worlds.factory.faults import FaultConfig
from fabline.worlds.factory.generator import SCENARIOS
from fabline.worlds.factory.state import EntityType
from fabline.worlds.factory.world import FactoryWorld


def _config() -> FactoryConfig:
    return FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=100,
        entity_budget=32,
        rock_density=0.0,
        ore_patches=1,
        starter_line=True,
    )


def test_fail_entity_injects_event() -> None:
    world = FactoryWorld(
        _config(),
        FaultConfig(
            enabled=True,
            wear_per_craft=0,
            miner_wear_per_ore=0,
        ),
    )
    world.reset(3, SCENARIOS["gear"])
    target = next(
        entity
        for entity in world.state.entities.values()
        if entity.type is EntityType.FURNACE
    )
    assert world.fail_entity(target)
    assert target.faulted
    assert any(
        event.kind == "fault_started" for event in world.state.events
    )
    assert not world.fail_entity(target)
    assert world.repair_entity(target)
    assert not target.faulted


def test_stochastic_fault_data_shape_and_labels() -> None:
    data = generate_stochastic_fault_data(
        StochasticFaultConfig(
            episodes=8,
            seed_start=60_000,
            horizon=20,
            window=3,
        )
    )
    assert data["features"].shape[1] == 30
    assert len(data["features"]) == len(data["label"])
    assert len(set(data["fault_tick"].tolist())) > 1
    assert 0.0 < float(np.mean(data["label"])) < 0.5


def test_stochastic_fault_data_deterministic() -> None:
    cfg = StochasticFaultConfig(
        episodes=6,
        seed_start=60_100,
        horizon=20,
        window=3,
    )
    first = generate_stochastic_fault_data(cfg)
    second = generate_stochastic_fault_data(cfg)
    assert np.array_equal(first["features"], second["features"])
    assert np.array_equal(first["label"], second["label"])
    assert np.array_equal(first["fault_tick"], second["fault_tick"])


def test_stochastic_fault_smoke() -> None:
    report = run_stochastic_fault(
        StochasticFaultConfig(
            episodes=12,
            seed_start=60_200,
            horizon=20,
            window=3,
        )
    )
    assert report["samples"] > 0
    assert "gbdt" in report["classification"]
    assert "mlp" in report["calibration"]
    assert "H2_detection_skill" in report["gates"]
