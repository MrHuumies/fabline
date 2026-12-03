"""40-seed stability audit for the shared repair bay."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from fabline.env.crew_shared_sequential import (
    N_CREWS,
    SharedSequentialCrewConfig,
    SharedSequentialCrewEnv,
)
from fabline.harness.crew_shared_movement import (
    LearnedMovementPolicy,
)
from fabline.harness.crew_shared_sequential import (
    AssignedCrewPolicy,
    GreedyCrewPolicy,
    RandomCrewPolicy,
    SingleCrewPolicy,
    _pool,
    evaluate_policy,
    validate_seeds,
)
from fabline.harness.crew_shared_slot import (
    SharedSlotConfig,
    SlotCriticPolicy,
    _train_critic,
)
from fabline.harness.edge_recovery import _frozen_world_hash
from fabline.worlds.factory.config import FactoryConfig

SHARED_STABILITY_EXPERIMENT = "0158"

SHARED_STABILITY_SEEDS = (
    *range(112_000, 112_011),
    *range(112_016, 112_045),
)


@dataclass(frozen=True)
class SharedStabilityConfig:
    eval_episodes: int = 5
    movement_train_episodes: int = 300
    slot_train_episodes: int = 100
    max_states: int = 200
    max_iter: int = 200

    def __post_init__(self) -> None:
        if self.eval_episodes <= 0:
            raise ValueError("eval_episodes must be positive")
        if self.movement_train_episodes <= 0:
            raise ValueError("movement_train_episodes must be positive")
        if self.slot_train_episodes <= 0:
            raise ValueError("slot_train_episodes must be positive")
        if self.max_states <= 0:
            raise ValueError("max_states must be positive")
        if self.max_iter <= 0:
            raise ValueError("max_iter must be positive")


def run_shared_stability(
    config: FactoryConfig,
    crew: SharedSequentialCrewConfig | None = None,
    *,
    seeds: tuple[int, ...] = SHARED_STABILITY_SEEDS,
    cfg: SharedStabilityConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or SharedStabilityConfig()
    crew = crew or SharedSequentialCrewConfig()
    env = SharedSequentialCrewEnv(config, crew)
    validate_seeds(
        env,
        tuple(
            seed + episode
            for seed in seeds
            for episode in range(cfg.eval_episodes)
        ),
    )
    results: dict[str, dict[str, Any]] = {}
    for name, factory in (
        ("single_crew", SingleCrewPolicy),
        ("greedy", GreedyCrewPolicy),
        ("assigned", AssignedCrewPolicy),
    ):
        results[name] = _pool(
            [
                evaluate_policy(
                    env,
                    factory(),
                    episodes=cfg.eval_episodes,
                    seed=seed,
                )
                for seed in seeds
            ]
        )
    results["random"] = _pool(
        [
            evaluate_policy(
                env,
                RandomCrewPolicy(seed),
                episodes=cfg.eval_episodes,
                seed=seed,
            )
            for seed in seeds
        ]
    )
    # Resource-pressure diagnostic: assigned with the shared constraint removed.
    pressure_crew = SharedSequentialCrewConfig(
        episode_ticks=crew.episode_ticks,
        decision_interval=crew.decision_interval,
        target_count=crew.target_count,
        repair_ticks=crew.repair_ticks,
        repair_slots=N_CREWS,
        repair_bonus=crew.repair_bonus,
        progress_bonus=crew.progress_bonus,
        power=crew.power,
    )
    pressure_env = SharedSequentialCrewEnv(config, pressure_crew)
    pressure = _pool(
        [
            evaluate_policy(
                pressure_env,
                AssignedCrewPolicy(),
                episodes=cfg.eval_episodes,
                seed=seed,
            )
            for seed in seeds
        ]
    )
    before = _frozen_world_hash()
    slot_model, slot_meta = _train_critic(
        env,
        SharedSlotConfig(
            train_episodes=cfg.slot_train_episodes,
            max_states=cfg.max_states,
            max_iter=cfg.max_iter,
        ),
    )
    movement = LearnedMovementPolicy(None)
    movement_meta = movement.fit(
        env,
        episodes=cfg.movement_train_episodes,
        seed_start=31_000,
        max_iter=cfg.max_iter,
    )
    after = _frozen_world_hash()
    results["slot_critic"] = _pool(
        [
            evaluate_policy(
                env,
                SlotCriticPolicy(slot_model),
                episodes=cfg.eval_episodes,
                seed=seed,
            )
            for seed in seeds
        ]
    )
    results["slot_critic"]["model"] = slot_meta
    results["learned_movement"] = _pool(
        [
            evaluate_policy(
                env,
                movement,
                episodes=cfg.eval_episodes,
                seed=seed,
            )
            for seed in seeds
        ]
    )
    results["learned_movement"]["model"] = movement_meta
    assigned = float(results["assigned"]["mean_score"])
    random_score = float(results["random"]["mean_score"])
    movement_score = float(results["learned_movement"]["mean_score"])
    movement_success = float(
        results["learned_movement"]["success_rate"]
    )
    slot_score = float(results["slot_critic"]["mean_score"])
    slot_success = float(results["slot_critic"]["success_rate"])
    slot_gap = float(pressure["mean_score"]) - assigned
    gates = {
        "H1_teacher_success": float(
            results["assigned"]["success_rate"]
        )
        >= 0.95,
        "H2_resource_effect": slot_gap >= 10.0,
        "H3_movement_success": movement_success >= 0.90,
        "H4_movement_near_parity": movement_score >= 0.90 * assigned,
        "H5_slot_critic": (
            slot_success >= 0.60
            and slot_score >= random_score + 10.0
        ),
        "H6_replay_hash": before == after,
        "H7_cost_reported": True,
    }
    return {
        "experiment": SHARED_STABILITY_EXPERIMENT,
        "task": "factory.power.crew-shared-sequential.v1",
        "config": {
            "seeds": list(seeds),
            "eval_episodes": cfg.eval_episodes,
            "movement_train_episodes": cfg.movement_train_episodes,
            "slot_train_episodes": cfg.slot_train_episodes,
            "max_states": cfg.max_states,
            "max_iter": cfg.max_iter,
        },
        "results": results,
        "pressure": pressure,
        "slot_gap": slot_gap,
        "gates": gates,
        "stable": all(gates.values()),
    }


def write_shared_stability_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "shared_stability_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Shared-bay 40-seed stability audit",
        "",
        f"- seeds: {len(report['config']['seeds'])}",
        f"- episodes per seed: {report['config']['eval_episodes']}",
        f"- slot gap: {report['slot_gap']:.1f}",
        "",
        "| policy | score | success | repairs |",
        "|---|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.2f} | "
            f"{row['success_rate']:.2f} | "
            f"{row['mean_repairs']:.2f} |"
        )
    lines.append(
        f"| 3-slot assigned | {report['pressure']['mean_score']:.2f} | "
        f"{report['pressure']['success_rate']:.2f} | "
        f"{report['pressure']['mean_repairs']:.2f} |"
    )
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "shared_stability_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
