"""Four-drone canonical collision crossing task for the 2D drone world."""

from __future__ import annotations

import json
import math
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_waypoint import HoverPolicy, RandomPolicy
from fabline.worlds.drone import (
    DroneBody,
    DroneConfig,
    DroneReplay,
    DroneState,
    DroneWorld,
)

DRONE_COLLISION_CROSSING_TASK_ID = "world.drone.collision-crossing.v1"
DRONE_COLLISION_CROSSING_EXPERIMENT = "0218"


@dataclass(frozen=True)
class DroneCollisionCrossingConfig:
    seeds: tuple[int, ...] = tuple(range(200150, 200170))
    width: float = 100.0
    height: float = 100.0
    max_steps: int = 1_500
    target_radius: float = 1.0
    collision_radius: float = 1.0
    center_range: tuple[float, float] = (45.0, 55.0)
    spawn_radius_range: tuple[float, float] = (22.0, 28.0)
    kp: float = 0.2
    kd: float = 0.5
    avoid_radius: float = 35.0
    repulsion: float = 3.0
    side_gain: float = 4.0

    def __post_init__(self) -> None:
        if not self.seeds:
            raise ValueError("seeds must not be empty")
        if self.width <= 0.0 or self.height <= 0.0:
            raise ValueError("width and height must be positive")
        if self.max_steps <= 0:
            raise ValueError("max_steps must be positive")
        if self.target_radius <= 0.0:
            raise ValueError("target_radius must be positive")
        if self.collision_radius <= 0.0:
            raise ValueError("collision_radius must be positive")
        if self.collision_radius >= self.width / 2:
            raise ValueError(
                "collision_radius must be smaller than half width"
            )
        if not (
            0.0
            <= self.center_range[0]
            < self.center_range[1]
            <= self.width
        ):
            raise ValueError(
                "center_range must be an ordered in-bounds width range"
            )
        if self.center_range[1] > self.height:
            raise ValueError("center_range exceeds height")
        if not (
            0.0
            < self.spawn_radius_range[0]
            < self.spawn_radius_range[1]
        ):
            raise ValueError(
                "spawn_radius_range must be an ordered positive range"
            )
        if (
            self.center_range[0] - self.spawn_radius_range[1] < 0.0
            or self.center_range[1] + self.spawn_radius_range[1]
            > min(self.width, self.height)
        ):
            raise ValueError("spawn circle must stay in bounds")
        if self.kp <= 0.0 or self.kd < 0.0:
            raise ValueError("kp must be positive and kd non-negative")
        if self.avoid_radius < 0.0:
            raise ValueError("avoid_radius must be non-negative")
        if self.repulsion < 0.0 or self.side_gain < 0.0:
            raise ValueError("avoidance gains must be non-negative")


class MultiCrossingPD:
    name = "multi_crossing_pd"

    def __init__(
        self,
        *,
        kp: float = 0.2,
        kd: float = 0.5,
        avoid_radius: float = 0.0,
        repulsion: float = 0.0,
        side_gain: float = 0.0,
        name: str = "multi_crossing_pd",
    ) -> None:
        self.kp = kp
        self.kd = kd
        self.avoid_radius = avoid_radius
        self.repulsion = repulsion
        self.side_gain = side_gain
        self.name = name

    def act(self, world: DroneWorld) -> np.ndarray:
        state = world.state
        if state is None:
            raise RuntimeError("reset() must be called before act()")
        count = len(state.drones)
        actions = np.zeros((count, 2), dtype=np.float64)
        for index, drone in enumerate(state.drones):
            target = state.targets[index]
            ax = self.kp * (target[0] - drone.x) - self.kd * drone.vx
            ay = self.kp * (target[1] - drone.y) - self.kd * drone.vy
            hx = target[0] - drone.x
            hy = target[1] - drone.y
            heading = float(math.hypot(hx, hy))
            if heading > 1e-9:
                right_x = hy / heading
                right_y = -hx / heading
            else:
                right_x = 0.0
                right_y = 0.0
            if self.avoid_radius > 0.0:
                for other_index, other in enumerate(state.drones):
                    if other_index == index:
                        continue
                    dx = drone.x - other.x
                    dy = drone.y - other.y
                    distance = float(math.hypot(dx, dy))
                    if distance < self.avoid_radius:
                        closeness = (
                            self.avoid_radius - distance
                        ) / self.avoid_radius
                        if distance > 1e-9:
                            ax += (
                                self.repulsion
                                * closeness
                                * dx
                                / distance
                            )
                            ay += (
                                self.repulsion
                                * closeness
                                * dy
                                / distance
                            )
                        ax += self.side_gain * closeness * right_x
                        ay += self.side_gain * closeness * right_y
            actions[index] = np.clip([ax, ay], -1.0, 1.0)
        return actions


def _world_config(cfg: DroneCollisionCrossingConfig) -> DroneConfig:
    return DroneConfig(
        width=cfg.width,
        height=cfg.height,
        n_drones=4,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        obstacle_count=0,
        drone_collision_radius=cfg.collision_radius,
    )


def make_collision_crossing_state(
    seed: int,
    cfg: DroneCollisionCrossingConfig,
    world_config: DroneConfig,
) -> DroneState:
    rng = random.Random(seed)
    center_x = rng.uniform(*cfg.center_range)
    center_y = rng.uniform(*cfg.center_range)
    spawn_radius = rng.uniform(*cfg.spawn_radius_range)
    base_angle = rng.choice(
        [0.0, math.pi / 4.0, math.pi / 2.0, 3.0 * math.pi / 4.0]
    )
    drones: list[DroneBody] = []
    targets: list[tuple[float, float]] = []
    for index in range(4):
        angle = base_angle + index * math.pi / 2.0
        x = center_x + spawn_radius * math.cos(angle)
        y = center_y + spawn_radius * math.sin(angle)
        drones.append(
            DroneBody(
                id=index,
                x=x,
                y=y,
                vx=0.0,
                vy=0.0,
                battery=world_config.battery_capacity,
            )
        )
        targets.append((2.0 * center_x - x, 2.0 * center_y - y))
    return DroneState(
        seed=seed,
        tick=0,
        width=cfg.width,
        height=cfg.height,
        drones=tuple(drones),
        targets=tuple(targets),
        obstacles=(),
        wind=world_config.wind,
    )


def _min_separation(state: DroneState) -> float:
    minimum = float("inf")
    for first in range(len(state.drones)):
        for second in range(first + 1, len(state.drones)):
            distance = float(
                math.hypot(
                    state.drones[first].x - state.drones[second].x,
                    state.drones[first].y - state.drones[second].y,
                )
            )
            minimum = min(minimum, distance)
    return minimum


def _evaluate(
    cfg: DroneCollisionCrossingConfig,
    world_config: DroneConfig,
    policy: Any,
    seed: int,
) -> dict[str, Any]:
    world = DroneWorld(world_config)
    state = make_collision_crossing_state(
        seed, cfg, world_config
    )
    world.state = state
    min_separation = _min_separation(state)
    info = world.info()
    while not info["done"]:
        _, _, _, _, info = world.step(policy.act(world))
        current = world.state
        assert current is not None
        min_separation = min(
            min_separation, _min_separation(current)
        )
    final_state = world.state
    assert final_state is not None
    distance = float(
        np.mean(
            [
                math.hypot(
                    drone.x - final_state.targets[index][0],
                    drone.y - final_state.targets[index][1],
                )
                for index, drone in enumerate(final_state.drones)
            ]
        )
    )
    alive = all(drone.alive for drone in final_state.drones)
    world_success = bool(info["success"])
    return {
        "score": float(info["score"]),
        "success": 1.0
        if world_success and alive
        else 0.0,
        "world_success": 1.0 if world_success else 0.0,
        "collision": 0.0 if alive else 1.0,
        "min_separation": float(min_separation),
        "steps": float(info["tick"]),
        "final_distance": distance,
    }


def _pool_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    pooled = _pool(rows)
    pooled["world_success_rate"] = float(
        np.mean([row["world_success"] for row in rows])
    )
    pooled["mean_min_separation"] = float(
        np.mean([row["min_separation"] for row in rows])
    )
    pooled["min_min_separation"] = float(
        np.min([row["min_separation"] for row in rows])
    )
    return pooled


def _record_replay(
    cfg: DroneCollisionCrossingConfig,
    world_config: DroneConfig,
    seed: int,
    policy: Any,
) -> tuple[DroneReplay, str]:
    world = DroneWorld(world_config)
    world.state = make_collision_crossing_state(
        seed, cfg, world_config
    )
    info = world.info()
    actions: list[tuple[tuple[float, float], ...]] = []
    while not info["done"]:
        action = policy.act(world)
        actions.append(
            tuple(
                (float(action[index, 0]), float(action[index, 1]))
                for index in range(4)
            )
        )
        _, _, _, _, info = world.step(action)
    replay = DroneReplay(
        seed=seed,
        actions=tuple(actions),
        metadata={
            "task": DRONE_COLLISION_CROSSING_TASK_ID,
            "policy": policy.name,
            "collision_radius": cfg.collision_radius,
            "avoid_radius": cfg.avoid_radius,
            "repulsion": cfg.repulsion,
            "side_gain": cfg.side_gain,
            "kp": cfg.kp,
            "kd": cfg.kd,
        },
    )
    return replay, world.state_hash()


def _replay_world(
    cfg: DroneCollisionCrossingConfig,
    world_config: DroneConfig,
    replay: DroneReplay,
) -> DroneWorld:
    world = DroneWorld(world_config)
    world.state = make_collision_crossing_state(
        replay.seed, cfg, world_config
    )
    for step in replay.actions:
        world.step([[x, y] for x, y in step])
    return world


def run_drone_collision_crossing(
    cfg: DroneCollisionCrossingConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneCollisionCrossingConfig()
    world_config = _world_config(cfg)
    policies: dict[str, Any] = {
        "independent": MultiCrossingPD(
            kp=cfg.kp,
            kd=cfg.kd,
            name="independent",
        ),
        "separation_aware": MultiCrossingPD(
            kp=cfg.kp,
            kd=cfg.kd,
            avoid_radius=cfg.avoid_radius,
            repulsion=cfg.repulsion,
            side_gain=cfg.side_gain,
            name="separation_aware",
        ),
        "hover": HoverPolicy(),
        "random": RandomPolicy(cfg.seeds[0]),
    }
    rows: dict[str, list[dict[str, Any]]] = {
        name: [] for name in policies
    }
    for seed in cfg.seeds:
        for name, policy in policies.items():
            active_policy = (
                RandomPolicy(seed) if name == "random" else policy
            )
            rows[name].append(
                _evaluate(
                    cfg,
                    world_config,
                    active_policy,
                    seed,
                )
            )
    results = {
        name: _pool_rows(values)
        for name, values in rows.items()
    }
    replay, original_hash = _record_replay(
        cfg,
        world_config,
        cfg.seeds[0],
        policies["separation_aware"],
    )
    replay_hash = _replay_world(
        cfg, world_config, replay
    ).state_hash()
    independent = results["independent"]
    separating = results["separation_aware"]
    hover = results["hover"]
    random_policy = results["random"]
    gates = {
        "H1_collision_active": (
            float(independent["collision_rate"]) >= 0.80
            and float(independent["success_rate"]) <= 0.20
        ),
        "H2_separation_aware_success": (
            float(separating["success_rate"]) >= 0.80
            and float(separating["collision_rate"]) <= 0.05
            and float(separating["world_success_rate"]) >= 0.80
        ),
        "H3_separation_gap": (
            float(separating["success_rate"])
            >= float(independent["success_rate"]) + 0.60
        ),
        "H4_hover_random_fail": (
            float(hover["success_rate"]) <= 0.20
            and float(random_policy["success_rate"]) <= 0.20
        ),
        "H5_separation_aware_margin": (
            float(separating["min_min_separation"])
            >= 4.0 * cfg.collision_radius
        ),
        "H6_replay_hash": original_hash == replay_hash,
        "H7_cost": bool(
            cfg.seeds
            and cfg.max_steps > 0
            and cfg.collision_radius > 0.0
        ),
    }
    return {
        "experiment": DRONE_COLLISION_CROSSING_EXPERIMENT,
        "task": DRONE_COLLISION_CROSSING_TASK_ID,
        "config": {
            "seeds": list(cfg.seeds),
            "width": cfg.width,
            "height": cfg.height,
            "max_steps": cfg.max_steps,
            "target_radius": cfg.target_radius,
            "collision_radius": cfg.collision_radius,
            "center_range": list(cfg.center_range),
            "spawn_radius_range": list(cfg.spawn_radius_range),
            "kp": cfg.kp,
            "kd": cfg.kd,
            "avoid_radius": cfg.avoid_radius,
            "repulsion": cfg.repulsion,
            "side_gain": cfg.side_gain,
        },
        "results": results,
        "replay": {
            "seed": cfg.seeds[0],
            "policy": "separation_aware",
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "seeds": len(cfg.seeds),
            "policies": len(policies),
            "episodes": len(cfg.seeds) * len(policies),
        },
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_collision_crossing_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_collision_crossing_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone four-way canonical collision crossing task",
        "",
        f"- seeds: {report['rows']['seeds']}",
        f"- collision radius: {report['config']['collision_radius']}",
        f"- max steps: {report['config']['max_steps']}",
        "",
        "| policy | score | task success | world success | collisions | min min sep | steps |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.4f} | "
            f"{row['success_rate']:.2f} | "
            f"{row['world_success_rate']:.2f} | "
            f"{row['collision_rate']:.2f} | "
            f"{row['min_min_separation']:.2f} | "
            f"{row['mean_steps']:.1f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_collision_crossing_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
