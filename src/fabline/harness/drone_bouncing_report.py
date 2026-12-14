"""Bouncing-target delayed report task for the 2D drone world."""

from __future__ import annotations

import json
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_local import ray_distances
from fabline.harness.drone_moving_report import (
    DroneMovingReportConfig,
    make_moving_report_state,
)
from fabline.harness.drone_random_search import _policy
from fabline.harness.drone_report import (
    BlindReportPolicy,
    _world_config,
)
from fabline.worlds.drone import (
    DroneConfig,
    DroneReplay,
    DroneState,
    DroneWorld,
)

DRONE_BOUNCING_REPORT_TASK_ID = "world.drone.bouncing-report.v1"
DRONE_BOUNCING_REPORT_EXPERIMENT = "0195"

Report = tuple[float, float, float, float, int]


@dataclass(frozen=True)
class DroneBouncingReportConfig(DroneMovingReportConfig):
    target: tuple[float, float] = (98.0, 50.0)
    target_velocity: tuple[float, float] = (0.6, 0.0)
    report_delay: int = 30
    max_steps: int = 800
    kp: float = 1.0


def _make_state(
    seed: int,
    cfg: DroneBouncingReportConfig,
    world_config: DroneConfig,
) -> DroneState:
    base = make_moving_report_state(seed, cfg, world_config)
    return replace(base, obstacles=())


def _predict(
    cfg: DroneBouncingReportConfig,
    world_config: DroneConfig,
    report: Report,
    elapsed: int,
    vx: float,
    vy: float,
) -> tuple[float, float, float, float]:
    x = report[0] + vx * world_config.dt * elapsed
    y = report[1] + vy * world_config.dt * elapsed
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


def _track(
    world: DroneWorld,
    cfg: DroneBouncingReportConfig,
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
    scale = world.config.thrust_max
    return np.asarray(
        np.clip(np.array([ax / scale, ay / scale]), -1.0, 1.0),
        dtype=np.float64,
    )


class BouncingScoutPolicy:
    name = "bouncing_scout"

    def __init__(self, *, cfg: DroneBouncingReportConfig) -> None:
        self.cfg = cfg
        self.fallback = _policy(cfg)

    def act(self, world: DroneWorld) -> np.ndarray:
        state = world.state
        if state is None:
            raise RuntimeError("reset() must be called before act()")
        target = state.targets[0]
        scout = state.drones[0]
        distance = np.hypot(
            target[0] - scout.x, target[1] - scout.y
        )
        if distance <= self.cfg.target_sensor_range:
            velocity = (
                state.target_velocities[0]
                if state.target_velocities
                else self.cfg.target_velocity
            )
            return _track(
                world,
                self.cfg,
                0,
                target[0],
                target[1],
                velocity[0],
                velocity[1],
            )[None, :]
        return self.fallback.act(world)


class BouncingLeadPolicy:
    name = "bouncing_lead"

    def __init__(self, *, cfg: DroneBouncingReportConfig) -> None:
        self.cfg = cfg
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

    def act(
        self, world: DroneWorld, report: Report | None
    ) -> np.ndarray:
        if report is None:
            return self.fallback.act(world, None)
        state = world.state
        if state is None:
            raise RuntimeError("reset() must be called before act()")
        elapsed = state.tick - report[4]
        tx, ty, vx, vy = _predict(
            self.cfg,
            world.config,
            report,
            elapsed,
            report[2],
            report[3],
        )
        return _track(
            world,
            self.cfg,
            self.cfg.blind_index,
            tx,
            ty,
            vx,
            vy,
        )


class BouncingStalePolicy:
    name = "bouncing_stale"

    def __init__(self, *, cfg: DroneBouncingReportConfig) -> None:
        self.cfg = cfg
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

    def act(
        self, world: DroneWorld, report: Report | None
    ) -> np.ndarray:
        if report is None:
            return self.fallback.act(world, None)
        state = world.state
        if state is None:
            raise RuntimeError("reset() must be called before act()")
        elapsed = state.tick - report[4]
        tx, ty, vx, vy = _predict(
            self.cfg,
            world.config,
            report,
            elapsed,
            self.cfg.target_velocity[0],
            self.cfg.target_velocity[1],
        )
        return _track(
            world,
            self.cfg,
            self.cfg.blind_index,
            tx,
            ty,
            vx,
            vy,
        )


class BouncingNaivePolicy:
    name = "bouncing_naive"

    def __init__(self, *, cfg: DroneBouncingReportConfig) -> None:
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

    def act(
        self, world: DroneWorld, report: Report | None
    ) -> np.ndarray:
        if report is None:
            return self.fallback.act(world, None)
        return self.fallback.act(world, (report[0], report[1]))


class BouncingNoReportPolicy:
    name = "bouncing_no_report"

    def __init__(self, *, cfg: DroneBouncingReportConfig) -> None:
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

    def act(
        self, world: DroneWorld, report: Report | None
    ) -> np.ndarray:
        return self.fallback.act(world, None)


def _update_report(
    cfg: DroneBouncingReportConfig,
    world: DroneWorld,
    payload: Report | None,
) -> Report | None:
    state = world.state
    if state is None:
        raise RuntimeError("world state is missing")
    if payload is not None:
        return payload
    scout = state.drones[0]
    target = state.targets[0]
    if (
        np.hypot(target[0] - scout.x, target[1] - scout.y)
        <= cfg.report_range
    ):
        velocity = (
            state.target_velocities[0]
            if state.target_velocities
            else cfg.target_velocity
        )
        return (
            target[0],
            target[1],
            velocity[0],
            velocity[1],
            state.tick,
        )
    return None


def _deliver(
    cfg: DroneBouncingReportConfig,
    state: Any,
    payload: Report | None,
    delay: int,
) -> Report | None:
    if payload is None:
        return None
    if state.tick >= payload[4] + delay:
        return payload
    return None


def _evaluate(
    cfg: DroneBouncingReportConfig,
    world_config: DroneConfig,
    seed: int,
    *,
    mode: str,
    delay: int | None = None,
) -> dict[str, Any]:
    world = DroneWorld(world_config)
    world.state = _make_state(seed, cfg, world_config)
    state = world.state
    assert state is not None
    scout = BouncingScoutPolicy(cfg=cfg)
    if mode == "lead":
        blind: Any = BouncingLeadPolicy(cfg=cfg)
    elif mode == "stale":
        blind = BouncingStalePolicy(cfg=cfg)
    elif mode == "naive":
        blind = BouncingNaivePolicy(cfg=cfg)
    else:
        blind = BouncingNoReportPolicy(cfg=cfg)
    actual_delay = cfg.report_delay if delay is None else delay
    payload: Report | None = None
    report: Report | None = None
    report_count = 0
    bounced = False
    info = world.info()
    while not info["done"]:
        if mode != "no_report":
            payload = _update_report(cfg, world, payload)
            report = _deliver(
                cfg, world.state, payload, actual_delay
            )
            if report is not None:
                report_count = 1
            if (
                world.state is not None
                and world.state.target_velocities
                and world.state.target_velocities[0][0] < 0.0
            ):
                bounced = True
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
        "bounced": 1.0 if bounced else 0.0,
    }


def _record_replay(
    cfg: DroneBouncingReportConfig,
    world_config: DroneConfig,
    seed: int,
    *,
    delay: int,
) -> tuple[DroneReplay, str]:
    world = DroneWorld(world_config)
    world.state = _make_state(seed, cfg, world_config)
    scout = BouncingScoutPolicy(cfg=cfg)
    blind = BouncingLeadPolicy(cfg=cfg)
    payload: Report | None = None
    actions: list[tuple[tuple[float, float], ...]] = []
    info = world.info()
    while not info["done"]:
        payload = _update_report(cfg, world, payload)
        report = _deliver(cfg, world.state, payload, delay)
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
    replay = DroneReplay(
        seed=seed,
        actions=tuple(actions),
        metadata={
            "task": DRONE_BOUNCING_REPORT_TASK_ID,
            "target_velocity": list(cfg.target_velocity),
            "report_delay": delay,
            "report_once": True,
            "receiver": "lead",
            "blind_index": cfg.blind_index,
        },
    )
    return replay, world.state_hash()


def _replay_world(
    cfg: DroneBouncingReportConfig,
    world_config: DroneConfig,
    replay: DroneReplay,
) -> DroneWorld:
    world = DroneWorld(world_config)
    world.state = _make_state(replay.seed, cfg, world_config)
    for step in replay.actions:
        world.step([[x, y] for x, y in step])
    return world


def _hidden_at_reset(
    cfg: DroneBouncingReportConfig,
    world_config: DroneConfig,
) -> float:
    hidden = 0
    for seed in cfg.seeds:
        state = _make_state(seed, cfg, world_config)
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


def run_drone_bouncing_report(
    cfg: DroneBouncingReportConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneBouncingReportConfig()
    world_config = _world_config(cfg)
    rows: dict[str, list[dict[str, Any]]] = {
        "lead": [],
        "stale": [],
        "naive": [],
        "no_report": [],
    }
    for seed in cfg.seeds:
        for mode in ("lead", "stale", "naive", "no_report"):
            rows[mode].append(
                _evaluate(
                    cfg,
                    world_config,
                    seed,
                    mode=mode,
                )
            )
    results = {name: _pool(value) for name, value in rows.items()}
    for name, value in rows.items():
        results[name]["report_count"] = float(
            np.mean([row["report_count"] for row in value])
        )
        results[name]["bounced"] = float(
            np.mean([row["bounced"] for row in value])
        )
    replay, original_hash = _record_replay(
        cfg, world_config, cfg.seeds[0], delay=cfg.report_delay
    )
    replay_hash = _replay_world(
        cfg, world_config, replay
    ).state_hash()
    lead_success = float(results["lead"]["success_rate"])
    stale_success = float(results["stale"]["success_rate"])
    naive_success = float(results["naive"]["success_rate"])
    one_report = all(
        abs(float(results[name]["report_count"]) - 1.0) < 1e-9
        for name in ("lead", "stale", "naive")
    ) and abs(float(results["no_report"]["report_count"])) < 1e-9
    hidden = _hidden_at_reset(cfg, world_config)
    bounced = float(results["lead"]["bounced"])
    gates = {
        "H1_lead_success": lead_success >= 0.80,
        "H2_stale_fails": stale_success <= 0.20,
        "H3_velocity_gap": lead_success >= stale_success + 0.50,
        "H4_naive_fails": naive_success <= 0.20,
        "H5_one_report": one_report,
        "H6_targets_hidden_at_reset": hidden == 1.0,
        "H7_target_bounces": bounced == 1.0,
        "H8_replay_hash": original_hash == replay_hash,
        "H9_cost": bool(
            cfg.seeds and cfg.max_steps > 0 and cfg.rays > 0
        ),
    }
    return {
        "experiment": DRONE_BOUNCING_REPORT_EXPERIMENT,
        "task": DRONE_BOUNCING_REPORT_TASK_ID,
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
            "kp": cfg.kp,
        },
        "results": results,
        "targets_hidden_at_reset": hidden,
        "replay": {
            "seed": cfg.seeds[0],
            "delay": cfg.report_delay,
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_bouncing_report_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_bouncing_report_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone bouncing-target delayed report",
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
    path = out / "drone_bouncing_report_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
