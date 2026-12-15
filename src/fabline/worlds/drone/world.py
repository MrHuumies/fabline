"""Deterministic, headless 2D drone world.

The core uses no renderer and no global RNG. All randomness comes from the seed
on reset; the step function is a pure fixed-timestep transition over ordered
drone IDs.
"""

from __future__ import annotations

import random
from typing import Any

import numpy as np

from fabline.worlds.drone.config import DroneConfig
from fabline.worlds.drone.state import DroneBody, DroneState


def _advance_targets(
    state: DroneState, cfg: DroneConfig
) -> tuple[
    tuple[tuple[float, float], ...],
    tuple[tuple[float, float], ...],
]:
    """Move targets one fixed step, reflecting at the plane bounds."""

    if not state.target_velocities:
        return state.targets, state.target_velocities
    targets: list[tuple[float, float]] = []
    velocities: list[tuple[float, float]] = []
    for (x, y), (vx, vy) in zip(
        state.targets, state.target_velocities, strict=False
    ):
        nx = x + vx * cfg.dt
        ny = y + vy * cfg.dt
        nvx = vx
        nvy = vy
        if nx < 0.0:
            nx = 0.0
            nvx = -nvx
        elif nx > cfg.width:
            nx = cfg.width
            nvx = -nvx
        if ny < 0.0:
            ny = 0.0
            nvy = -nvy
        elif ny > cfg.height:
            ny = cfg.height
            nvy = -nvy
        targets.append((nx, ny))
        velocities.append((nvx, nvy))
    return tuple(targets), tuple(velocities)


class DroneWorld:
    def __init__(self, config: DroneConfig | None = None) -> None:
        self.config = config or DroneConfig()
        self.state: DroneState | None = None

    @property
    def observation_size(self) -> int:
        return 2 + self.config.n_drones * 8 + 2

    @property
    def feature_names(self) -> tuple[str, ...]:
        names = ["tick_norm", "score_norm"]
        for index in range(self.config.n_drones):
            names.extend(
                [
                    f"drone_{index}_x_norm",
                    f"drone_{index}_y_norm",
                    f"drone_{index}_vx_norm",
                    f"drone_{index}_vy_norm",
                    f"drone_{index}_battery_norm",
                    f"drone_{index}_alive",
                    f"drone_{index}_target_dx_norm",
                    f"drone_{index}_target_dy_norm",
                ]
            )
        names.extend(["wind_x_norm", "wind_y_norm"])
        return tuple(names)

    def reset(self, seed: int = 0) -> tuple[np.ndarray, dict[str, Any]]:
        cfg = self.config
        rng = random.Random(seed)
        margin = max(cfg.drone_radius, cfg.target_radius) + 1.0
        drones: list[DroneBody] = []
        targets: list[tuple[float, float]] = []
        for index in range(cfg.n_drones):
            drones.append(
                DroneBody(
                    id=index,
                    x=rng.uniform(margin, cfg.width - margin),
                    y=rng.uniform(margin, cfg.height - margin),
                    vx=0.0,
                    vy=0.0,
                    battery=cfg.battery_capacity,
                )
            )
            targets.append(
                (
                    rng.uniform(margin, cfg.width - margin),
                    rng.uniform(margin, cfg.height - margin),
                )
            )
        obstacles: list[tuple[float, float, float]] = []
        for _ in range(cfg.obstacle_count):
            for _attempt in range(200):
                candidate = (
                    rng.uniform(margin, cfg.width - margin),
                    rng.uniform(margin, cfg.height - margin),
                    cfg.obstacle_radius,
                )
                if cfg.obstacle_clearance <= 0.0:
                    obstacles.append(candidate)
                    break
                clear = all(
                    np.hypot(candidate[0] - drone.x, candidate[1] - drone.y)
                    > cfg.obstacle_clearance + candidate[2]
                    for drone in drones
                ) and all(
                    np.hypot(candidate[0] - target[0], candidate[1] - target[1])
                    > cfg.obstacle_clearance + candidate[2]
                    for target in targets
                )
                if clear:
                    obstacles.append(candidate)
                    break
        self.state = DroneState(
            seed=seed,
            tick=0,
            width=cfg.width,
            height=cfg.height,
            drones=tuple(drones),
            targets=tuple(targets),
            obstacles=tuple(obstacles),
            wind=cfg.wind,
            target_velocities=cfg.target_velocities,
        )
        return self.observe(), self.info()

    def _require_state(self) -> DroneState:
        if self.state is None:
            raise RuntimeError("reset() must be called before step()")
        return self.state

    def step(
        self, actions: np.ndarray | list[list[float]]
    ) -> tuple[np.ndarray, float, bool, bool, dict[str, Any]]:
        state = self._require_state()
        if state.done:
            return self.observe(), 0.0, True, False, self.info()
        array = np.asarray(actions, dtype=np.float64)
        if array.shape != (self.config.n_drones, 2):
            raise ValueError(
                f"actions must have shape ({self.config.n_drones}, 2)"
            )
        clipped = np.clip(array, -1.0, 1.0)
        cfg = self.config
        next_targets, next_target_velocities = _advance_targets(
            state, cfg
        )
        next_drones: list[DroneBody] = []
        before_distance = 0.0
        after_distance = 0.0
        for index, drone in enumerate(state.drones):
            if state.targets[index]:
                tx, ty = state.targets[index]
                before_distance += float(np.hypot(drone.x - tx, drone.y - ty))
            if not drone.alive:
                next_drones.append(drone)
                after_distance += float(
                    np.hypot(
                        drone.x - next_targets[index][0],
                        drone.y - next_targets[index][1],
                    )
                )
                continue
            thrust = clipped[index] * cfg.thrust_max
            ax = thrust[0] + cfg.wind[0] - cfg.drag * drone.vx
            ay = thrust[1] + cfg.wind[1] - cfg.drag * drone.vy
            vx = drone.vx + ax * cfg.dt
            vy = drone.vy + ay * cfg.dt
            x = drone.x + vx * cfg.dt
            y = drone.y + vy * cfg.dt
            if x < 0.0 or x > cfg.width:
                x = min(max(x, 0.0), cfg.width)
                vx = 0.0
            if y < 0.0 or y > cfg.height:
                y = min(max(y, 0.0), cfg.height)
                vy = 0.0
            battery = drone.battery - cfg.battery_drain * cfg.dt * (
                1.0 + float(np.linalg.norm(thrust)) / cfg.thrust_max
            )
            alive = battery > 0.0
            if alive:
                for ox, oy, radius in state.obstacles:
                    if np.hypot(x - ox, y - oy) <= radius + cfg.drone_radius:
                        alive = False
                        break
            if not alive:
                battery = max(0.0, battery)
                vx = 0.0
                vy = 0.0
            body = DroneBody(
                id=drone.id,
                x=x,
                y=y,
                vx=vx,
                vy=vy,
                battery=battery,
                alive=alive,
            )
            next_drones.append(body)
            tx, ty = next_targets[index]
            after_distance += float(np.hypot(x - tx, y - ty))
        if cfg.drone_collision_radius > 0.0 and len(next_drones) > 1:
            collided: set[int] = set()
            for first in range(len(next_drones)):
                if not next_drones[first].alive:
                    continue
                for second in range(first + 1, len(next_drones)):
                    if not next_drones[second].alive:
                        continue
                    if (
                        np.hypot(
                            next_drones[first].x - next_drones[second].x,
                            next_drones[first].y - next_drones[second].y,
                        )
                        <= cfg.drone_collision_radius
                    ):
                        collided.add(first)
                        collided.add(second)
            if collided:
                next_drones = [
                    DroneBody(
                        id=body.id,
                        x=body.x,
                        y=body.y,
                        vx=0.0,
                        vy=0.0,
                        battery=max(0.0, body.battery),
                        alive=False,
                    )
                    if index in collided
                    else body
                    for index, body in enumerate(next_drones)
                ]
        tick = state.tick + 1
        success = all(
            drone.alive
            and np.hypot(
                drone.x - next_targets[index][0],
                drone.y - next_targets[index][1],
            )
            <= cfg.target_radius
            for index, drone in enumerate(next_drones)
        )
        done = bool(
            success
            or tick >= cfg.max_steps
            or not any(drone.alive for drone in next_drones)
        )
        reward = (
            (before_distance - after_distance)
            / max(1, cfg.n_drones)
            / max(1.0, np.hypot(cfg.width, cfg.height))
            + (cfg.success_bonus if success else 0.0)
        )
        state = DroneState(
            seed=state.seed,
            tick=tick,
            width=state.width,
            height=state.height,
            drones=tuple(next_drones),
            targets=next_targets,
            obstacles=state.obstacles,
            wind=state.wind,
            done=done,
            success=success,
            score=state.score + reward,
            target_velocities=next_target_velocities,
        )
        self.state = state
        return self.observe(), float(reward), done, False, self.info()

    def observe(self) -> np.ndarray:
        state = self._require_state()
        cfg = self.config
        scale = max(1.0, np.hypot(cfg.width, cfg.height))
        values: list[float] = [
            state.tick / max(1, cfg.max_steps),
            state.score / max(1.0, cfg.success_bonus),
        ]
        for index, drone in enumerate(state.drones):
            tx, ty = state.targets[index]
            values.extend(
                [
                    drone.x / max(1.0, cfg.width),
                    drone.y / max(1.0, cfg.height),
                    drone.vx / max(1.0, cfg.thrust_max),
                    drone.vy / max(1.0, cfg.thrust_max),
                    drone.battery / max(1.0, cfg.battery_capacity),
                    1.0 if drone.alive else 0.0,
                    (tx - drone.x) / scale,
                    (ty - drone.y) / scale,
                ]
            )
        values.extend(
            [cfg.wind[0] / max(1.0, cfg.thrust_max), cfg.wind[1] / max(1.0, cfg.thrust_max)]
        )
        return np.asarray(values, dtype=np.float64)

    def info(self) -> dict[str, Any]:
        state = self._require_state()
        info: dict[str, Any] = {
            "tick": state.tick,
            "success": state.success,
            "done": state.done,
            "score": state.score,
            "drones": [
                {
                    "id": drone.id,
                    "x": drone.x,
                    "y": drone.y,
                    "battery": drone.battery,
                    "alive": drone.alive,
                }
                for drone in state.drones
            ],
            "targets": [list(target) for target in state.targets],
            "state_hash": state.state_hash(),
        }
        if state.target_velocities:
            info["target_velocities"] = [
                list(velocity)
                for velocity in state.target_velocities
            ]
        return info

    def render_state(self) -> dict[str, Any]:
        state = self._require_state()
        return {
            "tick": state.tick,
            "width": state.width,
            "height": state.height,
            "drones": [
                {
                    "id": drone.id,
                    "x": drone.x,
                    "y": drone.y,
                    "alive": drone.alive,
                }
                for drone in state.drones
            ],
            "targets": [list(target) for target in state.targets],
            "obstacles": [list(obstacle) for obstacle in state.obstacles],
            "wind": list(state.wind),
            "done": state.done,
            "success": state.success,
        }

    def state_hash(self) -> str:
        return self._require_state().state_hash()

    def replay_state(self) -> dict[str, Any]:
        return self._require_state().canonical()

    def clone(self) -> DroneWorld:
        clone = DroneWorld(self.config)
        clone.state = self._require_state().clone()
        return clone
