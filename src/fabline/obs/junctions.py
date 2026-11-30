"""Graph observation for junction-enabled worlds.

The view includes every entity type plus splitter/merger channels, route phase,
held item, and both splitter push edges. It is the only valid entity view for a
state that contains a junction entity.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from fabline.worlds.factory.config import FactoryConfig
from fabline.worlds.factory.junctions import JunctionConfig
from fabline.worlds.factory.state import (
    Direction,
    EntityType,
    Item,
    WorldState,
)

from .base import ObservationSpec, craft_ticks

TYPE_ORDER = (
    EntityType.MINER,
    EntityType.BELT,
    EntityType.FURNACE,
    EntityType.ASSEMBLER,
    EntityType.DEPOT,
    EntityType.SPLITTER,
    EntityType.MERGER,
)
HELD_ORDER = (
    None,
    Item.ORE,
    Item.INGOT,
    Item.GEAR,
    Item.COMPONENT,
)

JUNCTION_FEATURES = (
    "type_miner",
    "type_belt",
    "type_furnace",
    "type_assembler",
    "type_depot",
    "type_splitter",
    "type_merger",
    "x_norm",
    "y_norm",
    "dir_north",
    "dir_east",
    "dir_south",
    "dir_west",
    "input_total_norm",
    "output_total_norm",
    "craft_progress_norm",
    "blocked_norm",
    "built_tick_norm",
    "route_phase",
    "held_none",
    "held_ore",
    "held_ingot",
    "held_gear",
    "held_component",
)

_TYPE_OFFSET = 0
_X = len(TYPE_ORDER)
_Y = _X + 1
_DIR_OFFSET = _Y + 1
_INPUT = _DIR_OFFSET + 4
_OUTPUT = _INPUT + 1
_CRAFT = _OUTPUT + 1
_BLOCKED = _CRAFT + 1
_BUILT = _BLOCKED + 1
_ROUTE = _BUILT + 1
_HELD_OFFSET = _ROUTE + 1


@dataclass(frozen=True)
class JunctionGraphObservation:
    entity_features: np.ndarray
    entity_mask: np.ndarray
    adjacency: np.ndarray
    feature_names: tuple[str, ...]

    def flatten(self) -> np.ndarray:
        return np.concatenate(
            [
                self.entity_features.reshape(-1),
                self.entity_mask.astype(np.float32),
                self.adjacency.reshape(-1),
            ]
        ).astype(np.float32)


class JunctionsObservation:
    """A padded entity graph with explicit splitter/merger features."""

    def __init__(
        self,
        config: FactoryConfig,
        junctions: JunctionConfig | None = None,
    ) -> None:
        self.config = config
        self.junctions = junctions or JunctionConfig(enabled=True)
        self.max_entities = min(config.entity_budget, 32)
        self.spec = ObservationSpec(
            name="junctions",
            version="0.1.0",
            shape=None,
            feature_names=JUNCTION_FEATURES,
            format="graph",
        )

    def observe(self, state: WorldState) -> JunctionGraphObservation:
        size = self.max_entities
        features = np.zeros(
            (size, len(JUNCTION_FEATURES)), dtype=np.float32
        )
        mask = np.zeros(size, dtype=bool)
        adjacency = np.zeros((size, size), dtype=np.float32)

        entities = sorted(
            state.entities.values(), key=lambda entity: entity.id
        )[:size]
        index_by_id = {
            entity.id: index for index, entity in enumerate(entities)
        }

        for index, entity in enumerate(entities):
            mask[index] = True
            features[index, _TYPE_OFFSET + TYPE_ORDER.index(entity.type)] = 1.0
            features[index, _X] = entity.x / max(1, state.width - 1)
            features[index, _Y] = entity.y / max(1, state.height - 1)
            features[index, _DIR_OFFSET + int(entity.direction)] = 1.0
            features[index, _INPUT] = entity.total_input() / 10.0
            features[index, _OUTPUT] = entity.total_output() / 10.0
            ticks = craft_ticks(self.config, entity.type)
            if ticks:
                features[index, _CRAFT] = entity.craft_progress / ticks
            features[index, _BLOCKED] = entity.blocked_ticks / 100.0
            features[index, _BUILT] = entity.built_tick / max(1, state.tick)
            features[index, _ROUTE] = 1.0 if entity.route_phase else 0.0
            held = (
                min(entity.output_buffer, key=int)
                if entity.output_buffer
                else None
            )
            features[index, _HELD_OFFSET + HELD_ORDER.index(held)] = 1.0

            directions = [entity.direction]
            if entity.type is EntityType.SPLITTER:
                directions.append(self._side(entity.direction))
            for direction in directions:
                dx, dy = direction.delta
                target = state.occupancy.get(
                    (entity.x + dx, entity.y + dy)
                )
                if target is not None and target in index_by_id:
                    adjacency[index, index_by_id[target]] = 1.0

        return JunctionGraphObservation(
            entity_features=features,
            entity_mask=mask,
            adjacency=adjacency,
            feature_names=JUNCTION_FEATURES,
        )

    def _side(self, direction: Direction) -> Direction:
        if self.junctions.splitter_side == "counterclockwise":
            return Direction((int(direction) - 1) % 4)
        return Direction((int(direction) + 1) % 4)

    def flatten(self, observation: JunctionGraphObservation) -> np.ndarray:
        return observation.flatten()
