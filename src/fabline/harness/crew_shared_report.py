"""Baselines for the Phase 2c per-crew one-report channel."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fabline.env.crew_shared_local import (
    LocalViewSharedCrewEnv,
    SharedLocalCrewConfig,
)
from fabline.env.crew_shared_report import (
    SHARED_REPORT_TASK_ID,
    ReportChannelSharedCrewEnv,
    SharedReportCrewConfig,
)
from fabline.harness.crew_shared_local import (
    LocalAssignedPolicy,
    LocalSinglePolicy,
)
from fabline.harness.crew_shared_sequential import (
    AssignedCrewPolicy,
    RandomCrewPolicy,
    _assignment,
    _nearest_target,
    _pool,
    _pursue,
    _slot_actions,
    evaluate_policy,
    validate_seeds,
)
from fabline.harness.edge_recovery import _frozen_world_hash
from fabline.worlds.factory.config import FactoryConfig

SHARED_REPORT_EXPERIMENT = "0163"


class ReportAssignedPolicy:
    name = "report_assigned"

    def act(
        self, env: ReportChannelSharedCrewEnv
    ) -> tuple[int, int, int]:
        known = env.known_targets()
        failed = [index for index in known if env.targets[index].failed]
        if failed:
            assignment = _assignment(env, failed)
        else:
            unknown = [
                index
                for index in range(len(env.targets))
                if index not in env.reports
            ]
            assignment = [None, None, None]
            used: set[int] = set()
            for crew_index in range(3):
                candidates = [
                    index for index in unknown if index not in used
                ] or unknown
                if candidates:
                    target = _nearest_target(
                        env, crew_index, candidates
                    )
                    assignment[crew_index] = target
                    if target is not None:
                        used.add(target)
        actions = [
            4 if target is None else _pursue(env, crew_index, target)
            for crew_index, target in enumerate(assignment)
        ]
        actions = _slot_actions(env, actions)
        joint = actions[0] * 36 + actions[1] * 6 + actions[2]
        if not env.joint_mask()[joint]:
            return 4, 4, 4
        return actions[0], actions[1], actions[2]


class ReportGreedyPolicy:
    name = "report_greedy"

    def act(
        self, env: ReportChannelSharedCrewEnv
    ) -> tuple[int, int, int]:
        known = env.known_targets()
        failed = [index for index in known if env.targets[index].failed]
        unknown = [
            index
            for index in range(len(env.targets))
            if index not in env.reports
        ]
        candidates = failed or unknown
        actions = []
        for crew_index in range(3):
            target = _nearest_target(env, crew_index, candidates)
            actions.append(
                4 if target is None else _pursue(env, crew_index, target)
            )
        actions = _slot_actions(env, actions)
        joint = actions[0] * 36 + actions[1] * 6 + actions[2]
        if not env.joint_mask()[joint]:
            return 4, 4, 4
        return actions[0], actions[1], actions[2]


def run_shared_report(
    config: FactoryConfig,
    crew: SharedReportCrewConfig | None = None,
    *,
    seeds: tuple[int, ...] = (110150, 110151, 110152, 110153, 110154),
    episodes: int = 5,
) -> dict[str, Any]:
    crew = crew or SharedReportCrewConfig()
    before = _frozen_world_hash()
    env = ReportChannelSharedCrewEnv(config, crew)
    validate_seeds(
        env,
        tuple(
            seed + episode
            for seed in seeds
            for episode in range(episodes)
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
                    episodes=episodes,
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
                episodes=episodes,
                seed=seed,
            )
            for seed in seeds
        ]
    )
    # Union-local and full-view comparators.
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
                episodes=episodes,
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
                episodes=episodes,
                seed=seed,
            )
            for seed in seeds
        ]
    )
    report = results["report_greedy"]
    report_score = float(report["mean_score"])
    report_success = float(report["success_rate"])
    single_score = float(results["single_crew"]["mean_score"])
    union_score = float(results["union_local_assigned"]["mean_score"])
    full_score = float(results["full_assigned"]["mean_score"])
    communication_cost = union_score - report_score
    full_gap = full_score - report_score
    gates = {
        "H1_report_coordination": report_score >= single_score + 10.0,
        "H2_report_success": report_success >= 0.60,
        "H3_communication_cost": communication_cost >= 10.0,
        "H4_full_view_gap": full_gap >= 10.0,
        "H5_replay_hash": before == _frozen_world_hash(),
        "H6_cost": bool(
            len(seeds) > 0 and episodes > 0 and crew.radius > 0
        ),
    }
    return {
        "experiment": SHARED_REPORT_EXPERIMENT,
        "task": SHARED_REPORT_TASK_ID,
        "config": {
            "radius": crew.radius,
            "seeds": list(seeds),
            "episodes": episodes,
            "repair_slots": crew.repair_slots,
        },
        "results": results,
        "communication_cost": communication_cost,
        "full_gap": full_gap,
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_shared_report_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "shared_report_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Per-crew report channel",
        "",
        f"- radius: {report['config']['radius']}",
        f"- communication cost: {report['communication_cost']:.1f}",
        f"- full-view gap: {report['full_gap']:.1f}",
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
    path = out / "shared_report_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
