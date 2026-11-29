"""Dynamic order arrivals with task-layer inventory and a demand signal."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Any

import numpy as np

from fabline.env.orders import Order
from fabline.env.production_mix import ProductionMixConfig, ProductionMixEnv
from fabline.worlds.factory.config import FactoryConfig
from fabline.worlds.factory.state import Item

ORDER_ARRIVAL_TASK_ID = "factory.orders.arrival.v1"
ORDER_ARRIVAL_TASK_VERSION = "0.1.0"

ORDER_ARRIVAL_FEATURES = (
    "active_orders_norm",
    "remaining_units_norm",
    "nearest_deadline_norm",
    "gear_remaining_norm",
    "component_remaining_norm",
    "fulfilled_value_norm",
    "failed_units_norm",
    "inventory_gear_norm",
    "inventory_component_norm",
    "next_arrival_norm",
    "forecast_gear",
    "forecast_component",
    "forecast_available",
)


@dataclass(frozen=True)
class OrderArrivalConfig:
    episode_ticks: int = 300
    decision_interval: int = 10
    success_value: int = 230
    order_count: int = 5
    first_arrival: int = 0
    arrival_interval: int = 60
    arrival_jitter: int = 10
    deadline_min: int = 20
    deadline_max: int = 40
    quantity_min: int = 3
    quantity_max: int = 8
    value_min: int = 10
    value_max: int = 25
    signal_accuracy: float = 0.7
    failed_penalty_fraction: float = 0.5
    seed_offset: int = 59

    def __post_init__(self) -> None:
        if self.episode_ticks <= 0 or self.decision_interval <= 0:
            raise ValueError("episode/decision ticks must be positive")
        if self.success_value < 0:
            raise ValueError("success_value must be non-negative")
        if self.order_count <= 0:
            raise ValueError("order_count must be positive")
        if self.first_arrival < 0 or self.arrival_interval <= 0:
            raise ValueError("arrival schedule must be positive")
        if self.arrival_jitter < 0:
            raise ValueError("arrival_jitter must be non-negative")
        if not 0 < self.quantity_min <= self.quantity_max:
            raise ValueError("invalid quantity range")
        if not 0 < self.deadline_min <= self.deadline_max:
            raise ValueError("invalid deadline range")
        if not 0 <= self.value_min <= self.value_max:
            raise ValueError("invalid value range")
        if not 0.0 <= self.signal_accuracy <= 1.0:
            raise ValueError("signal accuracy must be in [0, 1]")
        if not 0.0 <= self.failed_penalty_fraction <= 1.0:
            raise ValueError("failed penalty fraction must be in [0, 1]")
        last = self.first_arrival + (self.order_count - 1) * self.arrival_interval
        if last + self.arrival_jitter >= self.episode_ticks - 20:
            raise ValueError("arrival schedule exceeds the episode")


def generate_arrival_orders(
    cfg: OrderArrivalConfig, seed: int, episode_ticks: int
) -> list[Order]:
    rng = random.Random(seed * 104729 + cfg.seed_offset)
    items = (Item.GEAR, Item.COMPONENT)
    orders: list[Order] = []
    for index in range(cfg.order_count):
        arrival = cfg.first_arrival + index * cfg.arrival_interval
        if cfg.arrival_jitter:
            arrival += rng.randint(-cfg.arrival_jitter, cfg.arrival_jitter)
        arrival = max(0, min(episode_ticks - 20, arrival))
        deadline = arrival + rng.randint(cfg.deadline_min, cfg.deadline_max)
        deadline = min(episode_ticks - 20, max(arrival + 10, deadline))
        item = items[rng.randrange(len(items))]
        orders.append(
            Order(
                id=index + 1,
                item=item,
                quantity=rng.randint(cfg.quantity_min, cfg.quantity_max),
                deadline=deadline,
                value_per_unit=rng.randint(cfg.value_min, cfg.value_max),
                arrival=arrival,
            )
        )
    orders.sort(key=lambda order: (order.arrival, order.deadline, order.id))
    return orders


class OrderArrivalObservation:
    """Production view plus revealed orders, inventory, and next forecast."""

    def __init__(self, config: FactoryConfig) -> None:
        self.config = config

    def observe(
        self,
        production_observation: np.ndarray,
        orders: list[Order],
        inventory: dict[Item, int],
        info: dict[str, Any],
    ) -> np.ndarray:
        active = [order for order in orders if order.remaining > 0]
        total_units = max(1, sum(order.quantity for order in orders))
        remaining = sum(order.remaining for order in active)
        gear = sum(
            order.remaining for order in active if order.item is Item.GEAR
        )
        component = sum(
            order.remaining
            for order in active
            if order.item is Item.COMPONENT
        )
        nearest = (
            min(order.deadline for order in active) - int(info["tick"])
            if active
            else 0
        )
        forecast = info.get("forecast_item")
        extra = np.asarray(
            (
                len(active) / max(1, len(orders)),
                remaining / total_units,
                max(0, nearest) / max(1, self.config.ticks_per_episode),
                gear / total_units,
                component / total_units,
                float(info["fulfilled_value"]) / 1000.0,
                float(info["failed_units"]) / total_units,
                inventory.get(Item.GEAR, 0) / 20.0,
                inventory.get(Item.COMPONENT, 0) / 20.0,
                max(0, int(info["next_arrival_in"]))
                / max(1, self.config.ticks_per_episode),
                1.0 if forecast == "GEAR" else 0.0,
                1.0 if forecast == "COMPONENT" else 0.0,
                1.0 if forecast is not None else 0.0,
            ),
            dtype=np.float32,
        )
        return np.concatenate(
            [production_observation, extra]
        ).astype(np.float32)


class OrderArrivalEnv:
    """Choose gear/component while orders arrive over time into inventory."""

    n_actions = 2
    ACTION_NAMES = ("gear", "component")

    def __init__(
        self,
        config: FactoryConfig,
        mix: ProductionMixConfig | None = None,
        arrivals: OrderArrivalConfig | None = None,
    ) -> None:
        self.config = config
        self.mix = mix or ProductionMixConfig(
            episode_ticks=config.ticks_per_episode
        )
        self.arrival_config = arrivals or OrderArrivalConfig(
            episode_ticks=config.ticks_per_episode
        )
        if self.arrival_config.episode_ticks != config.ticks_per_episode:
            raise ValueError(
                "arrival episode_ticks must equal config.ticks_per_episode"
            )
        self.base = ProductionMixEnv(config, self.mix)
        self.observation = OrderArrivalObservation(config)
        self.schedule: list[Order] = []
        self.orders: list[Order] = []
        self.arrived_ids: set[int] = set()
        self.inventory: dict[Item, int] = {}
        self.forecasts: dict[int, Item] = {}
        self.reset(0)

    def reset(self, seed: int = 0) -> tuple[np.ndarray, dict[str, Any]]:
        production_observation, _ = self.base.reset(seed)
        self.seed = seed
        self.schedule = generate_arrival_orders(
            self.arrival_config, seed, self.config.ticks_per_episode
        )
        rng = random.Random(seed * 104_729 + 97)
        self.forecasts = {
            order.id: (
                order.item
                if rng.random() < self.arrival_config.signal_accuracy
                else (
                    Item.COMPONENT
                    if order.item is Item.GEAR
                    else Item.GEAR
                )
            )
            for order in self.schedule
        }
        self.orders = []
        self.arrived_ids = set()
        self.inventory = {Item.GEAR: 0, Item.COMPONENT: 0}
        self.fulfilled_value = 0
        self.failed_units = 0
        self.penalty = 0.0
        self.forecast_hits = 0
        self.forecast_total = 0
        self.wasted = 0
        self.switches = 0
        self.last_action = "gear"
        self._reveal(0)
        info = self._info()
        return (
            self.observation.observe(
                production_observation, self.orders, self.inventory, info
            ),
            info,
        )

    def _reveal(self, tick: int) -> None:
        for order in self.schedule:
            if order.id not in self.arrived_ids and order.arrival <= tick:
                self.arrived_ids.add(order.id)
                self.orders.append(order)
                if order.id in self.forecasts and order.arrival > 0:
                    self.forecast_total += 1
                    if self.forecasts[order.id] is order.item:
                        self.forecast_hits += 1
        self.orders.sort(key=lambda order: (order.deadline, order.id))

    def _fulfill(self, tick: int) -> float:
        delivered = 0.0
        for order in sorted(
            self.orders, key=lambda item: (item.deadline, item.id)
        ):
            if order.remaining <= 0 or order.deadline < tick:
                continue
            available = self.inventory.get(order.item, 0)
            take = min(available, order.remaining)
            if take <= 0:
                continue
            order.fulfilled += take
            self.inventory[order.item] = available - take
            value = take * order.value_per_unit
            self.fulfilled_value += value
            delivered += value
        return delivered

    def _expire(self, tick: int) -> float:
        penalty = 0.0
        for order in self.orders:
            if order.remaining <= 0 or order.deadline >= tick:
                continue
            lost = order.remaining
            order.failed += lost
            self.failed_units += lost
            amount = (
                lost
                * order.value_per_unit
                * self.arrival_config.failed_penalty_fraction
            )
            self.penalty += amount
            penalty += amount
        return penalty

    def action_mask(self) -> np.ndarray:
        return np.asarray([True, True], dtype=bool)

    def step(
        self,
        action: int,
    ) -> tuple[np.ndarray, float, bool, bool, dict[str, Any]]:
        if action < 0 or action >= self.n_actions:
            raise ValueError(f"action {action} is outside the action space")
        previous_recipe = self.base.world.state.production_recipe
        if previous_recipe != action:
            self.switches += 1
        before = dict(self.base.world.state.delivered)
        production_observation, _, terminated, truncated, _ = self.base.step(
            action
        )
        after = dict(self.base.world.state.delivered)
        for item in (Item.GEAR, Item.COMPONENT):
            new_units = int(after.get(item, 0) - before.get(item, 0))
            if new_units > 0:
                self.inventory[item] = (
                    self.inventory.get(item, 0) + new_units
                )
        tick = self.base.world.state.tick
        self._reveal(tick)
        fulfilled = self._fulfill(tick)
        penalty = self._expire(tick)
        reward = fulfilled - penalty
        self.last_action = self.ACTION_NAMES[action]
        info = self._info()
        done = terminated or truncated
        if done:
            self.wasted = sum(self.inventory.values())
            info["wasted"] = self.wasted
        return (
            self.observation.observe(
                production_observation, self.orders, self.inventory, info
            ),
            reward,
            done,
            truncated,
            info,
        )

    def _next_unrevealed(self) -> Order | None:
        for order in self.schedule:
            if order.id not in self.arrived_ids:
                return order
        return None

    def _info(self) -> dict[str, Any]:
        tick = self.base.world.state.tick
        next_order = self._next_unrevealed()
        forecast = (
            self.forecasts.get(next_order.id) if next_order is not None else None
        )
        return {
            "tick": tick,
            "score": self.base.world.state.score,
            "fulfilled_value": self.fulfilled_value,
            "failed_units": self.failed_units,
            "penalty": self.penalty,
            "wasted": self.wasted,
            "switches": self.switches,
            "production_recipe": self.base.world.state.production_recipe,
            "inventory": {
                "GEAR": self.inventory.get(Item.GEAR, 0),
                "COMPONENT": self.inventory.get(Item.COMPONENT, 0),
            },
            "next_arrival_in": (
                max(0, next_order.arrival - tick)
                if next_order is not None
                else 0
            ),
            "forecast_item": (
                forecast.name if forecast is not None else None
            ),
            "forecast_hits": self.forecast_hits,
            "forecast_total": self.forecast_total,
            "success": self.fulfilled_value >= self.arrival_config.success_value,
            "last_action": self.last_action,
            "orders": [
                {
                    "id": order.id,
                    "item": order.item.name,
                    "quantity": order.quantity,
                    "deadline": order.deadline,
                    "value": order.value_per_unit,
                    "fulfilled": order.fulfilled,
                    "failed": order.failed,
                    "arrival": order.arrival,
                }
                for order in self.orders
            ],
        }
