"""Delayed report task for a linearly moving target in the drone world."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_local import ray_distances
from fabline.harness.drone_random_search import _policy
from fabline.harness.drone_report import (
    BlindReportPolicy,
    DroneReportConfig,
    _world_config,
    make_report_state,
)
from fabline.worlds.drone import DroneConfig, DroneReplay, DroneState, DroneWorld

DRONE_MOVING_REPORT_TASK_ID = "world.drone.moving-report.v1"
DRONE_MOVING_REPORT_EXPERIMENT = "0190"

Report = tuple[float, float, int]


@dataclass(frozen=True)
class DroneMovingReportConfig(DroneReportConfig):
    target: tuple[float, float] = (62.0, 50.0)
    target_velocity: tuple[float, float] = (0.8, 0.0)
    report_delay: int = 30
    max_steps: int = 1200

    def __post_init__(self) -> None:
        super().__post_init__()
        if not 0.0 < self.target[0] < self.width:
            raise ValueError("target x must be in bounds")
        if not 0.0 < self.target[1] < self.height:
            raise ValueError("target y must be in bounds")
        if self.target_velocity == (0.0, 0.0):
            raise ValueError("target_velocity must be non-zero")
        if self.report_delay < 0:
            raise ValueError("report_delay must be non-negative")
        if self.max_steps <= self.report_delay:
            raise ValueError("max_steps must exceed report_delay")


def make_moving_report_state(
    seed: int,
    cfg: DroneMovingReportConfig,
    world_config: DroneConfig,
) -> DroneState:
    base = make_report_state(seed, cfg, world_config)
    return DroneState(
        seed=base.seed,
        tick=base.tick,
        width=base.width,
        height=base.height,
        drones=base.drones,
        targets=base.targets,
        obstacles=base.obstacles,
        wind=base.wind,
        target_velocities=(
            cfg.target_velocity,
            cfg.target_velocity,
        ),
    )


def _track_action(
    world: DroneWorld,
    cfg: DroneMovingReportConfig,
    index: int,
    tx: float,
    ty: float,
    vx_target: float,
    vy_target: float,
) -> np.ndarray:
    state = world.state
    if state is None:
        raise RuntimeError("reset() must be called before act()")
    drone = state.drones[index]
    drag = world.config.drag
    ax = (
        cfg.kp * (tx - drone.x)
        + vx_target
        + drag * vx_target
        - cfg.kd * (drone.vx - vx_target)
    )
    ay = (
        cfg.kp * (ty - drone.y)
        + vy_target
        + drag * vy_target
        - cfg.kd * (drone.vy - vy_target)
    )
    for ray_index, distance in enumerate(
        ray_distances(
            world, rays=cfg.rays, sensor_range=cfg.sensor_range
        )[index]
    ):
        closeness = 1.0 - float(distance) / cfg.sensor_range
        if closeness <= 0.0:
            continue
        angle = 2.0 * np.pi * ray_index / cfg.rays
        strength = cfg.search_repulsion * closeness * closeness
        ax -= strength * np.cos(angle)
        ay -= strength * np.sin(angle)
    return np.asarray(
        np.clip(np.array([ax, ay]), -1.0, 1.0),
        dtype=np.float64,
    )


class MovingScoutPolicy:
    """Track the visible moving target with velocity feedforward."""

    name = "moving_scout"

    def __init__(
        self,
        *,
        cfg: DroneMovingReportConfig,
    ) -> None:
        self.cfg = cfg
        self.fallback = _policy(cfg)

    def act(self, world: DroneWorld) -> np.ndarray:
        state = world.state
        if state is None:
            raise RuntimeError("reset() must be called before act()")
        target = state.targets[0]
        scout = state.drones[0]
        velocity = (
            state.target_velocities[0]
            if state.target_velocities
            else self.cfg.target_velocity
        )
        if (
            np.hypot(target[0] - scout.x, target[1] - scout.y)
            <= self.cfg.target_sensor_range
        ):
            return _track_action(
                world,
                self.cfg,
                0,
                target[0],
                target[1],
                velocity[0],
                velocity[1],
            )[None, :]
        return self.fallback.act(world)


def _predict_target(
    cfg: DroneMovingReportConfig,
    world_config: DroneConfig,
    report: Report,
    elapsed: int,
) -> tuple[float, float, float, float]:
    x = report[0] + cfg.target_velocity[0] * world_config.dt * elapsed
    y = report[1] + cfg.target_velocity[1] * world_config.dt * elapsed
    vx = cfg.target_velocity[0]
    vy = cfg.target_velocity[1]
    for _ in range(4):
        if x < 0.0:
            x = -x
            vx = -vx
        elif x > cfg.width:
            x = 2.0 * cfg.width - x
            vx = -vx
        if y < 0.0:
            y = -y
            vy = -vy
        elif y > cfg.height:
            y = 2.0 * cfg.height - y
            vy = -vy
    return x, y, vx, vy


class LeadReportPolicy:
    """Predict the target from a delayed report plus known velocity."""

    name = "lead_report"

    def __init__(
        self,
        *,
        cfg: DroneMovingReportConfig,
        world_config: DroneConfig,
    ) -> None:
        self.cfg = cfg
        self.dt = world_config.dt
        self.fallback = BlindReportPolicy(
            blind_index=cfg.blind_index,
            sensor_range=cfg.sensor_range,
            rays=cfg.rays,
            sweep_x=cfg.search_sweep_x,
            sweep_y=cfg.sweep_y,
            sweep_trigger=cfg.sweep_trigger,
            virtual_target=cfg.virtual_target,
            repulsion=cfg.search_repulsion,
            kp=cfg.kp,
            kd=cfg.kd,
        )

    def act(self, world: DroneWorld, report: Report | None) -> np.ndarray:
        if report is None:
            return self.fallback.act(world, None)
        state = world.state
        if state is None:
            raise RuntimeError("reset() must be called before act()")
        elapsed = state.tick - report[2]
        tx, ty, vx_target, vy_target = _predict_target(
            self.cfg, world.config, report, elapsed
        )
        return _track_action(
            world,
            self.cfg,
            self.cfg.blind_index,
            tx,
            ty,
            vx_target,
            vy_target,
        )


class NaiveReportPolicy:
    """Go to the reported point and ignore target motion."""

    name = "naive_report"

    def __init__(
        self,
        *,
        cfg: DroneMovingReportConfig,
    ) -> None:
        self.fallback = BlindReportPolicy(
            blind_index=cfg.blind_index,
            sensor_range=cfg.sensor_range,
            rays=cfg.rays,
            sweep_x=cfg.search_sweep_x,
            sweep_y=cfg.sweep_y,
            sweep_trigger=cfg.sweep_trigger,
            virtual_target=cfg.virtual_target,
            repulsion=cfg.search_repulsion,
            kp=cfg.kp,
            kd=cfg.kd,
        )

    def act(self, world: DroneWorld, report: Report | None) -> np.ndarray:
        if report is None:
            return self.fallback.act(world, None)
        return self.fallback.act(world, (report[0], report[1]))


class NoReportPolicy:
    name = "no_report"

    def __init__(self, *, cfg: DroneMovingReportConfig) -> None:
        self.fallback = BlindReportPolicy(
            blind_index=cfg.blind_index,
            sensor_range=cfg.sensor_range,
            rays=cfg.rays,
            sweep_x=cfg.search_sweep_x,
            sweep_y=cfg.sweep_y,
            sweep_trigger=cfg.sweep_trigger,
            virtual_target=cfg.virtual_target,
            repulsion=cfg.search_repulsion,
            kp=cfg.kp,
            kd=cfg.kd,
        )

    def act(self, world: DroneWorld, report: Report | None) -> np.ndarray:
        return self.fallback.act(world, None)


def _report_update(
    cfg: DroneMovingReportConfig,
    world: DroneWorld,
    sent_at: int | None,
    payload: tuple[float, float, int] | None,
) -> tuple[int | None, tuple[float, float, int] | None]:
    state = world.state
    if state is None:
        raise RuntimeError("world state is missing")
    if payload is not None:
        return sent_at, payload
    scout = state.drones[0]
    target = state.targets[0]
    if (
        np.hypot(target[0] - scout.x, target[1] - scout.y)
        <= cfg.report_range
    ):
        return state.tick, (target[0], target[1], state.tick)
    return None, None


def _deliver(
    cfg: DroneMovingReportConfig,
    state: DroneState,
    sent_at: int | None,
    payload: tuple[float, float, int] | None,
    *,
    delay: int,
) -> Report | None:
    if payload is None or sent_at is None:
        return None
    if state.tick >= sent_at + delay:
        return payload
    return None


def _evaluate(
    cfg: DroneMovingReportConfig,
    world_config: DroneConfig,
    seed: int,
    *,
    mode: str,
    delay: int | None = None,
) -> dict[str, Any]:
    world = DroneWorld(world_config)
    world.state = make_moving_report_state(seed, cfg, world_config)
    state = world.state
    assert state is not None
    scout = MovingScoutPolicy(cfg=cfg)
    if mode == "lead":
        blind: Any = LeadReportPolicy(cfg=cfg, world_config=world_config)
    elif mode == "naive":
        blind = NaiveReportPolicy(cfg=cfg)
    else:
        blind = NoReportPolicy(cfg=cfg)
    sent_at: int | None = None
    payload: tuple[float, float, int] | None = None
    report: Report | None = None
    report_count = 0
    actual_delay = cfg.report_delay if delay is None else delay
    info = world.info()
    while not info["done"]:
        if mode != "none":
            sent_at, payload = _report_update(
                cfg, world, sent_at, payload
            )
            report = _deliver(
                cfg,
                state,
                sent_at,
                payload,
                delay=actual_delay,
            )
            if report is not None:
                report_count = 1
        else:
            report = None
        actions = np.stack(
            [scout.act(world)[0], blind.act(world, report)]
        )
        _, _, _, _, info = world.step(actions)
        state = world.state
        assert state is not None
    distance = float(
        np.mean(
            [
                np.hypot(
                    drone.x - state.targets[index][0],
                    drone.y - state.targets[index][1],
                )
                for index, drone in enumerate(state.drones)
            ]
        )
    )
    return {
        "score": float(info["score"]),
        "success": 1.0 if info["success"] else 0.0,
        "collision": 0.0
        if all(drone.alive for drone in state.drones)
        else 1.0,
        "steps": float(info["tick"]),
        "final_distance": distance,
        "report_count": float(report_count),
    }


def _record_replay(
    cfg: DroneMovingReportConfig,
    world_config: DroneConfig,
    seed: int,
    *,
    delay: int,
) -> tuple[DroneReplay, str]:
    world = DroneWorld(world_config)
    world.state = make_moving_report_state(seed, cfg, world_config)
    state = world.state
    assert state is not None
    scout = MovingScoutPolicy(cfg=cfg)
    blind = LeadReportPolicy(cfg=cfg, world_config=world_config)
    sent_at: int | None = None
    payload: tuple[float, float, int] | None = None
    actions: list[tuple[tuple[float, float], ...]] = []
    info = world.info()
    while not info["done"]:
        sent_at, payload = _report_update(
            cfg, world, sent_at, payload
        )
        report = _deliver(
            cfg, state, sent_at, payload, delay=delay
        )
        action = np.stack(
            [scout.act(world)[0], blind.act(world, report)]
        )
        actions.append(
            tuple(
                (float(action[index, 0]), float(action[index, 1]))
                for index in range(cfg.n_drones)
            )
        )
        _, _, _, _, info = world.step(action)
        state = world.state
        assert state is not None
    replay = DroneReplay(
        seed=seed,
        actions=tuple(actions),
        metadata={
            "task": DRONE_MOVING_REPORT_TASK_ID,
            "target_velocity": list(cfg.target_velocity),
            "report_delay": delay,
            "report_once": True,
            "receiver": "lead",
            "blind_index": cfg.blind_index,
        },
    )
    return replay, world.state_hash()


def _replay_world(
    cfg: DroneMovingReportConfig,
    world_config: DroneConfig,
    replay: DroneReplay,
) -> DroneWorld:
    world = DroneWorld(world_config)
    world.state = make_moving_report_state(
        replay.seed, cfg, world_config
    )
    for step in replay.actions:
        world.step([[x, y] for x, y in step])
    return world


def _hidden_at_reset(
    cfg: DroneMovingReportConfig,
    world_config: DroneConfig,
) -> float:
    hidden = 0
    for seed in cfg.seeds:
        state = make_moving_report_state(
            seed, cfg, world_config
        )
        if all(
            np.hypot(
                target[0] - drone.x, target[1] - drone.y
            )
            > cfg.report_range
            for drone, target in zip(
                state.drones, state.targets, strict=False
            )
        ):
            hidden += 1
    return hidden / max(1, len(cfg.seeds))


def _target_displacement(
    cfg: DroneMovingReportConfig,
    world_config: DroneConfig,
) -> float:
    start = make_moving_report_state(
        cfg.seeds[0], cfg, world_config
    ).targets[0]
    world = DroneWorld(world_config)
    world.state = make_moving_report_state(
        cfg.seeds[0], cfg, world_config
    )
    for _ in range(min(100, cfg.max_steps)):
        world.step(np.zeros((cfg.n_drones, 2)))
    state = world.state
    assert state is not None
    return float(
        np.hypot(
            state.targets[0][0] - start[0],
            state.targets[0][1] - start[1],
        )
    )


def run_drone_moving_report(
    cfg: DroneMovingReportConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneMovingReportConfig()
    world_config = _world_config(cfg)
    rows: dict[str, list[dict[str, Any]]] = {
        "lead": [],
        "naive": [],
        "immediate": [],
        "no_report": [],
    }
    for seed in cfg.seeds:
        rows["lead"].append(
            _evaluate(cfg, world_config, seed, mode="lead")
        )
        rows["naive"].append(
            _evaluate(cfg, world_config, seed, mode="naive")
        )
        rows["immediate"].append(
            _evaluate(
                cfg, world_config, seed, mode="lead", delay=0
            )
        )
        rows["no_report"].append(
            _evaluate(cfg, world_config, seed, mode="none")
        )
    results = {name: _pool(value) for name, value in rows.items()}
    for name, value in rows.items():
        results[name]["report_count"] = float(
            np.mean([row["report_count"] for row in value])
        )
    replay, original_hash = _record_replay(
        cfg, world_config, cfg.seeds[0], delay=cfg.report_delay
    )
    replay_hash = _replay_world(
        cfg, world_config, replay
    ).state_hash()
    lead_success = float(results["lead"]["success_rate"])
    naive_success = float(results["naive"]["success_rate"])
    report_count = float(results["lead"]["report_count"])
    hidden = _hidden_at_reset(cfg, world_config)
    displacement = _target_displacement(cfg, world_config)
    gates = {
        "H1_lead_success": lead_success >= 0.80,
        "H2_delay_gap": lead_success >= naive_success + 0.50,
        "H3_naive_not_trivial": naive_success <= 0.20,
        "H4_one_report": abs(report_count - 1.0) < 1e-9,
        "H5_delay_positive": cfg.report_delay > 0,
        "H6_targets_hidden_at_reset": hidden == 1.0,
        "H7_target_moves": displacement > 0.0,
        "H8_replay_hash": original_hash == replay_hash,
        "H9_cost": bool(
            cfg.seeds and cfg.max_steps > 0 and cfg.rays > 0
        ),
    }
    return {
        "experiment": DRONE_MOVING_REPORT_EXPERIMENT,
        "task": DRONE_MOVING_REPORT_TASK_ID,
        "config": {
            "seeds": list(cfg.seeds),
            "n_drones": cfg.n_drones,
            "blind_index": cfg.blind_index,
            "report_range": cfg.report_range,
            "report_delay": cfg.report_delay,
            "target": list(cfg.target),
            "target_velocity": list(cfg.target_velocity),
            "max_steps": cfg.max_steps,
            "rays": cfg.rays,
        },
        "results": results,
        "targets_hidden_at_reset": hidden,
        "target_displacement": displacement,
        "replay": {
            "seed": cfg.seeds[0],
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_moving_report_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_moving_report_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone moving-target delayed report",
        "",
        f"- target: {report['config']['target']}",
        f"- velocity: {report['config']['target_velocity']}",
        f"- report delay: {report['config']['report_delay']} steps",
        "",
        "| policy | score | success | collision | steps | final distance | reports |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.4f} | "
            f"{row['success_rate']:.2f} | {row['collision_rate']:.2f} | "
            f"{row['mean_steps']:.1f} | "
            f"{row['mean_final_distance']:.2f} | "
            f"{row.get('report_count', 0.0):.1f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_moving_report_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
