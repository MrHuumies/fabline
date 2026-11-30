from __future__ import annotations

import pytest

from fabline.harness.junction_task import (
    CANDIDATES,
    FIXED_DOWNSTREAM,
    JUNCTION_TASK_EXPERIMENT,
    JUNCTION_TASK_ID,
    JunctionTaskConfig,
    build_state,
    run_candidate,
    run_junction_task_audit,
)
from fabline.worlds.factory import EntityType
from fabline.worlds.factory.state import TileType


def test_fixed_downstream_is_identical() -> None:
    config = JunctionTaskConfig()
    signatures = []
    for layout in CANDIDATES:
        state = build_state(layout, config)
        first = sorted(state.entities.values(), key=lambda entity: entity.id)[:3]
        signatures.append(
            [(entity.type, entity.x, entity.y, entity.direction) for entity in first]
        )
    assert all(signature == signatures[0] for signature in signatures)
    assert [spec.kind for spec in FIXED_DOWNSTREAM] == [
        EntityType.BELT,
        EntityType.ASSEMBLER,
        EntityType.DEPOT,
    ]


def test_candidate_miners_are_on_ore() -> None:
    config = JunctionTaskConfig()
    for layout in CANDIDATES:
        state = build_state(layout, config)
        for entity in state.entities.values():
            if entity.type is EntityType.MINER:
                assert state.tile_at(entity.x, entity.y) is TileType.ORE


def test_task_config_validation() -> None:
    with pytest.raises(ValueError, match="ticks"):
        JunctionTaskConfig(ticks=0)
    with pytest.raises(ValueError, match="grid"):
        JunctionTaskConfig(width=8, height=8)


def test_task_audit_gates_and_determinism() -> None:
    report = run_junction_task_audit(JunctionTaskConfig(ticks=500))
    assert report["experiment"] == JUNCTION_TASK_EXPERIMENT
    assert report["task"] == JUNCTION_TASK_ID
    assert report["positive"] is True
    for gate in report["gates"].values():
        assert gate is True
    assert report["results"]["split_merge"]["delivered_gears"] > report[
        "results"
    ]["linear"]["delivered_gears"]
    first = run_candidate(CANDIDATES[2], JunctionTaskConfig(ticks=500))
    second = run_candidate(CANDIDATES[2], JunctionTaskConfig(ticks=500))
    assert first.final_hash == second.final_hash
