"""Fixed-downstream junction build control.

The agent builds an upstream topology on a fixed site scaffold, then commits.
The world runs 500 ticks and the reward is delivered gears. The downstream is
fixed: one input belt, one assembler, one depot, and a single feed corridor.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from fabline.harness.junction_task import (
    FIXED_DOWNSTREAM,
    JunctionTaskConfig,
    JunctionTaskLayout,
    build_state,
)
from fabline.worlds.factory import (
    Direction,
    EntityType,
    FactoryConfig,
    FactoryWorld,
    Item,
    JunctionConfig,
)
from fabline.worlds.factory.actions import Action, ActionOp
from fabline.worlds.factory.state import TileType

TASK_ID = "factory.junction.control.v1"


@dataclass(frozen=True)
class BuildSite:
    x: int
    y: int
    direction: Direction
    allowed: tuple[EntityType, ...]


SITES: tuple[BuildSite, ...] = (
    BuildSite(1, 1, Direction.EAST, (EntityType.MINER,)),
    BuildSite(6, 0, Direction.SOUTH, (EntityType.MINER,)),
    BuildSite(2, 1, Direction.EAST, (EntityType.BELT,)),
    BuildSite(
        3,
        1,
        Direction.EAST,
        (EntityType.BELT, EntityType.FURNACE, EntityType.SPLITTER),
    ),
    BuildSite(
        4, 1, Direction.EAST, (EntityType.BELT, EntityType.FURNACE)
    ),
    BuildSite(
        5, 1, Direction.EAST, (EntityType.BELT, EntityType.FURNACE)
    ),
    BuildSite(
        6,
        1,
        Direction.EAST,
        (EntityType.BELT, EntityType.FURNACE, EntityType.MERGER),
    ),
    BuildSite(
        7,
        1,
        Direction.EAST,
        (EntityType.BELT, EntityType.FURNACE, EntityType.MERGER),
    ),
    BuildSite(3, 2, Direction.EAST, (EntityType.BELT,)),
    BuildSite(
        4, 2, Direction.EAST, (EntityType.BELT, EntityType.FURNACE)
    ),
    BuildSite(
        5, 2, Direction.EAST, (EntityType.BELT, EntityType.FURNACE)
    ),
    BuildSite(
        6, 2, Direction.EAST, (EntityType.BELT, EntityType.FURNACE)
    ),
    BuildSite(7, 2, Direction.NORTH, (EntityType.BELT,)),
)

BUILD_ACTIONS: tuple[tuple[int, EntityType], ...] = tuple(
    (site_index, entity_type)
    for site_index, site in enumerate(SITES)
    for entity_type in site.allowed
)
COMMIT_INDEX = len(BUILD_ACTIONS)


@dataclass(frozen=True)
class JunctionControlConfig:
    ticks: int = 500
    max_builds: int = 12
    entity_budget: int = 16
    seed: int = 0
    build_interval: int = 0

    def __post_init__(self) -> None:
        if self.ticks <= 0:
            raise ValueError("ticks must be positive")
        if self.max_builds <= 0:
            raise ValueError("max_builds must be positive")
        if self.entity_budget < len(FIXED_DOWNSTREAM) + 1:
            raise ValueError("entity_budget is too small")
        if self.build_interval < 0 or self.build_interval >= self.ticks:
            raise ValueError("build_interval must be in [0, ticks)")


def build_action_for(site_index: int, entity_type: EntityType) -> int:
    for index, (candidate_site, candidate_type) in enumerate(BUILD_ACTIONS):
        if candidate_site == site_index and candidate_type is entity_type:
            return index
    raise ValueError(
        f"site {site_index} cannot build {entity_type.name}"
    )


def observation_size() -> int:
    return sum(1 + len(site.allowed) for site in SITES) + 2


class JunctionControlEnv:
    """A one-episode build planner with a fixed downstream line."""

    def __init__(self, config: JunctionControlConfig | None = None) -> None:
        self.config = config or JunctionControlConfig()
        self.world: FactoryWorld | None = None
        self.steps = 0
        self.done = False
        self.reward = 0.0

    def reset(self, seed: int | None = None) -> np.ndarray:
        del seed
        task_config = JunctionTaskConfig(
            ticks=self.config.ticks,
            width=16,
            height=8,
        )
        layout = JunctionTaskLayout("empty", (), "fixed downstream only")
        state = build_state(layout, task_config)
        for site in SITES:
            if EntityType.MINER in site.allowed:
                state.set_tile(site.x, site.y, TileType.ORE)
        self.world = FactoryWorld(
            FactoryConfig(
                width=16,
                height=8,
                ticks_per_episode=self.config.ticks,
                entity_budget=self.config.entity_budget,
            ),
            junctions=JunctionConfig(enabled=True),
        )
        self.world.set_state(state)
        self.steps = 0
        self.done = False
        self.reward = 0.0
        return self.observe()

    def _require_world(self) -> FactoryWorld:
        if self.world is None:
            raise RuntimeError("environment is not reset")
        return self.world

    def observe(self) -> np.ndarray:
        world = self._require_world()
        values: list[float] = []
        for site in SITES:
            entity = world.state.entity_at(site.x, site.y)
            row = [0.0] * (1 + len(site.allowed))
            if entity is None:
                row[0] = 1.0
            else:
                row[1 + site.allowed.index(entity.type)] = 1.0
            values.extend(row)
        values.append(self.steps / max(1, self.config.max_builds))
        values.append(len(world.state.entities) / self.config.entity_budget)
        return np.asarray(values, dtype=np.float32)

    def action_mask(self) -> np.ndarray:
        world = self._require_world()
        mask = np.zeros(len(BUILD_ACTIONS) + 1, dtype=bool)
        mask[COMMIT_INDEX] = True
        if self.steps >= self.config.max_builds:
            return mask
        if len(world.state.entities) >= self.config.entity_budget:
            return mask
        for index, (site_index, _) in enumerate(BUILD_ACTIONS):
            site = SITES[site_index]
            if world.state.entity_at(site.x, site.y) is None:
                mask[index] = True
        return mask

    def step(
        self, action: int
    ) -> tuple[np.ndarray, float, bool, dict[str, Any]]:
        world = self._require_world()
        if self.done:
            raise RuntimeError("episode is done")
        if action < 0 or action >= len(BUILD_ACTIONS) + 1:
            raise ValueError("action index is out of range")
        if action == COMMIT_INDEX:
            world.run_ticks(max(0, self.config.ticks - world.state.tick))
            return self._finish()
        if self.steps >= self.config.max_builds:
            raise ValueError("build limit reached; commit is required")
        if not self.action_mask()[action]:
            raise ValueError("action is not legal")
        site_index, entity_type = BUILD_ACTIONS[action]
        site = SITES[site_index]
        world.apply_action(
            Action(
                ActionOp.BUILD,
                entity=entity_type,
                x=site.x,
                y=site.y,
                direction=site.direction,
            )
        )
        self.steps += 1
        if self.config.build_interval:
            world.run_ticks(
                min(
                    self.config.build_interval,
                    max(0, self.config.ticks - world.state.tick),
                )
            )
        if world.done:
            return self._finish()
        return self.observe(), 0.0, False, {"builds": self.steps}

    def _finish(self) -> tuple[np.ndarray, float, bool, dict[str, Any]]:
        world = self._require_world()
        self.done = True
        self.reward = float(world.state.delivered.get(Item.GEAR, 0))
        info = {
            "gears": int(self.reward),
            "score": world.state.score,
            "blocked_ticks": sum(
                entity.blocked_ticks
                for entity in world.state.entities.values()
            ),
            "state_hash": world.state_hash(),
            "builds": self.steps,
            "tick": world.state.tick,
        }
        return self.observe(), self.reward, True, info

    def state_hash(self) -> str:
        return self._require_world().state_hash()
