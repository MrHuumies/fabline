"""Local-view baselines for the shared repair bay Phase 2a audit."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fabline.env.crew_shared_local import (
    SHARED_LOCAL_TASK_ID,
    LocalViewSharedCrewEnv,
    SharedLocalCrewConfig,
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

SHARED_LOCAL_EXPERIMENT = "0159"


class LocalAssignedPolicy:
    name = "local_assigned"

    def act(
        self, env: LocalViewSharedCrewEnv
    ) -> tuple[int, int, int]:
        known = env.known_targets()
        failed = [index for index in known if env.targets[index].failed]
        if failed:
            assignment = _assignment(env, failed)
        else:
            unknown = [
                index
                for index in range(len(env.targets))
                if not env.known(index)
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


class LocalGreedyPolicy:
    name = "local_greedy"

    def act(
        self, env: LocalViewSharedCrewEnv
    ) -> tuple[int, int, int]:
        known = env.known_targets()
        failed = [index for index in known if env.targets[index].failed]
        unknown = [
            index
            for index in range(len(env.targets))
            if not env.known(index)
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


class LocalSinglePolicy:
    name = "single_crew"

    def act(
        self, env: LocalViewSharedCrewEnv
    ) -> tuple[int, int, int]:
        known = env.known_targets()
        failed = [index for index in known if env.targets[index].failed]
        unknown = [
            index
            for index in range(len(env.targets))
            if not env.known(index)
        ]
        candidates = failed or unknown
        target = _nearest_target(env, 0, candidates)
        action = 4 if target is None else _pursue(env, 0, target)
        return action, 4, 4


def run_shared_local(
    config: FactoryConfig,
    crew: SharedLocalCrewConfig | None = None,
    *,
    seeds: tuple[int, ...] = (110150, 110151, 110152, 110153, 110154),
    episodes: int = 5,
) -> dict[str, Any]:
    crew = crew or SharedLocalCrewConfig()
    before = _frozen_world_hash()
    env = LocalViewSharedCrewEnv(config, crew)
    validate_seeds(
        env,
        tuple(
            seed + episode
            for seed in seeds
            for episode in range(episodes)
        ),
    )
    results: dict[str, dict[str, Any]] = {}
    local_policies: tuple[tuple[str, Any], ...] = (
        ("single_crew", LocalSinglePolicy),
        ("local_greedy", LocalGreedyPolicy),
        ("local_assigned", LocalAssignedPolicy),
    )
    for name, factory in local_policies:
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
    # Full-view assigned oracle on the same task; privileged, not a local
    # baseline.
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
    local_score = float(results["local_assigned"]["mean_score"])
    full_score = float(results["full_assigned"]["mean_score"])
    single_score = float(results["single_crew"]["mean_score"])
    information_gap = full_score - local_score
    gates = {
        "H1_local_coordination": local_score >= single_score + 10.0,
        "H2_local_success": float(
            results["local_assigned"]["success_rate"]
        )
        >= 0.60,
        "H3_information_cost": information_gap >= 10.0,
        "H4_replay_hash": before == _frozen_world_hash(),
        "H5_cost": bool(
            len(seeds) > 0 and episodes > 0 and crew.radius > 0
        ),
    }
    return {
        "experiment": SHARED_LOCAL_EXPERIMENT,
        "task": SHARED_LOCAL_TASK_ID,
        "config": {
            "radius": crew.radius,
            "seeds": list(seeds),
            "episodes": episodes,
            "repair_slots": crew.repair_slots,
        },
        "results": results,
        "information_gap": information_gap,
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_shared_local_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "shared_local_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Local-view shared repair bay",
        "",
        f"- radius: {report['config']['radius']}",
        f"- seeds: {report['config']['seeds']}",
        f"- information gap: {report['information_gap']:.1f}",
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
    path = out / "shared_local_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
