from __future__ import annotations

import pytest

from fabline.harness.junction_audit import (
    JUNCTION_AUDIT_EXPERIMENT,
    LAYOUTS,
    JunctionAuditConfig,
    build_state,
    run_junction_audit,
    run_layout,
)


def test_audit_layouts_have_no_overlaps() -> None:
    config = JunctionAuditConfig()
    for layout in LAYOUTS:
        state = build_state(layout, config)
        assert len(state.entities) == len(layout.entities)
        assert len(state.occupancy) == len(layout.entities)


def test_audit_config_validation() -> None:
    with pytest.raises(ValueError, match="ticks"):
        JunctionAuditConfig(ticks=0)
    with pytest.raises(ValueError, match="grid"):
        JunctionAuditConfig(width=8, height=8)


def test_audit_gates_and_determinism() -> None:
    report = run_junction_audit(JunctionAuditConfig(ticks=500))
    assert report["experiment"] == JUNCTION_AUDIT_EXPERIMENT
    assert report["positive"] is True
    for gate in report["gates"].values():
        assert gate is True
    first = run_layout(LAYOUTS[1], JunctionAuditConfig(ticks=500))
    second = run_layout(LAYOUTS[1], JunctionAuditConfig(ticks=500))
    assert first.final_hash == second.final_hash
    assert first.delivered_gears > 0


def test_junction_events_are_topology_specific() -> None:
    config = JunctionAuditConfig(ticks=200)
    linear = run_layout(LAYOUTS[0], config)
    split_merge = run_layout(LAYOUTS[2], config)
    assert "splitter_routed" not in linear.event_counts
    assert "merger_received" not in linear.event_counts
    assert split_merge.event_counts["splitter_routed"] > 0
    assert split_merge.event_counts["merger_received"] > 0
