from __future__ import annotations

import numpy as np
import pytest

from fabline.obs import (
    EntitiesObservation,
    GridObservation,
    JunctionGraphObservation,
    JunctionsObservation,
    LineStateObservation,
    PowerObservation,
    SensorsObservation,
    VectorObservation,
    build_observation,
)
from fabline.obs.production import ProductionObservation
from fabline.worlds.factory import (
    Direction,
    EntityType,
    FactoryConfig,
    FactoryWorld,
    Item,
    JunctionConfig,
)
from fabline.worlds.factory.faults import FaultConfig
from fabline.worlds.factory.power import PowerConfig
from fabline.worlds.factory.state import (
    Entity,
    TileType,
    WorldState,
    empty_delivered,
)


def _state() -> WorldState:
    width, height = 7, 5
    state = WorldState(
        tick=10,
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
    entities = [
        Entity(
            id=1,
            type=EntityType.SPLITTER,
            x=1,
            y=1,
            direction=Direction.EAST,
            route_phase=1,
        ),
        Entity(
            id=2,
            type=EntityType.BELT,
            x=2,
            y=1,
            direction=Direction.EAST,
        ),
        Entity(
            id=3,
            type=EntityType.BELT,
            x=1,
            y=2,
            direction=Direction.EAST,
        ),
        Entity(
            id=4,
            type=EntityType.MERGER,
            x=3,
            y=1,
            direction=Direction.EAST,
        ),
        Entity(
            id=5,
            type=EntityType.DEPOT,
            x=4,
            y=1,
            direction=Direction.EAST,
        ),
    ]
    entities[0].output_buffer[Item.ORE] = 1
    entities[3].output_buffer[Item.INGOT] = 1
    for entity in entities:
        state.entities[entity.id] = entity
        state.occupancy[(entity.x, entity.y)] = entity.id
        state.next_entity_id = max(state.next_entity_id, entity.id + 1)
    return state


def test_junctions_view_encodes_types_phase_items_and_edges() -> None:
    adapter = JunctionsObservation(FactoryConfig(), JunctionConfig(enabled=True))
    assert adapter.spec.name == "junctions"
    assert adapter.spec.version == "0.1.0"
    assert adapter.spec.format == "graph"
    observation = adapter.observe(_state())
    assert isinstance(observation, JunctionGraphObservation)
    assert observation.entity_features.shape == (32, 24)
    features = observation.entity_features
    # Sorted by ID: splitter=0, east belt=1, south belt=2, merger=3, depot=4.
    assert features[0, 5] == 1.0  # splitter type channel
    assert features[0, 18] == 1.0  # route phase
    assert features[0, 20] == 1.0  # held ore
    assert features[3, 6] == 1.0  # merger type channel
    assert features[3, 21] == 1.0  # held ingot
    assert observation.adjacency[0, 1] == 1.0  # primary east
    assert observation.adjacency[0, 2] == 1.0  # clockwise south
    assert observation.adjacency[3, 4] == 1.0  # merger forward
    flattened = adapter.flatten(observation)
    assert flattened.ndim == 1
    assert np.isfinite(flattened).all()


def test_base_views_reject_junction_states() -> None:
    state = _state()
    config = FactoryConfig()
    views = [
        GridObservation(config),
        EntitiesObservation(config),
        VectorObservation(config),
        ProductionObservation(config),
        LineStateObservation(config),
        SensorsObservation(config, FaultConfig()),
        PowerObservation(config, PowerConfig()),
    ]
    for view in views:
        with pytest.raises(ValueError, match="junctions observation"):
            view.observe(state)


def test_junctions_builder_and_default_views() -> None:
    config = FactoryConfig()
    adapter = build_observation(
        "junctions", config, junctions=JunctionConfig(enabled=True)
    )
    assert isinstance(adapter, JunctionsObservation)

    world = FactoryWorld(config)
    world.reset(12345)
    assert GridObservation(config).observe(world.state).shape == (
        config.height,
        config.width,
        6,
    )
    assert EntitiesObservation(config).observe(world.state).entity_features.shape[1] == 16
    assert VectorObservation(config).observe(world.state).shape == (18,)


def test_junctions_view_is_deterministic() -> None:
    adapter = JunctionsObservation(FactoryConfig(), JunctionConfig(enabled=True))
    first = adapter.observe(_state())
    second = adapter.observe(_state())
    assert np.array_equal(first.entity_features, second.entity_features)
    assert np.array_equal(first.adjacency, second.adjacency)


def test_counterclockwise_splitter_edge() -> None:
    state = _state()
    north = Entity(
        id=6,
        type=EntityType.BELT,
        x=1,
        y=0,
        direction=Direction.EAST,
    )
    state.entities[north.id] = north
    state.occupancy[(north.x, north.y)] = north.id
    adapter = JunctionsObservation(
        FactoryConfig(),
        JunctionConfig(enabled=True, splitter_side="counterclockwise"),
    )
    observation = adapter.observe(state)
    assert observation.adjacency[0, 5] == 1.0
    assert observation.adjacency[0, 1] == 1.0


def test_junction_observation_headless_smoke() -> None:
    world = FactoryWorld(
        FactoryConfig(),
        junctions=JunctionConfig(enabled=True),
    )
    world.set_state(_state())
    adapter = JunctionsObservation(world.config, world.junctions)
    hashes: set[str] = set()
    for _ in range(200):
        world.tick()
        observation = adapter.observe(world.state)
        assert observation.entity_features.shape == (32, 24)
        hashes.add(world.state_hash())
    assert len(hashes) > 1
