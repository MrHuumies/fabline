"""Junction route control on a shared ore input.

One miner feeds a junction belt that can route ore to:
- a short ingot branch (furnace -> depot);
- a longer gear branch (furnace -> assembler -> depot).

A seeded branch-price schedule changes the value of each branch. The task layer
rotates the junction at decision time using the canonical ROTATE action. The
junction layout is fixed; the price schedule provides episode variation.
"""

from __future__ import annotations

import copy
import random
from dataclasses import dataclass
from typing import Any

import numpy as np

from fabline.worlds.factory.actions import Action, ActionOp
from fabline.worlds.factory.config import FactoryConfig
from fabline.worlds.factory.generator import SCENARIOS
from fabline.worlds.factory.state import Entity, EntityType, Item
from fabline.worlds.factory.world import FactoryWorld

JUNCTION_ROUTE_TASK_ID = "factory.spatial.junction-route.v1"
JUNCTION_ROUTE_TASK_VERSION = "0.1.0"

OBSERVATION_FEATURES = (
    "tick_norm",
    "task_score_norm",
    "world_score_norm",
    "price_a_norm",
    "price_b_norm",
    "route_a",
    "route_b",
    "a_furnace_input",
    "a_furnace_craft",
    "a_furnace_blocked",
    "b_furnace_input",
    "b_furnace_craft",
    "b_assembler_input",
    "b_assembler_craft",
    "b_furnace_blocked",
    "junction_blocked",
    "ingots_norm",
    "gears_norm",
)


@dataclass(frozen=True)
class JunctionRouteConfig:
    episode_ticks: int = 500
    decision_interval: int = 10
    block_ticks: int = 50
    high_price: int = 3
    low_price: int = 1
    success_score: int = 700

    def __post_init__(self) -> None:
        if self.episode_ticks <= 0 or self.decision_interval <= 0:
            raise ValueError("episode and decision ticks must be positive")
        if self.block_ticks <= 0:
            raise ValueError("block_ticks must be positive")
        if self.high_price <= 0 or self.low_price <= 0:
            raise ValueError("prices must be positive")
        if self.high_price < self.low_price:
            raise ValueError("high_price must be >= low_price")
        if self.success_score < 0:
            raise ValueError("success_score must be non-negative")


class JunctionRouteEnv:
    """Route a shared ore stream between an ingot and a gear branch."""

    n_actions = 2
    ACTION_NAMES = ("route_a", "route_b")

    def __init__(
        self,
        config: FactoryConfig | None = None,
        route: JunctionRouteConfig | None = None,
    ) -> None:
        self.config = config or FactoryConfig(
            width=16,
            height=12,
            ticks_per_episode=500,
            decision_interval=10,
            entity_budget=32,
            rock_density=0.0,
            ore_patches=1,
            starter_line=True,
            emit_events=True,
        )
        self.route = route or JunctionRouteConfig()
        if self.config.ticks_per_episode != self.route.episode_ticks:
            raise ValueError(
                "route.episode_ticks must equal config.ticks_per_episode"
            )
        self.scenario = SCENARIOS["junction_gear"]
        if self.scenario.junction is None:
            raise RuntimeError("junction scenario is missing its coordinates")
        self.junction_x, self.junction_y = self.scenario.junction
        self.route_a = self.scenario.route_a
        self.route_b = self.scenario.route_b
        if self.route_a is None or self.route_b is None:
            raise RuntimeError("junction scenario is missing routes")
        self.world = FactoryWorld(self.config)
        self.prices: list[tuple[int, int]] = []
        self.task_score = 0.0
        self.total_reward = 0.0
        self.steps = 0
        self.last_delivered: dict[Item, int] = {}
        self.last_action = "route_a"
        self.last_reward = 0.0
        self.reset(0)

    def reset(self, seed: int = 0) -> tuple[np.ndarray, dict[str, Any]]:
        self.seed = seed
        self.world.reset(seed, self.scenario)
        rng = random.Random(seed * 104_729 + 71)
        blocks = max(1, self.route.episode_ticks // self.route.block_ticks)
        self.prices = []
        for _ in range(blocks):
            if rng.random() < 0.5:
                self.prices.append(
                    (self.route.high_price, self.route.low_price)
                )
            else:
                self.prices.append(
                    (self.route.low_price, self.route.high_price)
                )
        self.task_score = 0.0
        self.total_reward = 0.0
        self.steps = 0
        self.last_action = "route_a"
        self.last_reward = 0.0
        self.last_delivered = dict(self.world.state.delivered)
        self._set_route(0)
        return self._observation(), self._info()

    # -- actions --------------------------------------------------------

    def action_mask(self) -> np.ndarray:
        return np.asarray([True, True], dtype=bool)

    def step(
        self,
        action: int,
    ) -> tuple[np.ndarray, float, bool, bool, dict[str, Any]]:
        if action < 0 or action >= self.n_actions:
            raise ValueError(f"action {action} is outside the action space")
        self._set_route(action)
        score_before = self.task_score
        for _ in range(self.route.decision_interval):
            if self.world.done:
                break
            before = dict(self.world.state.delivered)
            self.world.tick()
            after = dict(self.world.state.delivered)
            block = min(
                len(self.prices) - 1,
                max(0, (self.world.state.tick - 1) // self.route.block_ticks),
            )
            price_a, price_b = self.prices[block]
            ingots = (
                after.get(Item.INGOT, 0) - before.get(Item.INGOT, 0)
            )
            gears = after.get(Item.GEAR, 0) - before.get(Item.GEAR, 0)
            self.task_score += (
                ingots * 2 * price_a + gears * 10 * price_b
            )
            self.last_delivered = after
        reward = float(self.task_score - score_before)
        self.total_reward += reward
        self.steps += 1
        self.last_action = self.ACTION_NAMES[action]
        self.last_reward = reward
        info = self._info()
        info["illegal"] = False
        return (
            self._observation(),
            reward,
            self.world.done,
            False,
            info,
        )

    def _junction(self, world: FactoryWorld | None = None) -> Entity:
        target = world or self.world
        entity = next(
            (
                item
                for item in target.state.entities.values()
                if (item.x, item.y) == (self.junction_x, self.junction_y)
            ),
            None,
        )
        if entity is None or entity.type is not EntityType.BELT:
            raise RuntimeError("junction belt is missing")
        return entity

    def _set_route(self, action: int) -> None:
        direction = self.route_a if action == 0 else self.route_b
        assert direction is not None
        self.world.apply_action(
            Action(
                ActionOp.ROTATE,
                x=self.junction_x,
                y=self.junction_y,
                direction=direction,
            )
        )

    # -- observation ----------------------------------------------------

    def _observation(self) -> np.ndarray:
        a_furnace = self._entity(5, 5)
        b_furnace = self._entity(5, 6)
        b_assembler = self._entity(7, 6)
        junction = self._junction()
        block = min(
            len(self.prices) - 1,
            max(0, (self.world.state.tick - 1) // self.route.block_ticks),
        )
        price_a, price_b = self.prices[block]
        route = int(junction.direction is self.route_b)
        values = (
            self.world.state.tick / max(1, self.route.episode_ticks),
            self.task_score / 1000.0,
            self.world.state.score / 1000.0,
            price_a / max(1, self.route.high_price),
            price_b / max(1, self.route.high_price),
            1.0 if route == 0 else 0.0,
            1.0 if route == 1 else 0.0,
            a_furnace.total_input() / 4.0,
            a_furnace.craft_progress / 8.0,
            a_furnace.blocked_ticks / 100.0,
            b_furnace.total_input() / 4.0,
            b_furnace.craft_progress / 8.0,
            b_assembler.total_input() / 6.0,
            b_assembler.craft_progress / 12.0,
            b_furnace.blocked_ticks / 100.0,
            junction.blocked_ticks / 100.0,
            self.world.state.delivered.get(Item.INGOT, 0) / 100.0,
            self.world.state.delivered.get(Item.GEAR, 0) / 100.0,
        )
        return np.asarray(values, dtype=np.float32)

    def _entity(self, x: int, y: int) -> Entity:
        entity = self.world.state.entity_at(x, y)
        if entity is None:
            raise RuntimeError(f"expected an entity at ({x}, {y})")
        return entity

    def _info(self) -> dict[str, Any]:
        junction = self._junction()
        block = min(
            len(self.prices) - 1,
            max(0, (self.world.state.tick - 1) // self.route.block_ticks),
        )
        price_a, price_b = self.prices[block]
        return {
            "score": float(self.task_score),
            "world_score": self.world.state.score,
            "tick": self.world.state.tick,
            "route": "route_a" if junction.direction is self.route_a else "route_b",
            "price_a": price_a,
            "price_b": price_b,
            "ingots": self.world.state.delivered.get(Item.INGOT, 0),
            "gears": self.world.state.delivered.get(Item.GEAR, 0),
            "steps": self.steps,
            "total_reward": self.total_reward,
            "last_action": self.last_action,
            "last_reward": self.last_reward,
            "success": self.task_score >= self.route.success_score,
        }

    # -- replay ---------------------------------------------------------

    def clone(self) -> JunctionRouteEnv:
        clone = copy.copy(self)
        clone.world = self.world.clone(keep_events=False)
        clone.prices = list(self.prices)
        clone.last_delivered = dict(self.last_delivered)
        return clone
