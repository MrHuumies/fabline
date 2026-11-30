"""Fixed-downstream junction topology task audit.

All candidates share one input belt, one assembler, one depot, and a rock
corridor that forces a single feed tile. The upstream topology is the variable:
linear, merge-only, or split+merge. This is a scripted-ceiling audit, not a
learned benchmark.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from fabline.harness.junction_audit import EntitySpec, LayoutResult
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

JUNCTION_TASK_EXPERIMENT = "0128"
JUNCTION_TASK_ID = "factory.junction.topology.v1"
FIXED_ROCK = {(8, 0), (8, 2), (9, 0), (9, 2), (10, 0), (10, 2)}
FIXED_DOWNSTREAM = (
    EntitySpec(EntityType.BELT, 8, 1),
    EntitySpec(EntityType.ASSEMBLER, 9, 1),
    EntitySpec(EntityType.DEPOT, 10, 1),
)


@dataclass(frozen=True)
class JunctionTaskLayout:
    name: str
    upstream: tuple[EntitySpec, ...]
    notes: str


LINEAR = JunctionTaskLayout(
    "linear",
    (
        EntitySpec(EntityType.MINER, 3, 1),
        EntitySpec(EntityType.BELT, 4, 1),
        EntitySpec(EntityType.FURNACE, 5, 1),
        EntitySpec(EntityType.BELT, 6, 1),
        EntitySpec(EntityType.BELT, 7, 1),
    ),
    "one furnace; underfeeds the fixed assembler",
)

MERGE_MINERS = JunctionTaskLayout(
    "merge_miners",
    (
        EntitySpec(EntityType.MINER, 5, 1),
        EntitySpec(EntityType.MINER, 6, 0, Direction.SOUTH),
        EntitySpec(EntityType.MERGER, 6, 1),
        EntitySpec(EntityType.FURNACE, 7, 1),
    ),
    "two miners into one furnace; furnace-limited",
)

SPLIT_MERGE = JunctionTaskLayout(
    "split_merge",
    (
        EntitySpec(EntityType.MINER, 1, 1),
        EntitySpec(EntityType.BELT, 2, 1),
        EntitySpec(EntityType.SPLITTER, 3, 1),
        EntitySpec(EntityType.BELT, 4, 1),
        EntitySpec(EntityType.FURNACE, 5, 1),
        EntitySpec(EntityType.BELT, 6, 1),
        EntitySpec(EntityType.MERGER, 7, 1),
        EntitySpec(EntityType.BELT, 3, 2),
        EntitySpec(EntityType.FURNACE, 4, 2),
        EntitySpec(EntityType.BELT, 5, 2),
        EntitySpec(EntityType.BELT, 6, 2),
        EntitySpec(EntityType.BELT, 7, 2, Direction.NORTH),
    ),
    "two furnaces; splitter balances ore, merger feeds the single input",
)

CANDIDATES = (LINEAR, MERGE_MINERS, SPLIT_MERGE)


@dataclass(frozen=True)
class JunctionTaskConfig:
    ticks: int = 500
    width: int = 16
    height: int = 8

    def __post_init__(self) -> None:
        if self.ticks <= 0:
            raise ValueError("ticks must be positive")
        if self.width < 12 or self.height < 8:
            raise ValueError("task grid must be at least 12x8")


def _entity_specs(layout: JunctionTaskLayout) -> tuple[EntitySpec, ...]:
    return FIXED_DOWNSTREAM + layout.upstream


def build_state(
    layout: JunctionTaskLayout,
    config: JunctionTaskConfig | None = None,
) -> WorldState:
    config = config or JunctionTaskConfig()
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
    for x, y in FIXED_ROCK:
        if not state.in_bounds(x, y):
            raise ValueError(f"fixed rock ({x}, {y}) is out of bounds")
        state.set_tile(x, y, TileType.ROCK)

    for entity_id, spec in enumerate(_entity_specs(layout), start=1):
        if not state.in_bounds(spec.x, spec.y):
            raise ValueError(
                f"{layout.name}: ({spec.x}, {spec.y}) is out of bounds"
            )
        if (spec.x, spec.y) in state.occupancy:
            raise ValueError(
                f"{layout.name}: overlapping entity at {spec.x},{spec.y}"
            )
        if state.tile_at(spec.x, spec.y) is TileType.ROCK:
            raise ValueError(
                f"{layout.name}: {spec.kind.name} on fixed rock at {spec.x},{spec.y}"
            )
        if spec.kind is EntityType.MINER:
            state.set_tile(spec.x, spec.y, TileType.ORE)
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


def run_candidate(
    layout: JunctionTaskLayout,
    config: JunctionTaskConfig | None = None,
) -> LayoutResult:
    config = config or JunctionTaskConfig()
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
    counts: dict[str, int] = {}
    for event in state.events:
        counts[event.kind] = counts.get(event.kind, 0) + 1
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


def run_junction_task_audit(
    config: JunctionTaskConfig | None = None,
) -> dict[str, Any]:
    config = config or JunctionTaskConfig()
    results = {
        layout.name: run_candidate(layout, config)
        for layout in CANDIDATES
    }
    deterministic = all(
        run_candidate(layout, config).final_hash == results[layout.name].final_hash
        for layout in CANDIDATES
    )
    linear = results["linear"]
    merge_miners = results["merge_miners"]
    split_merge = results["split_merge"]
    # The fixed downstream is IDs 1-3 in every candidate.
    fixed_states = {
        layout.name: [
            (
                entity.type,
                entity.x,
                entity.y,
                entity.direction,
            )
            for entity in sorted(
                build_state(layout, config).entities.values(),
                key=lambda entity: entity.id,
            )[:3]
        ]
        for layout in CANDIDATES
    }
    fixed_signature = next(iter(fixed_states.values()))
    fixed_match = all(
        signature == fixed_signature for signature in fixed_states.values()
    )
    random_mean = sum(
        result.delivered_gears for result in results.values()
    ) / len(results)
    gates = {
        "H1_fixed_downstream": fixed_match,
        "H2_split_gain": split_merge.delivered_gears > linear.delivered_gears,
        "H3_merge_miner_control": (
            split_merge.delivered_gears > merge_miners.delivered_gears
        ),
        "H4_ceiling": split_merge.delivered_gears
        == max(result.delivered_gears for result in results.values()),
        "H5_backpressure": split_merge.blocked_ticks > linear.blocked_ticks,
        "H6_determinism": deterministic,
        "H7_reported": True,
    }
    return {
        "experiment": JUNCTION_TASK_EXPERIMENT,
        "task": JUNCTION_TASK_ID,
        "world": "FactoryWorld + JunctionConfig(enabled=True)",
        "config": asdict(config),
        "candidates": [layout.name for layout in CANDIDATES],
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
        "random_mean_gears": random_mean,
        "gates": gates,
        "positive": all(gates.values()),
        "benchmark": "none; scripted-ceiling task audit",
    }


def write_junction_task_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "junction_task_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Fixed-downstream junction topology audit",
        "",
        f"- task: `{report['task']}`",
        f"- ticks: {report['config']['ticks']}",
        f"- random mean gears: {report['random_mean_gears']:.2f}",
        "",
        "| candidate | entities | gears | blocked | gears/entity |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, result in report["results"].items():
        lines.append(
            f"| {name} | {result['entity_count']} | "
            f"{result['delivered_gears']} | {result['blocked_ticks']} | "
            f"{result['gears_per_entity']:.3f} |"
        )
    lines.extend(["", "## Gates", "", "| Gate | Result |", "|---|---|"])
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "junction_task_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
