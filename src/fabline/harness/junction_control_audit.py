"""Scripted and random baselines for the free-form junction control task."""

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
from fabline.worlds.factory import EntityType

JUNCTION_CONTROL_EXPERIMENT = "0131"

SPLIT_ASSIGNMENT: dict[int, EntityType] = {
    0: EntityType.MINER,
    2: EntityType.BELT,
    3: EntityType.SPLITTER,
    4: EntityType.BELT,
    5: EntityType.FURNACE,
    6: EntityType.BELT,
    7: EntityType.MERGER,
    8: EntityType.BELT,
    9: EntityType.FURNACE,
    10: EntityType.BELT,
    11: EntityType.BELT,
    12: EntityType.BELT,
}
LINEAR_ASSIGNMENT: dict[int, EntityType] = {
    0: EntityType.MINER,
    2: EntityType.BELT,
    3: EntityType.FURNACE,
    4: EntityType.BELT,
    5: EntityType.BELT,
    6: EntityType.BELT,
    7: EntityType.BELT,
}
MERGE_ASSIGNMENT: dict[int, EntityType] = {
    0: EntityType.MINER,
    2: EntityType.BELT,
    3: EntityType.BELT,
    4: EntityType.BELT,
    5: EntityType.BELT,
    6: EntityType.MERGER,
    7: EntityType.FURNACE,
    1: EntityType.MINER,
}


@dataclass(frozen=True)
class JunctionControlAuditConfig:
    ticks: int = 500
    random_episodes: int = 50
    seed: int = 0

    def __post_init__(self) -> None:
        if self.ticks <= 0:
            raise ValueError("ticks must be positive")
        if self.random_episodes <= 0:
            raise ValueError("random_episodes must be positive")


def _env_config(config: JunctionControlAuditConfig) -> JunctionControlConfig:
    return JunctionControlConfig(ticks=config.ticks)


def run_scripted(
    assignment: dict[int, EntityType],
    order: list[int],
    config: JunctionControlAuditConfig | None = None,
) -> tuple[float, dict[str, Any]]:
    config = config or JunctionControlAuditConfig()
    env = JunctionControlEnv(_env_config(config))
    env.reset()
    for site_index in order:
        env.step(build_action_for(site_index, assignment[site_index]))
    _, reward, _, info = env.step(COMMIT_INDEX)
    return reward, info


def run_random(
    rng: random.Random,
    config: JunctionControlAuditConfig | None = None,
) -> float:
    config = config or JunctionControlAuditConfig()
    env = JunctionControlEnv(_env_config(config))
    env.reset()
    while env.steps < env.config.max_builds:
        mask = env.action_mask()
        choices = [
            index
            for index, legal in enumerate(mask)
            if legal and index != COMMIT_INDEX
        ]
        if not choices:
            break
        env.step(rng.choice(choices))
    _, reward, _, _ = env.step(COMMIT_INDEX)
    return reward


def run_junction_control_audit(
    config: JunctionControlAuditConfig | None = None,
) -> dict[str, Any]:
    config = config or JunctionControlAuditConfig()
    split_reward, split_info = run_scripted(
        SPLIT_ASSIGNMENT,
        [0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
        config,
    )
    linear_reward, linear_info = run_scripted(
        LINEAR_ASSIGNMENT,
        [0, 2, 3, 4, 5, 6, 7],
        config,
    )
    merge_reward, merge_info = run_scripted(
        MERGE_ASSIGNMENT,
        [0, 2, 3, 4, 5, 6, 7, 1],
        config,
    )
    rng = random.Random(config.seed)
    random_rewards = [
        run_random(rng, config) for _ in range(config.random_episodes)
    ]
    split_repeat = run_scripted(
        SPLIT_ASSIGNMENT,
        [0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
        config,
    )
    deterministic = (
        split_repeat[0] == split_reward
        and split_repeat[1]["state_hash"] == split_info["state_hash"]
    )
    env = JunctionControlEnv(_env_config(config))
    obs = env.reset()
    mask = env.action_mask()
    gates = {
        "H1_env_valid": (obs.shape == (39,) and mask.shape == (25,)),
        "H2_split_ceiling": split_reward == 36.0,
        "H3_linear_baseline": linear_reward == 26.0,
        "H4_random_gap": (
            sum(random_rewards) / len(random_rewards) < linear_reward
        ),
        "H5_split_wins": (
            split_reward > linear_reward and split_reward > merge_reward
        ),
        "H6_determinism": deterministic,
        "H7_reported": True,
    }
    return {
        "experiment": JUNCTION_CONTROL_EXPERIMENT,
        "task": "factory.junction.control.v1",
        "config": asdict(config),
        "scripted": {
            "split_merge": {
                "reward": split_reward,
                "info": split_info,
            },
            "linear": {
                "reward": linear_reward,
                "info": linear_info,
            },
            "merge_miners": {
                "reward": merge_reward,
                "info": merge_info,
            },
        },
        "random": {
            "episodes": len(random_rewards),
            "mean_reward": sum(random_rewards) / len(random_rewards),
            "min_reward": min(random_rewards),
            "max_reward": max(random_rewards),
            "nonzero": sum(1 for reward in random_rewards if reward > 0),
            "rewards": random_rewards,
        },
        "gates": gates,
        "positive": all(gates.values()),
        "benchmark": "none; control environment baseline audit",
    }


def write_junction_control_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "junction_control_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Free-form junction control baseline audit",
        "",
        f"- task: `{report['task']}`",
        f"- ticks: {report['config']['ticks']}",
        f"- random episodes: {report['random']['episodes']}",
        "",
        "| policy | reward | blocked ticks | builds |",
        "|---|---:|---:|---:|",
    ]
    for name, item in report["scripted"].items():
        info = item["info"]
        lines.append(
            f"| {name} | {item['reward']} | {info['blocked_ticks']} | "
            f"{info['builds']} |"
        )
    lines.append(
        f"| random (mean) | {report['random']['mean_reward']:.2f} | — | — |"
    )
    lines.extend(["", "## Gates", "", "| Gate | Result |", "|---|---|"])
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "junction_control_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
