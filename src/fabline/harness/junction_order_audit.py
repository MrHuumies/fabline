"""Build-order baselines for the junction control task.

The world ticks between builds, so source-to-sink order can produce earlier than
reverse or interleaved orders. The audit compares scripted orders and random
valid builds, with an interval-0 parity check against 0131.
"""

from __future__ import annotations

import json
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from fabline.env.junction_control import (
    COMMIT_INDEX,
    JunctionControlConfig,
    JunctionControlEnv,
    build_action_for,
)
from fabline.harness.junction_control_audit import (
    LINEAR_ASSIGNMENT,
    MERGE_ASSIGNMENT,
    SPLIT_ASSIGNMENT,
)
from fabline.worlds.factory import EntityType

JUNCTION_ORDER_EXPERIMENT = "0133"
TASK_ID = "factory.junction.order.v1"

SPLIT_FLOW = [0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
SPLIT_REVERSE = [12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 0]
SPLIT_INTERLEAVE = [0, 2, 3, 8, 4, 5, 9, 6, 7, 10, 11, 12]
LINEAR_FLOW = [0, 2, 3, 4, 5, 6, 7]
MERGE_FLOW = [0, 2, 3, 4, 5, 6, 7, 1]


@dataclass(frozen=True)
class JunctionOrderAuditConfig:
    ticks: int = 500
    build_interval: int = 10
    random_episodes: int = 50
    seed: int = 0

    def __post_init__(self) -> None:
        if self.ticks <= 0:
            raise ValueError("ticks must be positive")
        if not 0 <= self.build_interval < self.ticks:
            raise ValueError("build_interval must be in [0, ticks)")
        if self.random_episodes <= 0:
            raise ValueError("random_episodes must be positive")


def _env(
    config: JunctionOrderAuditConfig,
    *,
    build_interval: int | None = None,
) -> JunctionControlEnv:
    return JunctionControlEnv(
        JunctionControlConfig(
            ticks=config.ticks,
            build_interval=(
                config.build_interval
                if build_interval is None
                else build_interval
            ),
        )
    )


def run_scripted(
    assignment: dict[int, EntityType],
    order: list[int],
    config: JunctionOrderAuditConfig | None = None,
    *,
    build_interval: int | None = None,
) -> tuple[float, dict[str, Any]]:
    config = config or JunctionOrderAuditConfig()
    env = _env(config, build_interval=build_interval)
    env.reset()
    for site_index in order:
        env.step(build_action_for(site_index, assignment[site_index]))
    _, reward, _, info = env.step(COMMIT_INDEX)
    return reward, info


def run_random(
    rng: random.Random,
    config: JunctionOrderAuditConfig | None = None,
) -> float:
    config = config or JunctionOrderAuditConfig()
    env = _env(config)
    env.reset()
    while env.steps < env.config.max_builds and not env.done:
        mask = env.action_mask()
        choices = [
            index
            for index, legal in enumerate(mask)
            if legal and index != COMMIT_INDEX
        ]
        if not choices:
            break
        env.step(rng.choice(choices))
    if env.done:
        return env.reward
    _, reward, _, _ = env.step(COMMIT_INDEX)
    return reward


def run_junction_order_audit(
    config: JunctionOrderAuditConfig | None = None,
) -> dict[str, Any]:
    config = config or JunctionOrderAuditConfig()
    flow_reward, flow_info = run_scripted(
        SPLIT_ASSIGNMENT, SPLIT_FLOW, config
    )
    reverse_reward, reverse_info = run_scripted(
        SPLIT_ASSIGNMENT, SPLIT_REVERSE, config
    )
    interleave_reward, interleave_info = run_scripted(
        SPLIT_ASSIGNMENT, SPLIT_INTERLEAVE, config
    )
    linear_reward, linear_info = run_scripted(
        LINEAR_ASSIGNMENT, LINEAR_FLOW, config
    )
    merge_reward, merge_info = run_scripted(
        MERGE_ASSIGNMENT, MERGE_FLOW, config
    )
    rng = random.Random(config.seed)
    random_rewards = [
        run_random(rng, config) for _ in range(config.random_episodes)
    ]
    default_flow, _ = run_scripted(
        SPLIT_ASSIGNMENT,
        SPLIT_FLOW,
        config,
        build_interval=0,
    )
    default_linear, _ = run_scripted(
        LINEAR_ASSIGNMENT,
        LINEAR_FLOW,
        config,
        build_interval=0,
    )
    repeat_reward, repeat_info = run_scripted(
        SPLIT_ASSIGNMENT, SPLIT_FLOW, config
    )
    deterministic = (
        repeat_reward == flow_reward
        and repeat_info["state_hash"] == flow_info["state_hash"]
    )
    gates = {
        "H1_default_parity": (
            default_flow == 36.0 and default_linear == 26.0
        ),
        "H2_order_effect": flow_reward > reverse_reward,
        "H3_flow_vs_random": (
            flow_reward
            > sum(random_rewards) / len(random_rewards)
        ),
        "H4_random_ceiling_gap": max(random_rewards) < flow_reward,
        "H5_flow_vs_linear": flow_reward > linear_reward,
        "H6_determinism": deterministic,
        "H7_reported": True,
    }
    return {
        "experiment": JUNCTION_ORDER_EXPERIMENT,
        "task": TASK_ID,
        "config": asdict(config),
        "scripted": {
            "split_flow": {"reward": flow_reward, "info": flow_info},
            "split_reverse": {
                "reward": reverse_reward,
                "info": reverse_info,
            },
            "split_interleave": {
                "reward": interleave_reward,
                "info": interleave_info,
            },
            "linear_flow": {
                "reward": linear_reward,
                "info": linear_info,
            },
            "merge_flow": {
                "reward": merge_reward,
                "info": merge_info,
            },
        },
        "default_parity": {
            "split": default_flow,
            "linear": default_linear,
        },
        "random": {
            "episodes": len(random_rewards),
            "mean": sum(random_rewards) / len(random_rewards),
            "max": max(random_rewards),
            "min": min(random_rewards),
            "nonzero": sum(1 for reward in random_rewards if reward > 0),
            "rewards": random_rewards,
        },
        "gates": gates,
        "positive": all(gates.values()),
        "benchmark": "none; build-order control baseline audit",
    }


def write_junction_order_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "junction_order_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Build-order-aware junction control audit",
        "",
        f"- task: `{report['task']}`",
        f"- build interval: {report['config']['build_interval']}",
        f"- random mean/max: {report['random']['mean']:.2f} / "
        f"{report['random']['max']:.0f}",
        "",
        "| policy | reward | blocked | builds |",
        "|---|---:|---:|---:|",
    ]
    for name, item in report["scripted"].items():
        info = item["info"]
        lines.append(
            f"| {name} | {item['reward']} | {info['blocked_ticks']} | "
            f"{info['builds']} |"
        )
    lines.append(
        f"| random mean | {report['random']['mean']:.2f} | — | — |"
    )
    lines.extend(["", "## Gates", "", "| Gate | Result |", "|---|---|"])
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "junction_order_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
