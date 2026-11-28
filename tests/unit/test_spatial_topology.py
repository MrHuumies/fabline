from __future__ import annotations

from fabline.worlds.factory.config import FactoryConfig
from fabline.worlds.factory.generator import SCENARIOS, generate_state
from fabline.worlds.factory.state import EntityType, TileType
from fabline.worlds.factory.world import FactoryWorld


def _config() -> FactoryConfig:
    return FactoryConfig(
        width=24,
        height=20,
        ticks_per_episode=300,
        rock_density=0.04,
        ore_patches=2,
        entity_budget=64,
        starter_line=True,
    )


def test_topology_scenarios_are_deterministic() -> None:
    config = _config()
    for name in ("bend_gear", "wall_gear", "merge_gear", "merge_furnace_gear"):
        first = generate_state(config, seed=11, scenario=SCENARIOS[name])
        second = generate_state(config, seed=11, scenario=SCENARIOS[name])
        assert first.state_hash() == second.state_hash(), name


def test_merge_furnace_has_two_miners_and_one_furnace() -> None:
    state = generate_state(
        _config(), seed=11, scenario=SCENARIOS["merge_furnace_gear"]
    )
    types = [entity.type for entity in state.entities.values()]
    assert types.count(EntityType.MINER) == 2
    assert types.count(EntityType.FURNACE) == 1
    assert types.count(EntityType.ASSEMBLER) == 1
    assert types.count(EntityType.DEPOT) == 1


def test_merge_assembler_has_two_branches_and_one_assembler() -> None:
    state = generate_state(
        _config(), seed=11, scenario=SCENARIOS["merge_gear"]
    )
    types = [entity.type for entity in state.entities.values()]
    assert types.count(EntityType.MINER) == 2
    assert types.count(EntityType.FURNACE) == 2
    assert types.count(EntityType.ASSEMBLER) == 1
    assert types.count(EntityType.DEPOT) == 1


def test_bend_and_wall_lines_produce_gear() -> None:
    config = _config()
    for name in ("bend_gear", "wall_gear"):
        world = FactoryWorld(config)
        world.reset(seed=11, scenario=SCENARIOS[name])
        world.run_ticks(300)
        assert world.state.score > 0, name
        assert world.state.delivered is not None


def test_wall_topology_has_a_rock_wall_and_gap() -> None:
    state = generate_state(
        _config(), seed=11, scenario=SCENARIOS["wall_gear"]
    )
    rocks = [
        (x, y)
        for y in range(state.height)
        for x in range(state.width)
        if state.tile_at(x, y) is TileType.ROCK
    ]
    assert rocks
    # The wall is a tall vertical run with one gap occupied by the path.
    counts: dict[int, int] = {}
    for x, _ in rocks:
        counts[x] = counts.get(x, 0) + 1
    wall_x = max(counts, key=lambda column: counts[column])
    assert counts[wall_x] >= state.height - 5
    path_cells = [
        (entity.x, entity.y)
        for entity in state.entities.values()
        if entity.x == wall_x
    ]
    assert path_cells
    assert all(state.tile_at(x, y) is not TileType.ROCK for x, y in path_cells)
    assert any(
        state.tile_at(x, y) is TileType.ROCK
        for x, y in rocks
        if x == wall_x
    )


def test_default_gear_hash_is_unchanged() -> None:
    config = FactoryConfig(
        width=16,
        height=8,
        ticks_per_episode=100,
        rock_density=0.02,
        ore_patches=2,
        starter_line=True,
    )
    world = FactoryWorld(config)
    world.reset(0, SCENARIOS["gear"])
    world.run_ticks(20)
    assert (
        world.state_hash()
        == "f4a58d961421d032addd8c99ff9337a6b4353031e90b71d7e3b78fd8dc4f8356"
    )
