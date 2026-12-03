"""Centralized joint-report critic for the Phase 2c report channel."""

from __future__ import annotations

import itertools
import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.env.crew_shared_local import (
    LocalViewSharedCrewEnv,
    SharedLocalCrewConfig,
)
from fabline.env.crew_shared_report import (
    ReportChannelSharedCrewEnv,
    SharedReportCrewConfig,
)
from fabline.harness.crew_shared_local import (
    LocalAssignedPolicy,
    LocalSinglePolicy,
)
from fabline.harness.crew_shared_report import (
    ReportAssignedPolicy,
    ReportGreedyPolicy,
)
from fabline.harness.crew_shared_sequential import (
    AssignedCrewPolicy,
    RandomCrewPolicy,
    _pool,
    evaluate_policy,
    validate_seeds,
)
from fabline.harness.edge_recovery import _frozen_world_hash
from fabline.worlds.factory.config import FactoryConfig

SHARED_REPORTER_EXPERIMENT = "0164"


@dataclass(frozen=True)
class SharedReporterConfig:
    train_episodes: int = 100
    max_states: int = 200
    eval_episodes: int = 5
    max_iter: int = 200

    def __post_init__(self) -> None:
        if self.train_episodes <= 0:
            raise ValueError("train_episodes must be positive")
        if self.max_states <= 0:
            raise ValueError("max_states must be positive")
        if self.eval_episodes <= 0:
            raise ValueError("eval_episodes must be positive")
        if self.max_iter <= 0:
            raise ValueError("max_iter must be positive")


def _choices(
    env: ReportChannelSharedCrewEnv,
) -> list[tuple[int | None, ...]]:
    visible = []
    for crew_index in range(3):
        options = [
            target_index
            for target_index in range(len(env.targets))
            if env.visible(crew_index, target_index)
        ]
        visible.append([*options, None])
    return list(itertools.product(*visible))


def _features(
    env: ReportChannelSharedCrewEnv,
    reports: tuple[int | None, ...],
) -> np.ndarray:
    one_hot = np.zeros((3, len(env.targets)), dtype=np.float32)
    for crew_index, target_index in enumerate(reports):
        if target_index is not None:
            one_hot[crew_index, target_index] = 1.0
    return np.concatenate([env.observe(), one_hot.reshape(-1)])


def _run_from(
    env: ReportChannelSharedCrewEnv,
    reports: tuple[int | None, ...],
    policy: Any,
) -> float:
    env.reports = list(reports)
    done = False
    info: dict[str, Any] = {}
    while not done:
        _, _, terminated, truncated, info = env.step(policy.act(env))
        done = terminated or truncated
    return float(info["score"])


class JointReporterPolicy:
    name = "joint_reporter"

    def __init__(self, model: Any) -> None:
        self.model = model
        self.base = ReportGreedyPolicy()

    def act(
        self, env: ReportChannelSharedCrewEnv
    ) -> tuple[int, int, int]:
        tuples = _choices(env)
        features = np.stack(
            [_features(env, reports) for reports in tuples]
        )
        prediction = self.model.predict(features)
        env.reports = list(tuples[int(np.argmax(prediction))])
        return self.base.act(env)


def _train(
    env: ReportChannelSharedCrewEnv,
    cfg: SharedReporterConfig,
) -> tuple[Any, dict[str, Any]]:
    from sklearn.ensemble import HistGradientBoostingRegressor

    policy = ReportGreedyPolicy()
    features: list[np.ndarray] = []
    labels: list[float] = []
    states = 0
    episodes = 0
    attempt = 0
    started = time.perf_counter()
    while episodes < cfg.train_episodes and states < cfg.max_states:
        try:
            env.reset(31_000 + attempt)
        except RuntimeError:
            attempt += 1
            if attempt > cfg.train_episodes * 10:
                raise RuntimeError(
                    "too many invalid report-crew layouts"
                ) from None
            continue
        done = False
        while not done and states < cfg.max_states:
            tuples = _choices(env)
            if len(tuples) > 1:
                for reports in tuples:
                    clone = env.clone()
                    features.append(_features(env, reports))
                    labels.append(
                        _run_from(clone, reports, policy)
                    )
                states += 1
            _, _, terminated, truncated, _ = env.step(
                policy.act(env)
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


def run_shared_reporter(
    config: FactoryConfig,
    crew: SharedReportCrewConfig | None = None,
    *,
    seeds: tuple[int, ...] = (110150, 110151, 110152, 110153, 110154),
    cfg: SharedReporterConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or SharedReporterConfig()
    crew = crew or SharedReportCrewConfig()
    before = _frozen_world_hash()
    env = ReportChannelSharedCrewEnv(config, crew)
    validate_seeds(
        env,
        tuple(
            seed + episode
            for seed in seeds
            for episode in range(cfg.eval_episodes)
        ),
    )
    results: dict[str, dict[str, Any]] = {}
    report_policies: tuple[tuple[str, Any], ...] = (
        ("single_crew", LocalSinglePolicy),
        ("report_assigned", ReportAssignedPolicy),
        ("report_greedy", ReportGreedyPolicy),
    )
    for name, factory in report_policies:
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
    union_crew = SharedLocalCrewConfig(
        episode_ticks=crew.episode_ticks,
        decision_interval=crew.decision_interval,
        target_count=crew.target_count,
        repair_ticks=crew.repair_ticks,
        repair_slots=crew.repair_slots,
        radius=crew.radius,
    )
    union_env = LocalViewSharedCrewEnv(config, union_crew)
    union_policy: Any = LocalAssignedPolicy()
    results["union_local_assigned"] = _pool(
        [
            evaluate_policy(
                union_env,
                union_policy,
                episodes=cfg.eval_episodes,
                seed=seed,
            )
            for seed in seeds
        ]
    )
    results["full_assigned"] = _pool(
        [
            evaluate_policy(
                env,
                AssignedCrewPolicy(),
                episodes=cfg.eval_episodes,
                seed=seed,
            )
            for seed in seeds
        ]
    )
    model, meta = _train(env, cfg)
    after = _frozen_world_hash()
    reporter_policy: Any = JointReporterPolicy(model)
    results["joint_reporter"] = _pool(
        [
            evaluate_policy(
                env,
                reporter_policy,
                episodes=cfg.eval_episodes,
                seed=seed,
            )
            for seed in seeds
        ]
    )
    results["joint_reporter"]["model"] = meta
    learned = float(results["joint_reporter"]["mean_score"])
    random_score = float(results["random"]["mean_score"])
    greedy = float(results["report_greedy"]["mean_score"])
    union = float(results["union_local_assigned"]["mean_score"])
    gates = {
        "H1_report_teacher": float(
            results["report_greedy"]["success_rate"]
        )
        >= 0.60,
        "H2_learned_gap": learned >= random_score + 10.0,
        "H3_learned_success": float(
            results["joint_reporter"]["success_rate"]
        )
        >= 0.60,
        "H4_beats_report_greedy": learned >= greedy + 10.0,
        "H5_near_union_local": learned >= 0.90 * union,
        "H6_cost_replay": bool(
            meta["rows"] > 0
            and meta["states"] > 0
            and meta["train_seconds"] > 0.0
            and before == after
        ),
    }
    return {
        "experiment": SHARED_REPORTER_EXPERIMENT,
        "task": "factory.power.crew-shared-report.v1",
        "config": {
            "train_episodes": cfg.train_episodes,
            "max_states": cfg.max_states,
            "eval_episodes": cfg.eval_episodes,
            "max_iter": cfg.max_iter,
            "radius": crew.radius,
            "seeds": list(seeds),
        },
        "results": results,
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_shared_reporter_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "shared_reporter_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Centralized joint-report critic",
        "",
        f"- training states: {report['results']['joint_reporter']['model']['states']}",
        f"- training rows: {report['results']['joint_reporter']['model']['rows']}",
        f"- radius: {report['config']['radius']}",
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
    path = out / "shared_reporter_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
