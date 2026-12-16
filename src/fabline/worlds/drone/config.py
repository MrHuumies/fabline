"""Configuration for the minimal 2D drone world."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class DroneConfig:
    width: float = 100.0
    height: float = 100.0
    n_drones: int = 1
    dt: float = 0.05
    max_steps: int = 2_000
    thrust_max: float = 2.0
    drag: float = 0.10
    wind: tuple[float, float] = (0.0, 0.0)
    battery_capacity: float = 100.0
    battery_drain: float = 0.01
    target_radius: float = 1.0
    obstacle_count: int = 0
    obstacle_radius: float = 2.0
    obstacle_clearance: float = 0.0
    drone_radius: float = 0.5
    drone_collision_radius: float = 0.0
    success_bonus: float = 10.0
    target_velocities: tuple[tuple[float, float], ...] = ()

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("width and height must be positive")
        if not 1 <= self.n_drones <= 64:
            raise ValueError("n_drones must be in 1..64")
        if self.dt <= 0 or self.max_steps <= 0:
            raise ValueError("dt and max_steps must be positive")
        if self.thrust_max <= 0 or self.drag < 0:
            raise ValueError("invalid thrust or drag")
        if self.battery_capacity <= 0 or self.battery_drain < 0:
            raise ValueError("invalid battery settings")
        if self.target_radius <= 0 or self.obstacle_radius <= 0:
            raise ValueError("radii must be positive")
        if self.obstacle_count < 0:
            raise ValueError("obstacle_count must be non-negative")
        if self.obstacle_clearance < 0:
            raise ValueError("obstacle_clearance must be non-negative")
        if self.drone_collision_radius < 0:
            raise ValueError(
                "drone_collision_radius must be non-negative"
            )
        if self.target_velocities and (
            len(self.target_velocities) != self.n_drones
        ):
            raise ValueError(
                "target_velocities must be empty or match n_drones"
            )

    def as_dict(self) -> dict[str, Any]:
        return dict(asdict(self))

    @classmethod
    def from_dict(
        cls, data: dict[str, Any]
    ) -> DroneConfig:
        raw = dict(data)
        if "wind" in raw and isinstance(
            raw["wind"], (list, tuple)
        ):
            wind = raw["wind"]
            raw["wind"] = (
                float(wind[0]),
                float(wind[1]),
            )
        if "target_velocities" in raw:
            raw["target_velocities"] = tuple(
                (float(pair[0]), float(pair[1]))
                for pair in raw["target_velocities"]
            )
        return cls(**raw)
