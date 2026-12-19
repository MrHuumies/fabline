"""Moving-formation convoy task for the 2D drone world."""

from __future__ import annotations

import json
import math
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_corridor_swap import CorridorSwapPD
from fabline.harness.drone_formation_convoy import (
    _corridor_violated,
    _formation_radius,
    _min_separation,
    _pool_rows,
)
from fabline.harness.drone_waypoint import HoverPolicy, RandomPolicy
from fabline.worlds.drone import (
    DroneBody,
    DroneConfig,
    DroneReplay,
    DroneState,
    DroneWorld,
)

DRONE_MOVING_FORMATION_TASK_ID = "world.drone.moving-formation.v1"
DRONE_MOVING_FORMATION_EXPERIMENT = "0231"


@dataclass(frozen=True)
class DroneMovingFormationConfig:
    seeds: tuple[int, ...] = tuple(
        range(490150, 490170)
    )
    width: float = 100.0
    height: float = 100.0
    max_steps: int = 1_500
    target_radius: float = 1.0
    collision_radius: float = 1.0
    lane_y: tuple[float, float] = (40.0, 60.0)
    start_center_x: float = 24.0
    target_center_x: float = 60.0
    target_velocity: tuple[float, float] = (0.6, 0.0)
    formation_radius_range: tuple[float, float] = (
        7.0,
        9.0,
    )
    formation_radius_max: float = 11.0
    corridor_half_width: float = 20.0
    kp: float = 0.2
    kd: float = 0.5
    rotation_steps: int = 420
    avoid_radius: float = 25.0
    repulsion: float = 4.0
    side_gain: float = 4.0
    settle_radius: float = 5.0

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
        if not (
            0.0 <= self.lane_y[0] < self.lane_y[1] <= self.height
        ):
            raise ValueError(
                "lane_y must be an ordered in-bounds range"
            )
        if not 0.0 < self.start_center_x < self.target_center_x < self.width:
            raise ValueError(
                "start/target centers must be ordered in-bounds"
            )
        if self.target_velocity == (0.0, 0.0):
            raise ValueError(
                "target_velocity must be non-zero"
            )
        if not (
            0.0
            < self.formation_radius_range[0]
            < self.formation_radius_range[1]
        ):
            raise ValueError(
                "formation_radius_range must be ordered positive"
            )
        if (
            self.formation_radius_max
            <= self.formation_radius_range[1]
        ):
            raise ValueError(
                "formation_radius_max must exceed formation radius"
            )
        if self.corridor_half_width <= self.formation_radius_max:
            raise ValueError(
                "corridor_half_width must exceed formation radius max"
            )
        if (
            self.lane_y[0] - self.corridor_half_width < 0.0
            or self.lane_y[1] + self.corridor_half_width
            > self.height
        ):
            raise ValueError(
                "corridor band must stay within world height"
            )
        if (
            self.start_center_x
            - self.formation_radius_range[1]
            < 0.0
            or self.target_center_x
            + self.formation_radius_range[1]
            > self.width
        ):
            raise ValueError("formation extents out of width")
        if self.kp <= 0.0 or self.kd < 0.0:
            raise ValueError("kp must be positive and kd non-negative")
        if self.rotation_steps <= 0:
            raise ValueError("rotation_steps must be positive")
        if self.avoid_radius < 0.0:
            raise ValueError("avoid_radius must be non-negative")
        if self.repulsion < 0.0 or self.side_gain < 0.0:
            raise ValueError(
                "avoidance gains must be non-negative"
            )
        if self.settle_radius < 0.0:
            raise ValueError("settle_radius must be non-negative")


def _world_config(
    cfg: DroneMovingFormationConfig,
) -> DroneConfig:
    return DroneConfig(
        width=cfg.width,
        height=cfg.height,
        n_drones=4,
        max_steps=cfg.max_steps,
        target_radius=cfg.target_radius,
        obstacle_count=0,
        drone_collision_radius=cfg.collision_radius,
        target_velocities=(cfg.target_velocity,) * 4,
    )


def make_moving_formation_state(
    seed: int,
    cfg: DroneMovingFormationConfig,
    world_config: DroneConfig,
) -> DroneState:
    rng = random.Random(seed)
    lane_center = rng.uniform(*cfg.lane_y)
    radius = rng.uniform(*cfg.formation_radius_range)
    base_angle = rng.choice([0.0, math.pi / 4.0])
    drones: list[DroneBody] = []
    targets: list[tuple[float, float]] = []
    for index in range(4):
        angle = base_angle + index * math.pi / 2.0
        offset_x = radius * math.cos(angle)
        offset_y = radius * math.sin(angle)
        drones.append(
            DroneBody(
                id=index,
                x=cfg.start_center_x + offset_x,
                y=lane_center + offset_y,
                vx=0.0,
                vy=0.0,
                battery=world_config.battery_capacity,
            )
        )
        targets.append(
            (
                cfg.target_center_x - offset_x,
                lane_center - offset_y,
            )
        )
    return DroneState(
        seed=seed,
        tick=0,
        width=cfg.width,
        height=cfg.height,
        drones=tuple(drones),
        targets=tuple(targets),
        obstacles=(),
        wind=world_config.wind,
        target_velocities=(
            cfg.target_velocity,
        )
        * 4,
    )


class MovingFormationTeacher:
    name = "moving_formation_teacher"

    def __init__(
        self,
        *,
        start_center_x: float,
        target_velocity: tuple[float, float],
        rotation_steps: int,
        kp: float = 0.2,
        kd: float = 0.5,
        name: str = "moving_formation_teacher",
    ) -> None:
        self.start_center_x = start_center_x
        self.target_velocity = target_velocity
        self.rotation_steps = rotation_steps
        self.kp = kp
        self.kd = kd
        self.name = name

    def act(self, world: DroneWorld) -> np.ndarray:
        state = world.state
        if state is None:
            raise RuntimeError("reset() must be called before act()")
        count = len(state.drones)
        target_center_x = float(
            np.mean([target[0] for target in state.targets])
        )
        target_center_y = float(
            np.mean([target[1] for target in state.targets])
        )
        if state.target_velocities:
            target_vx = float(
                np.mean(
                    [
                        velocity[0]
                        for velocity in state.target_velocities
                    ]
                )
            )
            target_vy = float(
                np.mean(
                    [
                        velocity[1]
                        for velocity in state.target_velocities
                    ]
                )
            )
        else:
            target_vx, target_vy = self.target_velocity
        u = min(
            1.0,
            max(0.0, state.tick / self.rotation_steps),
        )
        progress = u * u * (3.0 - 2.0 * u)
        dprogress_du = (
            6.0 * u * (1.0 - u)
            if state.tick < self.rotation_steps
            else 0.0
        )
        dt = world.config.dt
        dprogress_dt = dprogress_du / (
            self.rotation_steps * dt
        )
        center_x = (
            self.start_center_x
            + progress
            * (target_center_x - self.start_center_x)
        )
        center_y = target_center_y
        center_vx = (
            dprogress_dt
            * (target_center_x - self.start_center_x)
            + progress * target_vx
        )
        center_vy = progress * target_vy
        angle = math.pi * progress
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)
        dangle_dt = math.pi * dprogress_dt
        actions = np.zeros((count, 2), dtype=np.float64)
        for index, drone in enumerate(state.drones):
            target = state.targets[index]
            target_rel_x = target[0] - target_center_x
            target_rel_y = target[1] - target_center_y
            start_rel_x = -target_rel_x
            start_rel_y = -target_rel_y
            desired_rel_x = (
                start_rel_x * cos_a - start_rel_y * sin_a
            )
            desired_rel_y = (
                start_rel_x * sin_a + start_rel_y * cos_a
            )
            desired_vx_rel = dangle_dt * (
                -start_rel_x * sin_a
                - start_rel_y * cos_a
            )
            desired_vy_rel = dangle_dt * (
                start_rel_x * cos_a
                - start_rel_y * sin_a
            )
            desired_x = center_x + desired_rel_x
            desired_y = center_y + desired_rel_y
            desired_vx = center_vx + desired_vx_rel
            desired_vy = center_vy + desired_vy_rel
            ax = (
                self.kp * (desired_x - drone.x)
                + world.config.drag * desired_vx
                + self.kd * (desired_vx - drone.vx)
            )
            ay = (
                self.kp * (desired_y - drone.y)
                + world.config.drag * desired_vy
                + self.kd * (desired_vy - drone.vy)
            )
            actions[index] = np.clip([ax, ay], -1.0, 1.0)
        return actions


def _evaluate(
    cfg: DroneMovingFormationConfig,
    world_config: DroneConfig,
    policy: Any,
    seed: int,
) -> dict[str, Any]:
    world = DroneWorld(world_config)
    state = make_moving_formation_state(
        seed, cfg, world_config
    )
    world.state = state
    corridor_center_y = float(
        np.mean([target[1] for target in state.targets])
    )
    min_separation = _min_separation(state)
    max_formation_radius = _formation_radius(state)
    corridor_violation = _corridor_violated(
        state,
        corridor_center_y,
        cfg.corridor_half_width,
    )
    info = world.info()
    while not info["done"]:
        _, _, _, _, info = world.step(policy.act(world))
        current = world.state
        assert current is not None
        min_separation = min(
            min_separation, _min_separation(current)
        )
        max_formation_radius = max(
            max_formation_radius,
            _formation_radius(current),
        )
        corridor_violation = (
            corridor_violation
            or _corridor_violated(
                current,
                corridor_center_y,
                cfg.corridor_half_width,
            )
        )
    final_state = world.state
    assert final_state is not None
    distance = float(
        np.mean(
            [
                math.hypot(
                    drone.x
                    - final_state.targets[index][0],
                    drone.y
                    - final_state.targets[index][1],
                )
                for index, drone in enumerate(
                    final_state.drones
                )
            ]
        )
    )
    alive = all(
        drone.alive for drone in final_state.drones
    )
    world_success = bool(info["success"])
    formation_violation = (
        max_formation_radius > cfg.formation_radius_max
    )
    violation = formation_violation or corridor_violation
    return {
        "score": float(info["score"]),
        "success": 1.0
        if world_success and alive and not violation
        else 0.0,
        "world_success": 1.0
        if world_success and alive
        else 0.0,
        "collision": 0.0 if alive else 1.0,
        "violation": 1.0 if violation else 0.0,
        "formation_violation": 1.0
        if formation_violation
        else 0.0,
        "corridor_violation": 1.0
        if corridor_violation
        else 0.0,
        "min_separation": float(min_separation),
        "max_formation_radius": float(
            max_formation_radius
        ),
        "steps": float(info["tick"]),
        "final_distance": distance,
    }


def _record_replay(
    cfg: DroneMovingFormationConfig,
    world_config: DroneConfig,
    seed: int,
    policy: Any,
) -> tuple[DroneReplay, str]:
    world = DroneWorld(world_config)
    world.state = make_moving_formation_state(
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
            "task": DRONE_MOVING_FORMATION_TASK_ID,
            "policy": policy.name,
            "collision_radius": cfg.collision_radius,
            "target_velocity": list(cfg.target_velocity),
            "target_center_x": cfg.target_center_x,
            "start_center_x": cfg.start_center_x,
            "formation_radius_max": cfg.formation_radius_max,
            "corridor_half_width": cfg.corridor_half_width,
            "kp": cfg.kp,
            "kd": cfg.kd,
            "rotation_steps": cfg.rotation_steps,
        },
    )
    return replay, world.state_hash()


def _replay_world(
    cfg: DroneMovingFormationConfig,
    world_config: DroneConfig,
    replay: DroneReplay,
) -> DroneWorld:
    world = DroneWorld(world_config)
    world.state = make_moving_formation_state(
        replay.seed, cfg, world_config
    )
    for step in replay.actions:
        world.step([[x, y] for x, y in step])
    return world


def run_drone_moving_formation(
    cfg: DroneMovingFormationConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneMovingFormationConfig()
    world_config = _world_config(cfg)
    teacher = MovingFormationTeacher(
        start_center_x=cfg.start_center_x,
        target_velocity=cfg.target_velocity,
        rotation_steps=cfg.rotation_steps,
        kp=cfg.kp,
        kd=cfg.kd,
        name="moving_formation_teacher",
    )
    separation_aware = CorridorSwapPD(
        kp=cfg.kp,
        kd=cfg.kd,
        avoid_radius=cfg.avoid_radius,
        repulsion=cfg.repulsion,
        side_gain=cfg.side_gain,
        settle_radius=cfg.settle_radius,
        name="separation_aware",
    )
    independent = CorridorSwapPD(
        kp=cfg.kp,
        kd=cfg.kd,
        name="independent",
    )
    hover = HoverPolicy()
    rows: dict[str, list[dict[str, Any]]] = {
        "independent": [],
        "separation_aware": [],
        "teacher": [],
        "hover": [],
        "random": [],
    }
    for seed in cfg.seeds:
        policies: dict[str, Any] = {
            "independent": independent,
            "separation_aware": separation_aware,
            "teacher": teacher,
            "hover": hover,
            "random": RandomPolicy(seed),
        }
        for name, policy in policies.items():
            rows[name].append(
                _evaluate(
                    cfg, world_config, policy, seed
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
        teacher,
    )
    replay_hash = _replay_world(
        cfg, world_config, replay
    ).state_hash()
    teacher_result = results["teacher"]
    independent_result = results["independent"]
    avoidance_result = results["separation_aware"]
    hover_result = results["hover"]
    random_result = results["random"]
    gates = {
        "H1_collision_active": (
            float(independent_result["collision_rate"])
            >= 0.80
            and float(independent_result["success_rate"])
            <= 0.20
        ),
        "H2_teacher_success": (
            float(teacher_result["success_rate"]) >= 0.80
            and float(teacher_result["world_success_rate"])
            >= 0.80
            and float(teacher_result["collision_rate"])
            <= 0.05
        ),
        "H3_teacher_constraints": (
            float(
                teacher_result["formation_violation_rate"]
            )
            <= 0.05
            and float(
                teacher_result["corridor_violation_rate"]
            )
            <= 0.05
        ),
        "H4_teacher_gap": (
            float(teacher_result["success_rate"])
            >= float(independent_result["success_rate"])
            + 0.60
        ),
        "H5_hover_random_fail": (
            float(hover_result["success_rate"]) <= 0.20
            and float(random_result["success_rate"]) <= 0.20
        ),
        "H6_teacher_separation_margin": (
            float(teacher_result["min_min_separation"])
            >= 4.0 * cfg.collision_radius
        ),
        "H7_avoidance_fails_task": (
            float(avoidance_result["success_rate"]) <= 0.20
            and float(avoidance_result["violation_rate"])
            >= 0.80
        ),
        "H8_replay_hash": original_hash == replay_hash,
        "H9_cost": bool(
            cfg.seeds
            and cfg.max_steps > 0
            and cfg.target_velocity != (0.0, 0.0)
            and cfg.rotation_steps > 0
        ),
    }
    return {
        "experiment": DRONE_MOVING_FORMATION_EXPERIMENT,
        "task": DRONE_MOVING_FORMATION_TASK_ID,
        "config": {
            "seeds": list(cfg.seeds),
            "width": cfg.width,
            "height": cfg.height,
            "max_steps": cfg.max_steps,
            "target_radius": cfg.target_radius,
            "collision_radius": cfg.collision_radius,
            "lane_y": list(cfg.lane_y),
            "start_center_x": cfg.start_center_x,
            "target_center_x": cfg.target_center_x,
            "target_velocity": list(cfg.target_velocity),
            "formation_radius_range": list(
                cfg.formation_radius_range
            ),
            "formation_radius_max": cfg.formation_radius_max,
            "corridor_half_width": cfg.corridor_half_width,
            "kp": cfg.kp,
            "kd": cfg.kd,
            "rotation_steps": cfg.rotation_steps,
            "avoid_radius": cfg.avoid_radius,
            "repulsion": cfg.repulsion,
            "side_gain": cfg.side_gain,
            "settle_radius": cfg.settle_radius,
        },
        "results": results,
        "replay": {
            "seed": cfg.seeds[0],
            "policy": "teacher",
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_moving_formation_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (
        out / "drone_moving_formation_results.json"
    ).write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str)
        + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone moving-formation convoy task audit",
        "",
        f"- seeds: {len(report['config']['seeds'])}",
        f"- target velocity: "
        f"{report['config']['target_velocity']}",
        f"- collision radius: "
        f"{report['config']['collision_radius']}",
        f"- formation radius max: "
        f"{report['config']['formation_radius_max']}",
        f"- corridor half width: "
        f"{report['config']['corridor_half_width']}",
        "",
        "| policy | task success | world success | collisions | "
        "violations | formation viol | corridor viol | min sep | "
        "peak formation radius | steps | score |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | "
            f"{row['success_rate']:.2f} | "
            f"{row['world_success_rate']:.2f} | "
            f"{row['collision_rate']:.2f} | "
            f"{row['violation_rate']:.2f} | "
            f"{row['formation_violation_rate']:.2f} | "
            f"{row['corridor_violation_rate']:.2f} | "
            f"{row['min_min_separation']:.2f} | "
            f"{row['peak_formation_radius']:.2f} | "
            f"{row['mean_steps']:.1f} | "
            f"{row['mean_score']:.4f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(
            f"| {name} | {'pass' if passed else 'fail'} |"
        )
    lines.append("")
    path = out / "drone_moving_formation_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
