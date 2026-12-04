"""Target-search task for the 2D drone world.

The target offset is hidden until the drone is within a limited beacon range.
The drone must search toward a virtual point, follow the wall/gap, and switch to
the target when it becomes visible.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_gap import (
    DRONE_GAP_TASK_ID,
    DroneGapConfig,
    _evaluate,
    _record_replay,
    _replay_world,
    _world_config,
    make_gap_state,
)
from fabline.harness.drone_local import ray_distances
from fabline.harness.drone_waypoint import (
    HoverPolicy,
    PDPolicy,
    RandomPolicy,
)
from fabline.worlds.drone import (
    DroneConfig,
    DroneReplay,
    DroneWorld,
)

DRONE_SEARCH_TASK_ID = "world.drone.target-search.v1"
DRONE_SEARCH_EXPERIMENT = "0172"


class SearchPolicyProtocol(Protocol):
    name: str

    def act(self, world: DroneWorld) -> np.ndarray: ...


@dataclass(frozen=True)
class DroneSearchConfig(DroneGapConfig):
    target_sensor_range: float = 30.0
    virtual_target: tuple[float, float] = (100.0, 50.0)
    search_repulsion: float = 4.0

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.target_sensor_range <= 0:
            raise ValueError("target_sensor_range must be positive")
        if not 0.0 <= self.virtual_target[0] <= self.width:
            raise ValueError("virtual_target x out of bounds")
        if not 0.0 <= self.virtual_target[1] <= self.height:
            raise ValueError("virtual_target y out of bounds")
        if self.search_repulsion < 0:
            raise ValueError("search_repulsion must be non-negative")


def search_observation(
    world: DroneWorld,
    cfg: DroneSearchConfig,
) -> np.ndarray:
    state = world.state
    if state is None:
        raise RuntimeError("reset() must be called before sensing")
    base = world.observe().copy()
    for index, drone in enumerate(state.drones):
        tx, ty = state.targets[index]
        if np.hypot(tx - drone.x, ty - drone.y) > cfg.target_sensor_range:
            offset = 2 + index * 8 + 6
            base[offset] = 0.0
            base[offset + 1] = 0.0
    ranges = ray_distances(
        world, rays=cfg.rays, sensor_range=cfg.sensor_range
    )
    return np.concatenate(
        [base, (ranges / cfg.sensor_range).reshape(-1)]
    )


class SearchPotentialPolicy:
    name = "search_potential"

    def __init__(
        self,
        *,
        beacon_range: float = 30.0,
        virtual_target: tuple[float, float] = (100.0, 50.0),
        search_repulsion: float = 4.0,
        kp: float = 0.1,
        kd: float = 0.5,
        sensor_range: float = 20.0,
        rays: int = 16,
    ) -> None:
        self.beacon_range = beacon_range
        self.virtual_target = virtual_target
        self.search_repulsion = search_repulsion
        self.kp = kp
        self.kd = kd
        self.sensor_range = sensor_range
        self.rays = rays

    def act(self, world: DroneWorld) -> np.ndarray:
        state = world.state
        if state is None:
            raise RuntimeError("reset() must be called before act()")
        ranges = ray_distances(
            world, rays=self.rays, sensor_range=self.sensor_range
        )
        actions = np.zeros((world.config.n_drones, 2), dtype=np.float64)
        for index, drone in enumerate(state.drones):
            target = state.targets[index]
            visible = (
                np.hypot(target[0] - drone.x, target[1] - drone.y)
                <= self.beacon_range
            )
            tx, ty = (
                target if visible else self.virtual_target
            )
            ax = self.kp * (tx - drone.x) - self.kd * drone.vx
            ay = self.kp * (ty - drone.y) - self.kd * drone.vy
            for ray_index, distance in enumerate(ranges[index]):
                closeness = 1.0 - float(distance) / self.sensor_range
                if closeness <= 0.0:
                    continue
                angle = 2.0 * np.pi * ray_index / self.rays
                strength = self.search_repulsion * closeness * closeness
                ax -= strength * np.cos(angle)
                ay -= strength * np.sin(angle)
            actions[index] = (ax, ay)
        return np.clip(actions, -1.0, 1.0)


def _policy(cfg: DroneSearchConfig) -> SearchPotentialPolicy:
    return SearchPotentialPolicy(
        beacon_range=cfg.target_sensor_range,
        virtual_target=cfg.virtual_target,
        search_repulsion=cfg.search_repulsion,
        kp=cfg.kp,
        kd=cfg.kd,
        sensor_range=cfg.sensor_range,
        rays=cfg.rays,
    )


def _record_search_replay(
    cfg: DroneSearchConfig,
    world_config: DroneConfig,
    seed: int,
    policy: SearchPolicyProtocol,
) -> tuple[DroneReplay, str]:
    replay, original_hash = _record_replay(
        cfg, world_config, seed, policy
    )
    return (
        DroneReplay(
            seed=replay.seed,
            actions=replay.actions,
            metadata={
                **replay.metadata,
                "task": DRONE_SEARCH_TASK_ID,
                "target_sensor_range": cfg.target_sensor_range,
                "virtual_target": list(cfg.virtual_target),
            },
        ),
        original_hash,
    )


def _target_hidden_at_reset(
    cfg: DroneSearchConfig,
    world_config: DroneConfig,
) -> float:
    hidden = 0
    for seed in cfg.seeds:
        state = make_gap_state(seed, cfg, world_config)
        drone = state.drones[0]
        target = state.targets[0]
        if np.hypot(
            target[0] - drone.x, target[1] - drone.y
        ) > cfg.target_sensor_range:
            hidden += 1
    return hidden / max(1, len(cfg.seeds))


def run_drone_search(
    cfg: DroneSearchConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneSearchConfig()
    world_config = _world_config(cfg)
    search_policy = _policy(cfg)
    rows: dict[str, list[dict[str, Any]]] = {
        "hover": [],
        "random": [],
        "pd_privileged": [],
        "search": [],
    }
    for seed in cfg.seeds:
        policies: dict[str, SearchPolicyProtocol] = {
            "hover": HoverPolicy(),
            "random": RandomPolicy(seed),
            "pd_privileged": PDPolicy(),
            "search": search_policy,
        }
        for name, policy in policies.items():
            rows[name].append(_evaluate(cfg, world_config, policy, seed))
    results = {name: _pool(value) for name, value in rows.items()}
    replay, original_hash = _record_search_replay(
        cfg, world_config, cfg.seeds[0], search_policy
    )
    replay_hash = _replay_world(
        cfg, world_config, replay
    ).state_hash()
    search_success = float(results["search"]["success_rate"])
    random_success = float(results["random"]["success_rate"])
    hidden = _target_hidden_at_reset(cfg, world_config)
    gates = {
        "H1_search_success": search_success >= 0.80,
        "H2_search_gap": search_success >= random_success + 0.50,
        "H3_random_not_trivial": random_success <= 0.20,
        "H4_target_hidden_at_reset": hidden == 1.0,
        "H5_replay_hash": original_hash == replay_hash,
        "H6_cost": bool(cfg.seeds and cfg.max_steps > 0 and cfg.rays > 0),
    }
    return {
        "experiment": DRONE_SEARCH_EXPERIMENT,
        "task": DRONE_SEARCH_TASK_ID,
        "config": {
            **{
                "seeds": list(cfg.seeds),
                "width": cfg.width,
                "height": cfg.height,
                "max_steps": cfg.max_steps,
                "target_radius": cfg.target_radius,
                "wall_x": cfg.wall_x,
                "gap_center": cfg.gap_center,
                "gap_width": cfg.gap_width,
                "obstacle_radius": cfg.obstacle_radius,
                "obstacle_spacing": cfg.obstacle_spacing,
                "start_x": list(cfg.start_x),
                "start_y": list(cfg.start_y),
                "target": list(cfg.target),
                "sensor_range": cfg.sensor_range,
                "rays": cfg.rays,
                "kp": cfg.kp,
                "kd": cfg.kd,
                "repulsion": cfg.repulsion,
            },
            "target_sensor_range": cfg.target_sensor_range,
            "virtual_target": list(cfg.virtual_target),
            "search_repulsion": cfg.search_repulsion,
            "source_task": DRONE_GAP_TASK_ID,
        },
        "results": results,
        "target_hidden_at_reset": hidden,
        "replay": {
            "seed": cfg.seeds[0],
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_search_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_search_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone target-search waypoint",
        "",
        f"- seeds: {len(report['config']['seeds'])}",
        f"- beacon range: {report['config']['target_sensor_range']}",
        f"- target hidden at reset: "
        f"{report['target_hidden_at_reset']:.2f}",
        "",
        "| policy | score | success | collision | steps | final distance |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.4f} | "
            f"{row['success_rate']:.2f} | {row['collision_rate']:.2f} | "
            f"{row['mean_steps']:.1f} | "
            f"{row['mean_final_distance']:.2f} |"
        )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "drone_search_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
