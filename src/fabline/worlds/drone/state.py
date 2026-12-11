"""Canonical state for the 2D drone world."""

from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import Any

from fabline.core.hashing import canonical_hash


def _number(value: float) -> float:
    return round(float(value), 8)


@dataclass(frozen=True)
class DroneBody:
    id: int
    x: float
    y: float
    vx: float
    vy: float
    battery: float
    alive: bool = True

    def canonical(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "x": _number(self.x),
            "y": _number(self.y),
            "vx": _number(self.vx),
            "vy": _number(self.vy),
            "battery": _number(self.battery),
            "alive": self.alive,
        }


@dataclass
class DroneState:
    seed: int
    tick: int
    width: float
    height: float
    drones: tuple[DroneBody, ...]
    targets: tuple[tuple[float, float], ...]
    obstacles: tuple[tuple[float, float, float], ...]
    wind: tuple[float, float]
    done: bool = False
    success: bool = False
    score: float = 0.0
    target_velocities: tuple[tuple[float, float], ...] = ()

    def canonical(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "seed": self.seed,
            "tick": self.tick,
            "width": _number(self.width),
            "height": _number(self.height),
            "drones": [drone.canonical() for drone in self.drones],
            "targets": [
                [_number(x), _number(y)] for x, y in self.targets
            ],
            "obstacles": [
                [_number(x), _number(y), _number(radius)]
                for x, y, radius in self.obstacles
            ],
            "wind": [_number(self.wind[0]), _number(self.wind[1])],
            "done": self.done,
            "success": self.success,
            "score": _number(self.score),
        }
        if self.target_velocities:
            data["target_velocities"] = [
                [_number(vx), _number(vy)]
                for vx, vy in self.target_velocities
            ]
        return data

    def state_hash(self) -> str:
        return canonical_hash(self.canonical())

    def clone(self) -> DroneState:
        return copy.deepcopy(self)
