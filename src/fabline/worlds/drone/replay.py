"""Portable replay records for the drone world."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from fabline.worlds.drone.config import DroneConfig
from fabline.worlds.drone.world import DroneWorld


@dataclass(frozen=True)
class DroneReplay:
    seed: int
    actions: tuple[tuple[tuple[float, float], ...], ...]
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "world": "drone",
            "version": "0.1.0",
            "seed": self.seed,
            "actions": [
                [[float(x), float(y)] for x, y in step]
                for step in self.actions
            ],
            "metadata": dict(self.metadata),
        }

    def to_json(self, path: str | Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(self.to_dict(), indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        return path

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> DroneReplay:
        if data.get("world") != "drone":
            raise ValueError("not a drone replay")
        return cls(
            seed=int(data["seed"]),
            actions=tuple(
                tuple((float(x), float(y)) for x, y in step)
                for step in data["actions"]
            ),
            metadata=dict(data.get("metadata", {})),
        )

    @classmethod
    def from_json(cls, path: str | Path) -> DroneReplay:
        return cls.from_dict(
            json.loads(Path(path).read_text(encoding="utf-8"))
        )

    def run(self, config: DroneConfig | None = None) -> DroneWorld:
        world = DroneWorld(config or DroneConfig())
        _, _ = world.reset(self.seed)
        for step in self.actions:
            world.step([[x, y] for x, y in step])
        return world
