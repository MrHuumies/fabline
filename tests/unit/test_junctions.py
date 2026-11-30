from __future__ import annotations

import pytest

from fabline.worlds.factory import (
    Direction,
    EntityType,
    FactoryConfig,
    FactoryWorld,
    Item,
    JunctionConfig,
)
from fabline.worlds.factory.actions import (
    Action,
    ActionError,
    ActionOp,
    action_to_index,
    index_to_junction_action,
    junction_action_to_index,
)
from fabline.worlds.factory.state import (
    Entity,
    TileType,
    WorldState,
    empty_delivered,
)


def _state(
    entities: list[Entity],
    *,
    width: int = 7,
    height: int = 5,
) -> WorldState:
    state = WorldState(
        tick=0,
        seed=0,
        width=width,
        height=height,
        tiles=[TileType.EMPTY] * (width * height),
        entities={},
        occupancy={},
        next_entity_id=1,
        delivered=empty_delivered(),
        score=0,
        history=[],
        events=[],
    )
    for entity in entities:
        state.entities[entity.id] = entity
        state.occupancy[(entity.x, entity.y)] = entity.id
        state.next_entity_id = max(state.next_entity_id, entity.id + 1)
    return state


def _entity(
    entity_id: int,
    kind: EntityType,
    x: int,
    y: int,
    direction: Direction = Direction.EAST,
    *,
    item: Item | None = None,
) -> Entity:
    entity = Entity(id=entity_id, type=kind, x=x, y=y, direction=direction)
    if item is not None:
        entity.output_buffer[item] = 1
    return entity


def _world(state: WorldState) -> FactoryWorld:
    world = FactoryWorld(
        FactoryConfig(),
        junctions=JunctionConfig(enabled=True),
    )
    world.set_state(state)
    return world


def test_default_hashes_are_unchanged() -> None:
    world = FactoryWorld(FactoryConfig())
    world.reset(12345)
    world.run_ticks(40)
    assert world.state_hash() == (
        "e092282f557488cf4acecd8b860269a2d838bf32dc0a80f2dbdc78088117cbbb"
    )
    first = sorted(world.state.entities.values(), key=lambda entity: entity.id)[0]
    world.apply_action(
        Action(
            ActionOp.ROTATE,
            x=first.x,
            y=first.y,
            direction=Direction.NORTH,
        )
    )
    world.run_ticks(10)
    assert world.state_hash() == (
        "46f53d6b9d3cd331b6fed9b08b001ee01b9eae186fc4e740c12cf156e0088a10"
    )


def test_junction_build_is_opt_in_and_masked() -> None:
    default = FactoryWorld(FactoryConfig(width=12, height=8))
    default.set_state(_state([], width=12, height=8))
    with pytest.raises(ActionError, match="junction mode"):
        default.apply_action(
            Action(
                ActionOp.BUILD,
                entity=EntityType.SPLITTER,
                x=0,
                y=0,
                direction=Direction.EAST,
            )
        )
    assert default.action_mask().shape[1] == 5

    junction = FactoryWorld(
        FactoryConfig(width=12, height=8),
        junctions=JunctionConfig(enabled=True),
    )
    junction.set_state(_state([], width=12, height=8))
    mask = junction.junction_action_mask()
    assert mask.shape == (5, 8, 8, 12, 4)
    assert mask[int(ActionOp.BUILD), int(EntityType.SPLITTER), 0, 0, 0]
    assert mask[int(ActionOp.BUILD), int(EntityType.MERGER), 0, 0, 0]
    junction.apply_action(
        Action(
            ActionOp.BUILD,
            entity=EntityType.SPLITTER,
            x=0,
            y=0,
            direction=Direction.EAST,
        )
    )
    assert junction.state.entity_at(0, 0).type is EntityType.SPLITTER


def test_splitter_alternates_outputs_and_phase() -> None:
    splitter = _entity(1, EntityType.SPLITTER, 1, 1, item=Item.ORE)
    east = _entity(2, EntityType.BELT, 2, 1)
    south = _entity(3, EntityType.BELT, 1, 2)
    world = _world(_state([splitter, east, south]))

    world.tick()
    assert splitter.route_phase == 1
    assert east.output_buffer.get(Item.ORE) == 1
    assert south.output_buffer.get(Item.ORE) is None
    routed = [
        event for event in world.state.events if event.kind == "splitter_routed"
    ]
    assert len(routed) == 1
    assert routed[-1].data["phase"] == 0

    splitter.output_buffer[Item.ORE] = 1
    world.tick()
    assert splitter.route_phase == 0
    assert south.output_buffer.get(Item.ORE) == 1
    routed = [
        event for event in world.state.events if event.kind == "splitter_routed"
    ]
    assert len(routed) == 2
    assert routed[-1].data["phase"] == 1


def test_splitter_backpressure_keeps_item_and_phase() -> None:
    splitter = _entity(1, EntityType.SPLITTER, 1, 1, item=Item.ORE)
    east = _entity(2, EntityType.BELT, 2, 1, item=Item.INGOT)
    south = _entity(3, EntityType.BELT, 1, 2)
    world = _world(_state([splitter, east, south]))

    world.tick()
    assert splitter.output_buffer.get(Item.ORE) == 1
    assert splitter.route_phase == 0
    assert splitter.blocked_ticks == 1
    assert not any(event.kind == "splitter_routed" for event in world.state.events)

    del east.output_buffer[Item.INGOT]
    world.tick()
    assert splitter.output_buffer.get(Item.ORE) is None
    assert splitter.route_phase == 1
    assert east.output_buffer.get(Item.ORE) == 1


def test_merger_accepts_one_item_and_lowest_id_wins() -> None:
    merger = _entity(1, EntityType.MERGER, 2, 1)
    west = _entity(2, EntityType.BELT, 1, 1, item=Item.ORE)
    north = _entity(3, EntityType.BELT, 2, 0, Direction.SOUTH, item=Item.ORE)
    east = _entity(4, EntityType.BELT, 3, 1)
    world = _world(_state([merger, west, north, east]))

    world.tick()
    assert merger.output_buffer.get(Item.ORE) == 1
    assert west.output_buffer.get(Item.ORE) is None
    assert north.output_buffer.get(Item.ORE) == 1
    assert north.blocked_ticks == 1
    received = [
        event.data for event in world.state.events if event.kind == "merger_received"
    ]
    assert received == [{"entity_id": 1, "item": "ORE", "from": 2}]

    world.tick()
    assert east.output_buffer.get(Item.ORE) == 1
    assert north.output_buffer.get(Item.ORE) is None
    assert merger.output_buffer.get(Item.ORE) == 1


def test_junction_tick_is_deterministic() -> None:
    def build() -> FactoryWorld:
        splitter = _entity(1, EntityType.SPLITTER, 1, 1, item=Item.ORE)
        east = _entity(2, EntityType.BELT, 2, 1)
        south = _entity(3, EntityType.BELT, 1, 2)
        return _world(_state([splitter, east, south]))

    first = build()
    second = build()
    first.run_ticks(8)
    second.run_ticks(8)
    assert first.state_hash() == second.state_hash()


def test_junction_config_validation() -> None:
    with pytest.raises(ValueError, match="splitter_side"):
        JunctionConfig(splitter_side="left")
    with pytest.raises(ValueError, match="splitter_policy"):
        JunctionConfig(splitter_policy="priority")
    with pytest.raises(ValueError, match="junction_capacity"):
        JunctionConfig(junction_capacity=2)


def test_junction_action_index_round_trip() -> None:
    for entity_type in (EntityType.SPLITTER, EntityType.MERGER):
        action = Action(
            ActionOp.BUILD,
            entity=entity_type,
            x=3,
            y=2,
            direction=Direction.SOUTH,
        )
        index = junction_action_to_index(action, 8, 12)
        assert index_to_junction_action(index, 8, 12) == action
    with pytest.raises(ValueError, match="junction_action_to_index"):
        action_to_index(
            Action(
                ActionOp.BUILD,
                entity=EntityType.SPLITTER,
                x=3,
                y=2,
                direction=Direction.SOUTH,
            ),
            8,
            12,
        )


def test_enabling_junctions_does_not_change_default_state() -> None:
    plain = FactoryWorld(FactoryConfig())
    junction = FactoryWorld(FactoryConfig(), junctions=JunctionConfig(enabled=True))
    plain.reset(12345)
    junction.reset(12345)
    plain.run_ticks(20)
    junction.run_ticks(20)
    assert plain.state_hash() == junction.state_hash()
    assert junction.clone().junctions.enabled is True
