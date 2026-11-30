"""World-level split/merge throughput and backpressure audit.

Four fixed layouts separate splitting, merging, and duplicated downstream
capacity. This is a mechanic audit, not a task or benchmark.
"""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from fabline.worlds.factory import (
    Direction,
    EntityType,
    FactoryConfig,
    FactoryWorld,
    Item,
    JunctionConfig,
)
from fabline.worlds.factory.state import (
    Entity,
    TileType,
    WorldState,
    empty_delivered,
)

JUNCTION_AUDIT_EXPERIMENT = "0127"


@dataclass(frozen=True)
class EntitySpec:
    kind: EntityType
    x: int
    y: int
    direction: Direction = Direction.EAST


@dataclass(frozen=True)
class LayoutSpec:
    name: str
    entities: tuple[EntitySpec, ...]


LINEAR = LayoutSpec(
    "linear",
    (
        EntitySpec(EntityType.MINER, 1, 1),
        EntitySpec(EntityType.BELT, 2, 1),
        EntitySpec(EntityType.FURNACE, 3, 1),
        EntitySpec(EntityType.BELT, 4, 1),
        EntitySpec(EntityType.ASSEMBLER, 5, 1),
        EntitySpec(EntityType.BELT, 6, 1),
        EntitySpec(EntityType.DEPOT, 7, 1),
    ),
)

SPLIT_ONLY = LayoutSpec(
    "split_only",
    (
        EntitySpec(EntityType.MINER, 1, 1),
        EntitySpec(EntityType.BELT, 2, 1),
        EntitySpec(EntityType.SPLITTER, 3, 1),
        # East branch.
        EntitySpec(EntityType.BELT, 4, 1),
        EntitySpec(EntityType.FURNACE, 5, 1),
        EntitySpec(EntityType.BELT, 6, 1),
        EntitySpec(EntityType.ASSEMBLER, 7, 1),
        EntitySpec(EntityType.BELT, 8, 1),
        EntitySpec(EntityType.DEPOT, 9, 1),
        # South branch.
        EntitySpec(EntityType.BELT, 3, 2),
        EntitySpec(EntityType.FURNACE, 4, 2),
        EntitySpec(EntityType.BELT, 5, 2),
        EntitySpec(EntityType.ASSEMBLER, 6, 2),
        EntitySpec(EntityType.BELT, 7, 2),
        EntitySpec(EntityType.DEPOT, 8, 2),
    ),
)

SPLIT_MERGE = LayoutSpec(
    "split_merge",
    (
        EntitySpec(EntityType.MINER, 1, 1),
        EntitySpec(EntityType.BELT, 2, 1),
        EntitySpec(EntityType.SPLITTER, 3, 1),
        # East branch.
        EntitySpec(EntityType.BELT, 4, 1),
        EntitySpec(EntityType.FURNACE, 5, 1),
        EntitySpec(EntityType.BELT, 6, 1),
        # Shared merger and downstream line.
        EntitySpec(EntityType.MERGER, 7, 1),
        EntitySpec(EntityType.BELT, 8, 1),
        EntitySpec(EntityType.ASSEMBLER, 9, 1),
        EntitySpec(EntityType.BELT, 10, 1),
        EntitySpec(EntityType.DEPOT, 11, 1),
        # South branch.
        EntitySpec(EntityType.BELT, 3, 2),
        EntitySpec(EntityType.FURNACE, 4, 2),
        EntitySpec(EntityType.BELT, 5, 2),
        EntitySpec(EntityType.BELT, 6, 2),
        EntitySpec(EntityType.BELT, 7, 2, Direction.NORTH),
    ),
)

PARALLEL = LayoutSpec(
    "parallel",
    (
        EntitySpec(EntityType.MINER, 1, 1),
        EntitySpec(EntityType.BELT, 2, 1),
        EntitySpec(EntityType.FURNACE, 3, 1),
        EntitySpec(EntityType.BELT, 4, 1),
        EntitySpec(EntityType.ASSEMBLER, 5, 1),
        EntitySpec(EntityType.BELT, 6, 1),
        EntitySpec(EntityType.DEPOT, 7, 1),
        EntitySpec(EntityType.MINER, 1, 4),
        EntitySpec(EntityType.BELT, 2, 4),
        EntitySpec(EntityType.FURNACE, 3, 4),
        EntitySpec(EntityType.BELT, 4, 4),
        EntitySpec(EntityType.ASSEMBLER, 5, 4),
        EntitySpec(EntityType.BELT, 6, 4),
        EntitySpec(EntityType.DEPOT, 7, 4),
    ),
)

LAYOUTS = (LINEAR, SPLIT_ONLY, SPLIT_MERGE, PARALLEL)


@dataclass(frozen=True)
class JunctionAuditConfig:
    ticks: int = 500
    width: int = 24
    height: int = 12

    def __post_init__(self) -> None:
        if self.ticks <= 0:
            raise ValueError("ticks must be positive")
        if self.width < 12 or self.height < 8:
            raise ValueError("audit grid must be at least 12x8")


@dataclass(frozen=True)
class LayoutResult:
    name: str
    ticks: int
    entity_count: int
    splitter_count: int
    merger_count: int
    delivered_ingots: int
    delivered_gears: int
    score: int
    blocked_ticks: int
    blocked_per_entity: float
    gears_per_entity: float
    gears_per_tick: float
    event_counts: dict[str, int]
    final_hash: str


def build_state(layout: LayoutSpec, config: JunctionAuditConfig) -> WorldState:
    state = WorldState(
        tick=0,
        seed=0,
        width=config.width,
        height=config.height,
        tiles=[TileType.EMPTY] * (config.width * config.height),
        entities={},
        occupancy={},
        next_entity_id=1,
        delivered=empty_delivered(),
        score=0,
        history=[],
        events=[],
    )
    for entity_id, spec in enumerate(layout.entities, start=1):
        if not state.in_bounds(spec.x, spec.y):
            raise ValueError(
                f"{layout.name}: ({spec.x}, {spec.y}) is out of bounds"
            )
        if (spec.x, spec.y) in state.occupancy:
            raise ValueError(f"{layout.name}: overlapping entity at {spec.x},{spec.y}")
        entity = Entity(
            id=entity_id,
            type=spec.kind,
            x=spec.x,
            y=spec.y,
            direction=spec.direction,
        )
        state.entities[entity_id] = entity
        state.occupancy[(spec.x, spec.y)] = entity_id
        state.next_entity_id = entity_id + 1
    return state


def run_layout(
    layout: LayoutSpec,
    config: JunctionAuditConfig | None = None,
) -> LayoutResult:
    config = config or JunctionAuditConfig()
    world = FactoryWorld(
        FactoryConfig(
            width=config.width,
            height=config.height,
            ticks_per_episode=config.ticks,
        ),
        junctions=JunctionConfig(enabled=True),
    )
    world.set_state(build_state(layout, config))
    world.run_ticks(config.ticks)
    state = world.state
    gears = state.delivered.get(Item.GEAR, 0)
    ingots = state.delivered.get(Item.INGOT, 0)
    entity_count = len(state.entities)
    blocked = sum(entity.blocked_ticks for entity in state.entities.values())
    counts = Counter(event.kind for event in state.events)
    return LayoutResult(
        name=layout.name,
        ticks=config.ticks,
        entity_count=entity_count,
        splitter_count=sum(
            1
            for entity in state.entities.values()
            if entity.type is EntityType.SPLITTER
        ),
        merger_count=sum(
            1
            for entity in state.entities.values()
            if entity.type is EntityType.MERGER
        ),
        delivered_ingots=ingots,
        delivered_gears=gears,
        score=state.score,
        blocked_ticks=blocked,
        blocked_per_entity=blocked / max(1, entity_count),
        gears_per_entity=gears / max(1, entity_count),
        gears_per_tick=gears / max(1, config.ticks),
        event_counts=dict(sorted(counts.items())),
        final_hash=world.state_hash(),
    )


def run_junction_audit(
    config: JunctionAuditConfig | None = None,
) -> dict[str, Any]:
    config = config or JunctionAuditConfig()
    results = {layout.name: run_layout(layout, config) for layout in LAYOUTS}
    deterministic = all(
        run_layout(layout, config).final_hash == results[layout.name].final_hash
        for layout in LAYOUTS
    )
    linear = results["linear"]
    split_only = results["split_only"]
    split_merge = results["split_merge"]
    parallel = results["parallel"]
    gates = {
        "H1_layouts_valid": all(
            result.entity_count == len(layout.entities)
            for layout, result in zip(LAYOUTS, results.values(), strict=True)
        ),
        "H2_split_only_gain": split_only.delivered_gears > linear.delivered_gears,
        "H3_split_merge_gain": (
            split_merge.delivered_gears > linear.delivered_gears
        ),
        "H4_merger_backpressure": (
            split_merge.blocked_ticks > linear.blocked_ticks
        ),
        "H5_splitter_blocking": (
            split_only.blocked_ticks < parallel.blocked_ticks
        ),
        "H6_splitter_matches_parallel": (
            split_only.delivered_gears >= 0.95 * parallel.delivered_gears
        ),
        "H7_determinism": deterministic,
        "H8_reported": True,
    }
    return {
        "experiment": JUNCTION_AUDIT_EXPERIMENT,
        "world": "FactoryWorld + JunctionConfig(enabled=True)",
        "config": asdict(config),
        "layouts": [
            {"name": layout.name, "entities": len(layout.entities)}
            for layout in LAYOUTS
        ],
        "results": {name: asdict(result) for name, result in results.items()},
        "gates": gates,
        "positive": all(gates.values()),
        "benchmark": "none; world mechanic audit",
    }


def write_junction_audit_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "junction_audit_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# World split/merge throughput and backpressure audit",
        "",
        f"- ticks: {report['config']['ticks']}",
        f"- layouts: {len(report['layouts'])}",
        "",
        "| layout | entities | gears | ingots | blocked | blocked/entity | gears/entity |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, result in report["results"].items():
        lines.append(
            f"| {name} | {result['entity_count']} | "
            f"{result['delivered_gears']} | {result['delivered_ingots']} | "
            f"{result['blocked_ticks']} | {result['blocked_per_entity']:.1f} | "
            f"{result['gears_per_entity']:.3f} |"
        )
    lines.extend(["", "## Gates", "", "| Gate | Result |", "|---|---|"])
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "junction_audit_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
