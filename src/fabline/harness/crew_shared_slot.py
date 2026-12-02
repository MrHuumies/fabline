"""Per-step centralized slot critic for the shared repair bay.

When multiple crews are adjacent to failed targets, a learned critic chooses
which crew gets the single repair slot. Assignment and movement stay scripted.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.env.crew_shared_sequential import (
    N_CREWS,
    SharedSequentialCrewConfig,
    SharedSequentialCrewEnv,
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
from fabline.harness.edge_recovery import _frozen_world_hash
from fabline.worlds.factory.config import FactoryConfig

SHARED_SLOT_EXPERIMENT = "0154"
ASSIGNMENT_HYBRID_REFERENCE = 46.0


@dataclass(frozen=True)
class SharedSlotConfig:
    train_episodes: int = 100
    train_seed_start: int = 31_000
    max_states: int = 200
    eval_episodes: int = 5
    max_iter: int = 200
    hybrid_reference: float = ASSIGNMENT_HYBRID_REFERENCE

    def __post_init__(self) -> None:
        if self.train_episodes <= 0:
            raise ValueError("train_episodes must be positive")
        if self.max_states <= 0:
            raise ValueError("max_states must be positive")
        if self.eval_episodes <= 0:
            raise ValueError("eval_episodes must be positive")
        if self.max_iter <= 0:
            raise ValueError("max_iter must be positive")
        if self.hybrid_reference < 0:
            raise ValueError("hybrid_reference must be non-negative")


def _adjacent(env: SharedSequentialCrewEnv) -> list[int]:
    return [
        crew_index
        for crew_index in range(N_CREWS)
        if any(
            env.adjacent(crew_index, target_index)
            for target_index in range(len(env.targets))
        )
    ]


def _features(
    env: SharedSequentialCrewEnv,
    crew_index: int,
) -> np.ndarray:
    one_hot = np.zeros(N_CREWS, dtype=np.float32)
    one_hot[crew_index] = 1.0
    return np.concatenate([env.observe(), one_hot])


def _run_forced(
    env: SharedSequentialCrewEnv,
    teacher: AssignedCrewPolicy,
    forced: int,
) -> float:
    done = False
    info: dict[str, Any] = {}
    first = True
    while not done:
        if first:
            adjacent = _adjacent(env)
            actions = [4, 4, 4]
            if forced in adjacent:
                actions[forced] = 5
        else:
            actions = list(teacher.act(env))
        _, _, terminated, truncated, info = env.step(
            (actions[0], actions[1], actions[2])
        )
        done = terminated or truncated
        first = False
    return float(info["score"])


class SlotCriticPolicy:
    name = "slot_critic"

    def __init__(self, model: Any) -> None:
        self.model = model
        self.teacher = AssignedCrewPolicy()

    def act(
        self, env: SharedSequentialCrewEnv
    ) -> tuple[int, int, int]:
        actions = list(self.teacher.act(env))
        adjacent = _adjacent(env)
        if len(adjacent) > 1:
            features = np.stack(
                [_features(env, crew) for crew in adjacent]
            )
            prediction = self.model.predict(features)
            chosen = adjacent[int(np.argmax(prediction))]
            for crew_index in range(N_CREWS):
                actions[crew_index] = 5 if crew_index == chosen else 4
        return actions[0], actions[1], actions[2]


def _train_critic(
    env: SharedSequentialCrewEnv,
    cfg: SharedSlotConfig,
) -> tuple[Any, dict[str, Any]]:
    from sklearn.ensemble import HistGradientBoostingRegressor

    teacher = AssignedCrewPolicy()
    features: list[np.ndarray] = []
    labels: list[float] = []
    states = 0
    episodes = 0
    attempt = 0
    started = time.perf_counter()
    while episodes < cfg.train_episodes and states < cfg.max_states:
        try:
            env.reset(cfg.train_seed_start + attempt)
        except RuntimeError:
            attempt += 1
            if attempt > cfg.train_episodes * 10:
                raise RuntimeError(
                    "too many invalid shared-crew layouts"
                ) from None
            continue
        done = False
        while not done and states < cfg.max_states:
            adjacent = _adjacent(env)
            if len(adjacent) > 1:
                for crew_index in adjacent:
                    clone = env.clone()
                    features.append(_features(env, crew_index))
                    labels.append(_run_forced(clone, teacher, crew_index))
                states += 1
            _, _, terminated, truncated, _ = env.step(
                teacher.act(env)
            )
            done = terminated or truncated
        episodes += 1
        attempt += 1
    design = np.stack(features)
    target = np.asarray(labels, dtype=np.float64)
    model = HistGradientBoostingRegressor(
        max_iter=cfg.max_iter,
        random_state=0,
    )
    model.fit(design, target)
    return model, {
        "rows": int(len(design)),
        "states": states,
        "episodes": episodes,
        "max_iter": cfg.max_iter,
        "label_mean": float(target.mean()),
        "train_seconds": float(time.perf_counter() - started),
    }


def run_shared_slot(
    config: FactoryConfig,
    crew: SharedSequentialCrewConfig | None = None,
    *,
    seeds: tuple[int, ...] = (110150, 110151, 110152, 110153, 110154),
    cfg: SharedSlotConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or SharedSlotConfig()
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
    before = _frozen_world_hash()
    model, meta = _train_critic(env, cfg)
    after = _frozen_world_hash()
    results["slot_critic"] = _pool(
        [
            evaluate_policy(
                env,
                SlotCriticPolicy(model),
                episodes=cfg.eval_episodes,
                seed=seed,
            )
            for seed in seeds
        ]
    )
    results["slot_critic"]["model"] = meta
    learned = float(results["slot_critic"]["mean_score"])
    random_score = float(results["random"]["mean_score"])
    assigned_score = float(results["assigned"]["mean_score"])
    gates = {
        "H1_teacher_success": float(
            results["assigned"]["success_rate"]
        )
        >= 0.60,
        "H2_critic_gap": learned >= random_score + 10.0,
        "H3_critic_success": float(
            results["slot_critic"]["success_rate"]
        )
        >= 0.60,
        "H4_beats_assignment_hybrid": learned
        >= cfg.hybrid_reference + 10.0,
        "H5_approaches_assigned": learned >= 0.75 * assigned_score,
        "H6_cost_replay": bool(
            meta["rows"] > 0
            and meta["states"] > 0
            and meta["train_seconds"] > 0.0
            and before == after
        ),
    }
    return {
        "experiment": SHARED_SLOT_EXPERIMENT,
        "task": "factory.power.crew-shared-sequential.v1",
        "config": {
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "max_states": cfg.max_states,
            "eval_episodes": cfg.eval_episodes,
            "max_iter": cfg.max_iter,
            "hybrid_reference": cfg.hybrid_reference,
            "seeds": list(seeds),
        },
        "results": results,
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_shared_slot_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "shared_slot_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Per-step slot critic on the shared bay",
        "",
        f"- training states: {report['results']['slot_critic']['model']['states']}",
        f"- training rows: {report['results']['slot_critic']['model']['rows']}",
        f"- evaluation seeds: {report['config']['seeds']}",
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
    lines.extend(
        ["", "## Gates", "", "| Gate | Result |", "|---|---|"]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "shared_slot_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
