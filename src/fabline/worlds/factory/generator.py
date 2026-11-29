"""Deterministic procedural generation for the factory MVP."""

from __future__ import annotations

import random
from collections.abc import Callable
from dataclasses import dataclass

from .config import FactoryConfig
from .power import PowerConfig
from .state import (
    Direction,
    Entity,
    EntityType,
    PowerSource,
    TileType,
    WorldState,
    empty_delivered,
)
from .wire import generate_wires


@dataclass(frozen=True)
class Scenario:
    """A controlled layout family for splits and benchmark tasks."""

    name: str
    include_assembler: bool
    extra_belt: bool = False
    break_line: bool = False
    ore_patches: int | None = None
    rock_density: float | None = None
    randomize_line: bool = False
    twin_line: bool = False
    line_count: int = 1
    spread_lines: bool = False
    topology: str | None = None
    junction: tuple[int, int] | None = None
    route_a: Direction | None = None
    route_b: Direction | None = None


SCENARIOS: dict[str, Scenario] = {
    "ingot": Scenario("ingot", include_assembler=False),
    "extra_ingot": Scenario("extra_ingot", include_assembler=False, extra_belt=True),
    "gear": Scenario("gear", include_assembler=True),
    "extra_gear": Scenario("extra_gear", include_assembler=True, extra_belt=True),
    "broken_gear": Scenario("broken_gear", include_assembler=True, break_line=True),
    "shift_gear": Scenario(
        "shift_gear",
        include_assembler=True,
        ore_patches=1,
        rock_density=0.15,
    ),
    "random_gear": Scenario(
        "random_gear",
        include_assembler=True,
        randomize_line=True,
        twin_line=True,
    ),
    "spread_gear": Scenario(
        "spread_gear",
        include_assembler=True,
        randomize_line=True,
        line_count=3,
        spread_lines=True,
    ),
    "random_topology": Scenario(
        "random_topology",
        include_assembler=True,
        extra_belt=True,
        randomize_line=True,
        line_count=3,
        spread_lines=False,
    ),
    "bend_gear": Scenario(
        "bend_gear",
        include_assembler=True,
        topology="bend",
    ),
    "wall_gear": Scenario(
        "wall_gear",
        include_assembler=True,
        topology="wall",
    ),
    "merge_gear": Scenario(
        "merge_gear",
        include_assembler=True,
        topology="merge",
    ),
    "merge_furnace_gear": Scenario(
        "merge_furnace_gear",
        include_assembler=True,
        topology="merge_furnace",
    ),
    "merge_furnace3_gear": Scenario(
        "merge_furnace3_gear",
        include_assembler=True,
        topology="merge_furnace3",
    ),
    "junction_gear": Scenario(
        "junction_gear",
        include_assembler=True,
        topology="junction",
        junction=(3, 6),
        route_a=Direction.NORTH,
        route_b=Direction.EAST,
    ),
}


def _line_types(
    rng: random.Random,
    scenario: Scenario | None = None,
) -> list[EntityType | None]:
    """Build a short east-facing production line.

    The line is deliberately simple: miner -> belt -> furnace -> belt ->
    (optional assembler -> belt) -> depot. Extra belts add length; a gap creates
    a broken line and a zero-output scenario.
    """

    line: list[EntityType | None] = [
        EntityType.MINER,
        EntityType.BELT,
        EntityType.FURNACE,
        EntityType.BELT,
    ]
    if scenario is None:
        if rng.random() < 0.75:
            line.extend([EntityType.ASSEMBLER, EntityType.BELT])
        if rng.random() < 0.25:
            line.insert(rng.randrange(1, len(line)), EntityType.BELT)
        if rng.random() < 0.15:
            # Never break the miner; a gap after it can still leave a valid
            # prefix line, but nothing reaches the depot.
            line[rng.randrange(2, len(line))] = None
    else:
        if scenario.include_assembler:
            line.extend([EntityType.ASSEMBLER, EntityType.BELT])
        if scenario.extra_belt:
            line.insert(rng.randrange(1, len(line)), EntityType.BELT)
        if scenario.break_line:
            line[rng.randrange(2, len(line))] = None
    line.append(EntityType.DEPOT)
    return line


def _default_entity_specs(
    config: FactoryConfig,
    scenario: Scenario | None,
    rng: random.Random,
    set_tile: Callable[[int, int, TileType], None],
    reserved: set[tuple[int, int]],
) -> tuple[
    list[tuple[EntityType, int, int, Direction]],
    list[int],
    tuple[int, int],
]:
    """Place the original straight-line layouts."""

    width, height = config.width, config.height
    if scenario is not None and scenario.line_count > 1:
        line_count = scenario.line_count
    else:
        line_count = 2 if scenario is not None and scenario.twin_line else 1
    line_specs: list[tuple[list[EntityType | None], int, int]] = []
    available_rows = list(range(3, max(4, height - 3)))
    for _ in range(line_count):
        rows = [
            row
            for row in available_rows
            if all(abs(row - existing) >= 2 for _, existing, _ in line_specs)
        ]
        if not rows:
            raise RuntimeError("map is too short for two production lines")
        line_y = rows[rng.randrange(len(rows))]
        line: list[EntityType | None] = (
            _line_types(rng, scenario) if config.starter_line else []
        )
        line_x0 = 1
        if line and scenario is not None and scenario.randomize_line:
            if scenario.spread_lines:
                band = (width - 2) // line_count
                start = 1 + len(line_specs) * band
                end = min(width - 1, start + band)
                max_x0 = end - len(line) - 1
                if max_x0 < start:
                    raise RuntimeError(
                        "map is too narrow for a spread production line"
                    )
                line_x0 = rng.randrange(start, max_x0 + 1)
            else:
                max_x0 = width - len(line) - 1
                if max_x0 < 1:
                    raise RuntimeError("map is too narrow for a randomized line")
                line_x0 = rng.randrange(1, max_x0 + 1)
        line_specs.append((line, line_y, line_x0))
        if line:
            for i in range(len(line)):
                reserved.add((line_x0 + i, line_y))

    # Place the lines first.
    entity_specs: list[tuple[EntityType, int, int, Direction]] = []
    if line_specs:
        for line, line_y, line_x0 in line_specs:
            for i, entity_type in enumerate(line):
                x = line_x0 + i
                if entity_type is None:
                    continue
                if entity_type is EntityType.MINER:
                    set_tile(x, line_y, TileType.ORE)
                elif entity_type is EntityType.DEPOT:
                    set_tile(x, line_y, TileType.DEPOT)
                entity_specs.append((entity_type, x, line_y, Direction.EAST))
    else:
        depot_x, depot_y = width - 2, height // 2
        set_tile(depot_x, depot_y, TileType.DEPOT)
        reserved.add((depot_x, depot_y))
        entity_specs.append((EntityType.DEPOT, depot_x, depot_y, Direction.EAST))

    line_rows = [line_y for _, line_y, _ in line_specs]
    fallback_ore = (
        (line_specs[0][2], line_specs[0][1]) if line_specs else (2, 2)
    )
    return entity_specs, line_rows, fallback_ore


def _topology_entity_specs(
    config: FactoryConfig,
    seed: int,
    scenario: Scenario,
    set_tile: Callable[[int, int, TileType], None],
    reserved: set[tuple[int, int]],
) -> tuple[
    list[tuple[EntityType, int, int, Direction]],
    list[int],
    tuple[int, int],
]:
    """Place an unseen production topology.

    These layouts are opt-in. They use the existing entity types and cardinal
    belt directions; no new world physics is introduced.
    """

    if config.width < 16 or config.height < 12:
        raise RuntimeError("topology layouts require at least a 16x12 map")
    rng = random.Random(seed * 7919 + 17)
    width, height = config.width, config.height
    specs: list[tuple[EntityType, int, int, Direction]] = []

    def place(
        entity_type: EntityType,
        x: int,
        y: int,
        direction: Direction,
    ) -> None:
        if not (1 <= x < width - 1 and 1 <= y < height - 1):
            raise RuntimeError("topology entity is outside the buildable area")
        if (x, y) in reserved:
            raise RuntimeError("topology entity overlaps another cell")
        if entity_type is EntityType.MINER:
            set_tile(x, y, TileType.ORE)
        elif entity_type is EntityType.DEPOT:
            set_tile(x, y, TileType.DEPOT)
        reserved.add((x, y))
        specs.append((entity_type, x, y, direction))

    topology = scenario.topology
    if topology in ("bend", "wall"):
        max_x0 = width - 8
        if max_x0 < 1:
            raise RuntimeError("map is too narrow for a bent production line")
        x0 = rng.randrange(1, min(4, max_x0) + 1)
        y0 = rng.randrange(3, height - 2)
        bend_path = (
            (EntityType.MINER, x0, y0, Direction.NORTH),
            (EntityType.BELT, x0, y0 - 1, Direction.NORTH),
            (EntityType.BELT, x0, y0 - 2, Direction.EAST),
            (EntityType.BELT, x0 + 1, y0 - 2, Direction.EAST),
            (EntityType.FURNACE, x0 + 2, y0 - 2, Direction.EAST),
            (EntityType.BELT, x0 + 3, y0 - 2, Direction.EAST),
            (EntityType.ASSEMBLER, x0 + 4, y0 - 2, Direction.EAST),
            (EntityType.BELT, x0 + 5, y0 - 2, Direction.EAST),
            (EntityType.DEPOT, x0 + 6, y0 - 2, Direction.EAST),
        )
        for entity_type, x, y, direction in bend_path:
            place(entity_type, x, y, direction)
        if topology == "wall":
            wall_x = x0 + 1
            for y in range(1, height - 1):
                if y == y0 - 2:
                    continue
                if (wall_x, y) in reserved:
                    continue
                set_tile(wall_x, y, TileType.ROCK)
                reserved.add((wall_x, y))
    elif topology == "junction":
        if width < 10 or height < 8:
            raise RuntimeError("junction layout requires at least a 10x8 map")
        junction_path = (
            (EntityType.MINER, 1, 6, Direction.EAST),
            (EntityType.BELT, 2, 6, Direction.EAST),
            (EntityType.BELT, 3, 6, Direction.NORTH),
            (EntityType.BELT, 3, 5, Direction.EAST),
            (EntityType.BELT, 4, 5, Direction.EAST),
            (EntityType.FURNACE, 5, 5, Direction.EAST),
            (EntityType.BELT, 6, 5, Direction.EAST),
            (EntityType.DEPOT, 7, 5, Direction.EAST),
            (EntityType.BELT, 4, 6, Direction.EAST),
            (EntityType.FURNACE, 5, 6, Direction.EAST),
            (EntityType.BELT, 6, 6, Direction.EAST),
            (EntityType.ASSEMBLER, 7, 6, Direction.EAST),
            (EntityType.BELT, 8, 6, Direction.EAST),
            (EntityType.DEPOT, 9, 6, Direction.EAST),
        )
        for entity_type, x, y, direction in junction_path:
            place(entity_type, x, y, direction)
    elif topology == "merge_furnace3":
        max_x0 = width - 8
        if max_x0 < 1:
            raise RuntimeError("map is too narrow for a 3:1 merged furnace")
        x0 = rng.randrange(1, min(4, max_x0) + 1)
        y0 = rng.randrange(4, height - 3)
        merge_furnace3_path = (
            (EntityType.MINER, x0 + 2, y0 - 1, Direction.SOUTH),
            (EntityType.MINER, x0 + 2, y0 + 1, Direction.NORTH),
            (EntityType.MINER, x0 + 1, y0, Direction.EAST),
            (EntityType.FURNACE, x0 + 2, y0, Direction.EAST),
            (EntityType.BELT, x0 + 3, y0, Direction.EAST),
            (EntityType.ASSEMBLER, x0 + 4, y0, Direction.EAST),
            (EntityType.BELT, x0 + 5, y0, Direction.EAST),
            (EntityType.DEPOT, x0 + 6, y0, Direction.EAST),
        )
        for entity_type, x, y, direction in merge_furnace3_path:
            place(entity_type, x, y, direction)
    elif topology == "merge_furnace":
        max_x0 = width - 8
        if max_x0 < 1:
            raise RuntimeError("map is too narrow for a merged furnace")
        x0 = rng.randrange(1, min(4, max_x0) + 1)
        y0 = rng.randrange(4, height - 3)
        merge_furnace_path = (
            (EntityType.MINER, x0 + 2, y0 - 1, Direction.SOUTH),
            (EntityType.MINER, x0 + 2, y0 + 1, Direction.NORTH),
            (EntityType.FURNACE, x0 + 2, y0, Direction.EAST),
            (EntityType.BELT, x0 + 3, y0, Direction.EAST),
            (EntityType.ASSEMBLER, x0 + 4, y0, Direction.EAST),
            (EntityType.BELT, x0 + 5, y0, Direction.EAST),
            (EntityType.DEPOT, x0 + 6, y0, Direction.EAST),
        )
        for entity_type, x, y, direction in merge_furnace_path:
            place(entity_type, x, y, direction)
    elif topology == "merge":
        max_x0 = width - 10
        if max_x0 < 1:
            raise RuntimeError("map is too narrow for a merged production cell")
        x0 = rng.randrange(1, min(4, max_x0) + 1)
        y0 = rng.randrange(4, height - 3)
        merge_path = (
            # Branch A: miner -> furnace -> merges into the assembler from west.
            (EntityType.MINER, x0, y0 - 2, Direction.EAST),
            (EntityType.BELT, x0 + 1, y0 - 2, Direction.EAST),
            (EntityType.BELT, x0 + 2, y0 - 2, Direction.EAST),
            (EntityType.FURNACE, x0 + 3, y0 - 2, Direction.EAST),
            (EntityType.BELT, x0 + 4, y0 - 2, Direction.EAST),
            (EntityType.BELT, x0 + 5, y0 - 2, Direction.SOUTH),
            (EntityType.BELT, x0 + 5, y0 - 1, Direction.SOUTH),
            (EntityType.BELT, x0 + 5, y0, Direction.EAST),
            # Shared assembler and output.
            (EntityType.ASSEMBLER, x0 + 6, y0, Direction.EAST),
            (EntityType.BELT, x0 + 7, y0, Direction.EAST),
            (EntityType.DEPOT, x0 + 8, y0, Direction.EAST),
            # Branch B: miner -> furnace -> merges from south.
            (EntityType.MINER, x0, y0 + 2, Direction.EAST),
            (EntityType.BELT, x0 + 1, y0 + 2, Direction.EAST),
            (EntityType.BELT, x0 + 2, y0 + 2, Direction.EAST),
            (EntityType.FURNACE, x0 + 3, y0 + 2, Direction.EAST),
            (EntityType.BELT, x0 + 4, y0 + 2, Direction.EAST),
            (EntityType.BELT, x0 + 5, y0 + 2, Direction.EAST),
            (EntityType.BELT, x0 + 6, y0 + 2, Direction.NORTH),
            (EntityType.BELT, x0 + 6, y0 + 1, Direction.NORTH),
        )
        for entity_type, x, y, direction in merge_path:
            place(entity_type, x, y, direction)
    else:
        raise ValueError(f"unknown spatial topology: {topology}")

    line_rows = sorted({y for _, _, y, _ in specs})
    return specs, line_rows, (2, 2)


def _assemble_state(
    config: FactoryConfig,
    seed: int,
    scenario: Scenario | None,
    rng: random.Random,
    tiles: list[TileType],
    entity_specs: list[tuple[EntityType, int, int, Direction]],
    reserved: set[tuple[int, int]],
    line_rows: list[int],
    fallback_ore: tuple[int, int],
    power: PowerConfig | None,
) -> WorldState:
    """Shared ore/rock/entity/power assembly after layout placement."""

    width, height = config.width, config.height
    ore_patches = (
        config.ore_patches
        if scenario is None or scenario.ore_patches is None
        else scenario.ore_patches
    )
    rock_density = (
        config.rock_density
        if scenario is None or scenario.rock_density is None
        else scenario.rock_density
    )

    def set_tile(x: int, y: int, tile: TileType) -> None:
        tiles[y * width + x] = tile

    # Ore patches away from the lines.
    for _ in range(ore_patches):
        cx = rng.randrange(2, width - 2)
        cy = rng.randrange(2, height - 2)
        if any(abs(cy - line_y) <= 1 for line_y in line_rows):
            continue
        for dy in range(-config.ore_patch_radius, config.ore_patch_radius + 1):
            for dx in range(-config.ore_patch_radius, config.ore_patch_radius + 1):
                x, y = cx + dx, cy + dy
                if not (1 <= x < width - 1 and 1 <= y < height - 1):
                    continue
                if (x, y) in reserved:
                    continue
                if tiles[y * width + x] is TileType.EMPTY:
                    set_tile(x, y, TileType.ORE)
                    reserved.add((x, y))

    # Rocks fill the remaining empty space.
    for y in range(1, height - 1):
        for x in range(1, width - 1):
            if (x, y) in reserved:
                continue
            if tiles[y * width + x] is not TileType.EMPTY:
                continue
            if rng.random() < rock_density:
                set_tile(x, y, TileType.ROCK)

    # Guarantee at least one ore tile.
    if TileType.ORE not in tiles:
        x, y = fallback_ore
        set_tile(x, y, TileType.ORE)
        reserved.add((x, y))

    entities: dict[int, Entity] = {}
    occupancy: dict[tuple[int, int], int] = {}
    for entity_id, (entity_type, x, y, direction) in enumerate(
        entity_specs, start=1
    ):
        if (x, y) in occupancy:
            raise RuntimeError(f"generator placed two entities at {(x, y)}")
        entity = Entity(
            id=entity_id,
            type=entity_type,
            x=x,
            y=y,
            direction=direction,
            built_tick=0,
        )
        entities[entity_id] = entity
        occupancy[(x, y)] = entity_id

    power_sources: list[PowerSource] = []
    if power is not None and power.enabled:
        candidates: list[tuple[int, int]] = []
        for line_y in line_rows:
            for dy in (-2, 2):
                y = line_y + dy
                if 1 <= y < height - 1:
                    candidates.extend([(1, y), (width - 2, y)])
        anchor = line_rows[0] if line_rows else height // 2
        for y in sorted(range(1, height - 1), key=lambda value: abs(value - anchor)):
            for x in range(1, width - 1):
                candidates.append((x, y))
        seen: set[tuple[int, int]] = set()
        for x, y in candidates:
            if len(power_sources) >= power.generator_count:
                break
            if (x, y) in seen or (x, y) in occupancy:
                continue
            seen.add((x, y))
            if tiles[y * width + x] is not TileType.EMPTY:
                continue
            power_sources.append(
                PowerSource(
                    id=len(power_sources) + 1,
                    x=x,
                    y=y,
                    capacity=power.generator_capacity,
                )
            )
        if len(power_sources) < power.generator_count:
            raise RuntimeError("not enough empty tiles for power generators")

    power_wires = (
        generate_wires(
            width,
            height,
            tiles,
            occupancy,
            power_sources,
            entities,
            power,
            seed,
        )
        if power is not None and power.enabled
        else []
    )

    load_factors: list[int] = []
    capacity_factors: list[int] = []
    if (
        power is not None
        and power.enabled
        and (power.load_jitter or power.capacity_jitter)
    ):
        variation_rng = random.Random(seed * 1009 + 17)
        remaining = config.ticks_per_episode
        while remaining > 0:
            load = 100 + variation_rng.randint(
                -power.load_jitter, power.load_jitter
            )
            capacity = 100 + variation_rng.randint(
                -power.capacity_jitter, power.capacity_jitter
            )
            block = min(remaining, power.variation_period)
            load_factors.extend([load] * block)
            capacity_factors.extend([capacity] * block)
            remaining -= block

    return WorldState(
        tick=0,
        seed=seed,
        width=width,
        height=height,
        tiles=tiles,
        entities=entities,
        occupancy=occupancy,
        next_entity_id=len(entities) + 1,
        delivered=empty_delivered(),
        score=0,
        history=[],
        events=[],
        power_sources=power_sources,
        power_wires=power_wires,
        power_load_factors=load_factors,
        power_capacity_factors=capacity_factors,
    )


def generate_state(
    config: FactoryConfig,
    seed: int,
    scenario: Scenario | None = None,
    power: PowerConfig | None = None,
) -> WorldState:
    """Generate a layout, entities, and an initial state for a seed."""

    rng = random.Random(seed)
    width, height = config.width, config.height
    tiles = [TileType.EMPTY] * (width * height)
    reserved: set[tuple[int, int]] = set()

    def set_tile(x: int, y: int, tile: TileType) -> None:
        tiles[y * width + x] = tile

    if scenario is not None and scenario.topology is not None:
        entity_specs, line_rows, fallback_ore = _topology_entity_specs(
            config, seed, scenario, set_tile, reserved
        )
    else:
        entity_specs, line_rows, fallback_ore = _default_entity_specs(
            config, scenario, rng, set_tile, reserved
        )
    return _assemble_state(
        config,
        seed,
        scenario,
        rng,
        tiles,
        entity_specs,
        reserved,
        line_rows,
        fallback_ore,
        power,
    )


def generated_ore_tiles(state: WorldState) -> int:
    return sum(1 for tile in state.tiles if tile is TileType.ORE)
