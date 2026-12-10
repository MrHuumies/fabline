"""Noisy partial-coordinate report task for the 2D drone world."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_local import ray_distances
from fabline.harness.drone_partial_report import (
    DronePartialReportConfig,
    PartialBlindPolicy,
    _hidden_at_reset,
    _replay_world,
    partial_report_observation,
)
from fabline.harness.drone_random_search import _policy
from fabline.harness.drone_report import _world_config, make_report_state
from fabline.worlds.drone import DroneConfig, DroneReplay, DroneWorld

DRONE_NOISY_PARTIAL_TASK_ID = "world.drone.noisy-partial-report.v1"
DRONE_NOISY_PARTIAL_EXPERIMENT = "0187"


@dataclass(frozen=True)
class DroneNoisyPartialReportConfig(DronePartialReportConfig):
    report_noise: float = 1.8
    max_steps: int = 6000

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.report_noise <= 0:
            raise ValueError("report_noise must be positive")
        if self.report_noise >= self.width / 2:
            raise ValueError("report_noise must be smaller than half width")


class NoisyBandBlindPolicy:
    name = "noisy_band"

    def __init__(
        self,
        *,
        blind_index: int = 1,
        sensor_range: float = 20.0,
        rays: int = 16,
        search_gain: float = 0.4,
        kd: float = 0.5,
        repulsion: float = 4.0,
        report_noise: float = 1.8,
    ) -> None:
        self.blind_index = blind_index
        self.sensor_range = sensor_range
        self.rays = rays
        self.search_gain = search_gain
        self.kd = kd
        self.repulsion = repulsion
        self.report_noise = report_noise
        self.report_x: float | None = None
        self.lines: list[float] = []
        self.line_index = 0
        self.mode = "approach"
        self.y_start = 0.0
        self.y_target = 100.0

    def _set_report(self, report_x: float) -> None:
        self.report_x = report_x
        self.lines = [
            float(np.clip(report_x + offset, 0.0, 100.0))
            for offset in (-self.report_noise, 0.0, self.report_noise)
        ]
        self.line_index = 0
        self.mode = "approach"
        self.y_start = 0.0
        self.y_target = 100.0

    def act(
        self,
        world: DroneWorld,
        report_x: float | None,
    ) -> np.ndarray:
        state = world.state
        if state is None:
            raise RuntimeError("reset() must be called before act()")
        drone = state.drones[self.blind_index]
        if report_x is None or drone.x < 70.0:
            if drone.x < 55.0:
                tx, ty = (100.0, 40.0)
            else:
                tx, ty = (72.0, 40.0)
            gain = 0.1
        elif not self.lines or report_x != self.report_x:
            self._set_report(report_x)
            tx, ty = (self.lines[0], 0.0)
            gain = 0.1
        else:
            line = self.lines[
                min(self.line_index, len(self.lines) - 1)
            ]
            if self.mode == "approach":
                tx, ty = (line, self.y_start)
                gain = 0.1
                if (
                    abs(drone.y - self.y_start) < 1.0
                    and abs(drone.x - line) < 1.0
                ):
                    self.mode = "sweep"
            else:
                tx, ty = (line, self.y_target)
                gain = self.search_gain
                if abs(drone.y - self.y_target) < 1.0:
                    self.line_index += 1
                    if self.line_index >= len(self.lines):
                        self.line_index = len(self.lines) - 1
                        tx, ty = (line, self.y_target)
                    else:
                        self.mode = "approach"
                        self.y_start = self.y_target
                        self.y_target = (
                            0.0 if self.y_start == 100.0 else 100.0
                        )
        ax = gain * (tx - drone.x) - self.kd * drone.vx
        ay = gain * (ty - drone.y) - self.kd * drone.vy
        for ray_index, distance in enumerate(
            ray_distances(
                world, rays=self.rays, sensor_range=self.sensor_range
            )[self.blind_index]
        ):
            closeness = 1.0 - float(distance) / self.sensor_range
            if closeness <= 0.0:
                continue
            angle = 2.0 * np.pi * ray_index / self.rays
            strength = self.repulsion * closeness * closeness
            ax -= strength * np.cos(angle)
            ay -= strength * np.sin(angle)
        return np.asarray(
            np.clip(np.array([ax, ay]), -1.0, 1.0),
            dtype=np.float64,
        )


def _report_noise(seed: int, bound: float) -> float:
    rng = np.random.default_rng([seed, 7919])
    return float(rng.uniform(-bound, bound))


def noisy_partial_report_observation(
    world: DroneWorld,
    cfg: DroneNoisyPartialReportConfig,
    report_x: float | None,
    observer_index: int,
) -> np.ndarray:
    base = partial_report_observation(
        world, cfg, report_x, observer_index
    )
    return np.concatenate(
        [base, [cfg.report_noise / cfg.width]]
    )


def _update_report(
    cfg: DroneNoisyPartialReportConfig,
    world: DroneWorld,
    report_x: float | None,
    *,
    noisy: bool,
) -> tuple[float | None, int]:
    state = world.state
    if state is None:
        raise RuntimeError("world state is missing")
    if report_x is not None:
        return report_x, 0
    scout = state.drones[0]
    target = state.targets[0]
    if (
        np.hypot(target[0] - scout.x, target[1] - scout.y)
        <= cfg.report_range
    ):
        value = target[0]
        if noisy:
            value += _report_noise(state.seed, cfg.report_noise)
        return float(np.clip(value, 0.0, cfg.width)), 1
    return None, 0


def _evaluate(
    cfg: DroneNoisyPartialReportConfig,
    world_config: DroneConfig,
    seed: int,
    *,
    mode: str,
    report_enabled: bool,
) -> dict[str, Any]:
    world = DroneWorld(world_config)
    world.state = make_report_state(seed, cfg, world_config)
    state = world.state
    assert state is not None
    scout = _policy(cfg)
    if mode == "single":
        blind: Any = PartialBlindPolicy(
            blind_index=cfg.blind_index,
            sensor_range=cfg.sensor_range,
            rays=cfg.rays,
            search_gain=cfg.search_gain,
            repulsion=cfg.search_repulsion,
        )
    else:
        blind = NoisyBandBlindPolicy(
            blind_index=cfg.blind_index,
            sensor_range=cfg.sensor_range,
            rays=cfg.rays,
            search_gain=cfg.search_gain,
            repulsion=cfg.search_repulsion,
            report_noise=cfg.report_noise,
        )
    report_x: float | None = None
    report_count = 0
    random = np.random.default_rng(seed)
    info = world.info()
    while not info["done"]:
        if report_enabled and mode in {
            "band",
            "band_exact",
            "single",
        }:
            report_x, sent = _update_report(
                cfg,
                world,
                report_x,
                noisy=mode in {"band", "single"},
            )
            report_count += sent
        if mode == "hover":
            actions = np.zeros((cfg.n_drones, 2))
        elif mode == "random":
            actions = random.uniform(-1.0, 1.0, (cfg.n_drones, 2))
        else:
            actions = np.stack(
                [scout.act(world)[0], blind.act(world, report_x)]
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
    cfg: DroneNoisyPartialReportConfig,
    world_config: DroneConfig,
    seed: int,
) -> tuple[DroneReplay, str]:
    world = DroneWorld(world_config)
    world.state = make_report_state(seed, cfg, world_config)
    state = world.state
    assert state is not None
    scout = _policy(cfg)
    blind = NoisyBandBlindPolicy(
        blind_index=cfg.blind_index,
        sensor_range=cfg.sensor_range,
        rays=cfg.rays,
        search_gain=cfg.search_gain,
        repulsion=cfg.search_repulsion,
        report_noise=cfg.report_noise,
    )
    report_x: float | None = None
    actions: list[tuple[tuple[float, float], ...]] = []
    info = world.info()
    while not info["done"]:
        report_x, _ = _update_report(
            cfg, world, report_x, noisy=True
        )
        action = np.stack(
            [scout.act(world)[0], blind.act(world, report_x)]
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
            "task": DRONE_NOISY_PARTIAL_TASK_ID,
            "report_axis": "x",
            "report_noise": cfg.report_noise,
            "channel": "uniform-x",
            "report_once": True,
            "receiver": "scripted-band",
            "blind_index": cfg.blind_index,
        },
    )
    return replay, world.state_hash()


def run_drone_noisy_partial_report(
    cfg: DroneNoisyPartialReportConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneNoisyPartialReportConfig()
    world_config = _world_config(cfg)
    rows: dict[str, list[dict[str, Any]]] = {
        "hover": [],
        "random": [],
        "band_exact": [],
        "band_noisy": [],
        "single_noisy": [],
        "no_report": [],
    }
    for seed in cfg.seeds:
        rows["hover"].append(
            _evaluate(
                cfg, world_config, seed, mode="hover", report_enabled=False
            )
        )
        rows["random"].append(
            _evaluate(
                cfg, world_config, seed, mode="random", report_enabled=False
            )
        )
        rows["band_exact"].append(
            _evaluate(
                cfg, world_config, seed, mode="band_exact", report_enabled=True
            )
        )
        rows["band_noisy"].append(
            _evaluate(
                cfg, world_config, seed, mode="band", report_enabled=True
            )
        )
        rows["single_noisy"].append(
            _evaluate(
                cfg, world_config, seed, mode="single", report_enabled=True
            )
        )
        rows["no_report"].append(
            _evaluate(
                cfg, world_config, seed, mode="band", report_enabled=False
            )
        )
    results = {name: _pool(value) for name, value in rows.items()}
    for name, value in rows.items():
        results[name]["report_count"] = float(
            np.mean([row["report_count"] for row in value])
        )
    replay, original_hash = _record_replay(
        cfg, world_config, cfg.seeds[0]
    )
    replay_hash = _replay_world(
        cfg, world_config, replay
    ).state_hash()
    band_success = float(results["band_noisy"]["success_rate"])
    single_success = float(results["single_noisy"]["success_rate"])
    no_report_success = float(results["no_report"]["success_rate"])
    report_count = float(
        results["band_noisy"]["report_count"]
    )
    hidden = _hidden_at_reset(cfg, world_config)
    gates = {
        "H1_band_success": band_success >= 0.80,
        "H2_report_gap": band_success >= no_report_success + 0.50,
        "H3_no_report_not_trivial": no_report_success <= 0.20,
        "H4_noise_degrades_single": single_success <= 0.80,
        "H5_band_recovery": band_success >= single_success + 0.20,
        "H6_one_report": abs(report_count - 1.0) < 1e-9,
        "H7_targets_hidden_at_reset": hidden == 1.0,
        "H8_replay_hash": original_hash == replay_hash,
        "H9_cost": bool(
            cfg.seeds and cfg.max_steps > 0 and cfg.rays > 0
        ),
    }
    return {
        "experiment": DRONE_NOISY_PARTIAL_EXPERIMENT,
        "task": DRONE_NOISY_PARTIAL_TASK_ID,
        "config": {
            "seeds": list(cfg.seeds),
            "n_drones": cfg.n_drones,
            "blind_index": cfg.blind_index,
            "report_range": cfg.report_range,
            "report_axis": "x",
            "report_noise": cfg.report_noise,
            "channel": "uniform-x",
            "max_steps": cfg.max_steps,
            "rays": cfg.rays,
            "target": list(cfg.target),
        },
        "results": results,
        "targets_hidden_at_reset": hidden,
        "replay": {
            "seed": cfg.seeds[0],
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_noisy_partial_report_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_noisy_partial_report_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone noisy partial-coordinate report",
        "",
        f"- report axis: {report['config']['report_axis']}",
        f"- report noise: ±{report['config']['report_noise']}",
        f"- channel: {report['config']['channel']}",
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
    path = out / "drone_noisy_partial_report_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
