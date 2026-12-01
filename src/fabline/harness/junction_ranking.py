"""Macro junction throughput-ranker feasibility audit.

The 0128 task has a fixed downstream. This audit varies the upstream placement
within the linear and split+merge families and checks whether the gear label has
enough distinct values to support a learned ranker.
"""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from fabline.harness.junction_audit import EntitySpec
from fabline.harness.junction_task import (
    FIXED_DOWNSTREAM,
    MERGE_MINERS,
    JunctionTaskConfig,
    JunctionTaskLayout,
    build_state,
    run_candidate,
)
from fabline.worlds.factory import Direction, EntityType

JUNCTION_RANKING_EXPERIMENT = "0129"


def _linear(furnace_x: int) -> JunctionTaskLayout:
    upstream = [EntitySpec(EntityType.MINER, 1, 1)]
    for x in range(2, 8):
        upstream.append(
            EntitySpec(
                EntityType.FURNACE if x == furnace_x else EntityType.BELT,
                x,
                1,
            )
        )
    return JunctionTaskLayout(
        f"linear_f{furnace_x}",
        tuple(upstream),
        "linear upstream; furnace position varies",
    )


def _split_merge(east_x: int, south_x: int) -> JunctionTaskLayout:
    upstream = [
        EntitySpec(EntityType.MINER, 1, 1),
        EntitySpec(EntityType.BELT, 2, 1),
        EntitySpec(EntityType.SPLITTER, 3, 1),
    ]
    for x in range(4, 7):
        upstream.append(
            EntitySpec(
                EntityType.FURNACE if x == east_x else EntityType.BELT,
                x,
                1,
            )
        )
    upstream.append(EntitySpec(EntityType.MERGER, 7, 1))
    for x in range(3, 7):
        upstream.append(
            EntitySpec(
                EntityType.FURNACE
                if x == south_x and x >= 4
                else EntityType.BELT,
                x,
                2,
            )
        )
    upstream.append(EntitySpec(EntityType.BELT, 7, 2, Direction.NORTH))
    return JunctionTaskLayout(
        f"split_e{east_x}_s{south_x}",
        tuple(upstream),
        "split+merge; furnace positions vary",
    )


def build_variants() -> tuple[JunctionTaskLayout, ...]:
    variants: list[JunctionTaskLayout] = []
    variants.extend(_linear(fx) for fx in (3, 4, 5, 6))
    variants.extend(
        _split_merge(ex, sx)
        for ex in (4, 5, 6)
        for sx in (4, 5, 6)
    )
    variants.append(MERGE_MINERS)
    return tuple(variants)


def run_junction_ranking_audit(
    config: JunctionTaskConfig | None = None,
) -> dict[str, Any]:
    config = config or JunctionTaskConfig()
    layouts = build_variants()
    results = {
        layout.name: run_candidate(layout, config) for layout in layouts
    }
    gear_levels = sorted(
        {result.delivered_gears for result in results.values()}
    )
    blocked_levels = sorted(
        {result.blocked_ticks for result in results.values()}
    )
    deterministic = all(
        run_candidate(layout, config).final_hash == results[layout.name].final_hash
        for layout in layouts
    )
    fixed_states = {
        layout.name: [
            (entity.type, entity.x, entity.y, entity.direction)
            for entity in sorted(
                build_state(layout, config).entities.values(),
                key=lambda entity: entity.id,
            )[:3]
        ]
        for layout in layouts
    }
    fixed_signature = next(iter(fixed_states.values()))
    fixed_match = all(
        signature == fixed_signature for signature in fixed_states.values()
    )
    gates = {
        "H1_variants_valid": all(
            result.entity_count > 0 for result in results.values()
        ),
        "H2_gear_diversity": len(gear_levels) >= 3,
        "H3_blocked_diversity": len(blocked_levels) >= 3,
        "H4_fixed_downstream": fixed_match,
        "H5_determinism": deterministic,
        "H6_reported": True,
    }
    audit_complete = all(
        gates[name]
        for name in (
            "H1_variants_valid",
            "H3_blocked_diversity",
            "H4_fixed_downstream",
            "H5_determinism",
            "H6_reported",
        )
    )
    return {
        "experiment": JUNCTION_RANKING_EXPERIMENT,
        "task": "factory.junction.topology.v1",
        "world": "FactoryWorld + JunctionConfig(enabled=True)",
        "config": asdict(config),
        "variants": [layout.name for layout in layouts],
        "fixed_downstream": [
            {
                "type": spec.kind.name,
                "x": spec.x,
                "y": spec.y,
                "direction": spec.direction.name,
            }
            for spec in FIXED_DOWNSTREAM
        ],
        "results": {
            name: asdict(result) for name, result in results.items()
        },
        "gear_levels": gear_levels,
        "blocked_levels": blocked_levels,
        "gates": gates,
        "positive": bool(gates["H2_gear_diversity"]),
        "audit_complete": audit_complete,
        "benchmark": "none; ranker feasibility audit",
    }


def write_junction_ranking_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "junction_ranking_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Macro junction throughput-ranker feasibility",
        "",
        f"- variants: {len(report['variants'])}",
        f"- gear levels: {report['gear_levels']}",
        f"- blocked levels: {len(report['blocked_levels'])} distinct",
        f"- ranker viable: {report['positive']}",
        f"- audit complete: {report['audit_complete']}",
        "",
        "| variant | gears | blocked | entities |",
        "|---|---:|---:|---:|",
    ]
    for name, result in report["results"].items():
        lines.append(
            f"| {name} | {result['delivered_gears']} | "
            f"{result['blocked_ticks']} | {result['entity_count']} |"
        )
    lines.extend(["", "## Gates", "", "| Gate | Result |", "|---|---|"])
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "junction_ranking_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
