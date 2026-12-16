"""Human drone demonstration replay recording."""

from __future__ import annotations

import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

from fabline.worlds.drone import (
    DroneConfig,
    DroneReplay,
    DroneWorld,
)

DRONE_WAYPOINT_TASK_ID = "world.drone.waypoint.v1"


def record_drone_human_replay(
    seed: int,
    actions: list[tuple[tuple[float, float], ...]]
    | tuple[tuple[tuple[float, float], ...], ...],
    config: DroneConfig,
    *,
    operator: str = "human",
    notes: str = "",
    task: str = DRONE_WAYPOINT_TASK_ID,
) -> tuple[DroneReplay, dict[str, Any]]:
    """Build a DroneReplay and validate its canonical replay hash."""

    if not actions:
        raise ValueError("actions must not be empty")
    action_tuple = tuple(
        tuple(
            (float(pair[0]), float(pair[1]))
            for pair in step
        )
        for step in actions
    )
    world = DroneWorld(config)
    world.reset(seed)
    for step in action_tuple:
        array = np.asarray(step, dtype=np.float64)
        if array.shape != (config.n_drones, 2):
            raise ValueError(
                f"action shape {array.shape} does not match "
                f"({config.n_drones}, 2)"
            )
        world.step(array)
    state_hash = world.state_hash()
    info = world.info()
    metadata: dict[str, Any] = {
        "task": task,
        "source": "human",
        "policy": "manual",
        "operator": operator,
        "notes": notes,
        "world_config": config.as_dict(),
        "state_hash": state_hash,
        "success": bool(info["success"]),
        "score": float(info["score"]),
        "steps": int(info["tick"]),
    }
    replay = DroneReplay(
        seed=seed,
        actions=action_tuple,
        metadata=metadata,
    )
    return replay, metadata


def _replay_summary(
    path: Path, root: Path
) -> dict[str, Any]:
    replay = DroneReplay.from_json(path)
    metadata = replay.metadata
    return {
        "demo_id": path.stem,
        "path": str(path.relative_to(root)),
        "seed": replay.seed,
        "task": metadata.get("task", ""),
        "source": metadata.get("source", ""),
        "policy": metadata.get("policy", ""),
        "operator": metadata.get("operator", ""),
        "actions": len(replay.actions),
        "steps": int(metadata.get("steps", len(replay.actions))),
        "success": bool(metadata.get("success", False)),
        "score": float(metadata.get("score", 0.0)),
        "state_hash": str(metadata.get("state_hash", "")),
    }


def write_drone_replay_dataset(
    out_dir: str | Path,
    replay: DroneReplay,
    *,
    demo_id: str | None = None,
) -> dict[str, Any]:
    """Write one DroneReplay plus manifest and dataset card."""

    root = Path(out_dir)
    replays_dir = root / "replays"
    replays_dir.mkdir(parents=True, exist_ok=True)
    if demo_id is None:
        index = 1
        while True:
            candidate = (
                f"human_{replay.seed:06d}_{index:03d}"
            )
            if not (
                replays_dir / f"{candidate}.json"
            ).exists():
                demo_id = candidate
                break
            index += 1
    if Path(demo_id).name != demo_id:
        raise ValueError("demo_id must be a simple file stem")
    replay_path = replays_dir / f"{demo_id}.json"
    replay.to_json(replay_path)

    summaries = [
        _replay_summary(path, root)
        for path in sorted(replays_dir.glob("*.json"))
    ]
    sources = Counter(
        entry["source"] or "unknown"
        for entry in summaries
    )
    actions = [entry["actions"] for entry in summaries]
    scores = [
        float(entry["score"]) for entry in summaries
    ]
    successes = [
        1.0 if entry["success"] else 0.0
        for entry in summaries
    ]
    manifest: dict[str, Any] = {
        "name": root.name,
        "version": "0.1.0",
        "created_at": datetime.now(UTC).isoformat(),
        "world": "drone",
        "world_version": "0.1.0",
        "replays": len(summaries),
        "transitions": int(sum(actions)),
        "sources": dict(sorted(sources.items())),
        "success_rate": float(np.mean(successes)),
        "mean_score": float(np.mean(scores)),
        "entries": summaries,
    }
    (root / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True)
        + "\n",
        encoding="utf-8",
    )
    card = [
        "# Dataset card — drone human demonstrations",
        "",
        "- **Status:** M4 human-play demonstration dataset",
        f"- **Source:** {dict(sources)}",
        f"- **Count:** {manifest['replays']} replays; "
        f"{manifest['transitions']} action steps",
        f"- **Success rate:** {manifest['success_rate']:.2f}",
        f"- **Mean score:** {manifest['mean_score']:.2f}",
        "",
        "## Format",
        "",
        "Each `replays/<demo_id>.json` is a canonical "
        "`DroneReplay`: seed, per-step joint thrust actions, and "
        "metadata including `world_config`, task id, source, policy, "
        "operator, steps, success, score, and final state hash.",
        "",
        "## Caveats",
        "",
        "- Single-drone keyboard waypoint demos (`fabline drone-play`), "
        "not a benchmark result.",
        "- Task layouts and targets are derived from seed; the replay "
        "stores actions and config, not rendered observations.",
        "- Small human sets are noisy and not frozen data; validate "
        "replays and report budgets before training.",
        "- Use `fabline drone-render --replay <path>` to inspect any "
        "saved replay.",
        "",
    ]
    (root / "dataset_card.md").write_text(
        "\n".join(card), encoding="utf-8"
    )
    return manifest
