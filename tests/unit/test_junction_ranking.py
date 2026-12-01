from __future__ import annotations

from fabline.harness.junction_ranking import (
    JUNCTION_RANKING_EXPERIMENT,
    build_variants,
    run_junction_ranking_audit,
)
from fabline.harness.junction_task import JunctionTaskConfig, build_state


def test_variant_count_and_fixed_downstream() -> None:
    variants = build_variants()
    assert len(variants) == 14
    config = JunctionTaskConfig()
    signatures = []
    for layout in variants:
        state = build_state(layout, config)
        first = sorted(state.entities.values(), key=lambda entity: entity.id)[:3]
        signatures.append(
            [(entity.type, entity.x, entity.y, entity.direction) for entity in first]
        )
    assert all(signature == signatures[0] for signature in signatures)


def test_ranker_is_not_viable_on_binary_gears() -> None:
    report = run_junction_ranking_audit(JunctionTaskConfig(ticks=500))
    assert report["experiment"] == JUNCTION_RANKING_EXPERIMENT
    assert report["gear_levels"] == [26, 36]
    assert len(report["blocked_levels"]) >= 3
    assert report["positive"] is False
    assert report["audit_complete"] is True
    assert report["gates"]["H2_gear_diversity"] is False
    assert report["gates"]["H3_blocked_diversity"] is True
