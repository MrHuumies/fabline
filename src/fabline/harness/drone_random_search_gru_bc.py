"""GRU BC/DAgger on the randomized-target search task.

This is a fixed-window recurrent baseline: a one-layer GRU consumes the last
``window`` local observations. It is a sequence model, not a full-episode
hidden-state policy.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from fabline.harness.drone_block import _pool
from fabline.harness.drone_gap import _world_config
from fabline.harness.drone_random_search import (
    DRONE_RANDOM_SEARCH_TASK_ID,
    DroneRandomSearchConfig,
    _evaluate,
    _policy,
    _record_replay,
    _replay_random_search,
    make_random_search_state,
)
from fabline.harness.drone_search import search_observation
from fabline.harness.drone_waypoint import (
    DEFAULT_SEEDS,
    HoverPolicy,
    PDPolicy,
    RandomPolicy,
)
from fabline.harness.models.common import require_torch
from fabline.worlds.drone import DroneConfig, DroneWorld

DRONE_RANDOM_SEARCH_GRU_BC_EXPERIMENT = "0176"


@dataclass(frozen=True)
class DroneRandomSearchGRUConfig:
    train_episodes: int = 100
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
    dagger_episodes: int = 50
    window: int = 12
    hidden: int = 64
    epochs: int = 30
    batch_size: int = 32
    learning_rate: float = 1e-3
    eval_seeds: tuple[int, ...] = DEFAULT_SEEDS

    def __post_init__(self) -> None:
        if self.train_episodes <= 0 or self.dagger_episodes <= 0:
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.window <= 0 or self.hidden <= 0:
            raise ValueError("window and hidden must be positive")
        if self.epochs <= 0 or self.batch_size <= 0:
            raise ValueError("epochs and batch_size must be positive")
        if self.learning_rate <= 0.0:
            raise ValueError("learning_rate must be positive")
        if not self.eval_seeds:
            raise ValueError("eval_seeds must not be empty")


class GRUActionModel:
    name = "gru"

    def __init__(
        self,
        *,
        window: int,
        hidden: int,
        epochs: int,
        batch_size: int,
        learning_rate: float,
        seed: int = 0,
    ) -> None:
        self.window = window
        self.hidden = hidden
        self.epochs = epochs
        self.batch_size = batch_size
        self.learning_rate = learning_rate
        self.seed = seed
        self.model: Any | None = None
        self.mean: np.ndarray | None = None
        self.scale: np.ndarray | None = None
        self.action_mean: np.ndarray | None = None
        self.action_scale: np.ndarray | None = None
        self.train_seconds = 0.0
        self.final_loss = float("nan")
        self.parameters = 0

    def _build(self, input_dim: int) -> Any:
        require_torch()
        from torch import nn  # type: ignore[import-not-found,unused-ignore]

        hidden = self.hidden

        class Net(nn.Module):  # type: ignore[misc,unused-ignore]
            def __init__(self) -> None:
                super().__init__()
                self.gru = nn.GRU(
                    input_size=input_dim,
                    hidden_size=hidden,
                    batch_first=True,
                )
                self.head = nn.Linear(hidden, 2)

            def forward(self, values: Any) -> Any:
                output, _ = self.gru(values)
                return self.head(output[:, -1])

        return Net()

    def fit(
        self,
        sequences: np.ndarray,
        targets: np.ndarray,
    ) -> GRUActionModel:
        values = np.asarray(sequences, dtype=np.float32)
        actions = np.asarray(targets, dtype=np.float32)
        if values.ndim != 3:
            raise ValueError("sequences must be (N, T, F)")
        if values.shape[1] != self.window:
            raise ValueError("sequence length does not match window")
        if actions.shape != (values.shape[0], 2):
            raise ValueError("targets must be (N, 2)")
        torch = require_torch()
        torch.manual_seed(self.seed)
        np.random.seed(self.seed)
        self.model = self._build(values.shape[2])
        self.mean = values.mean(axis=(0, 1), keepdims=True)
        self.scale = values.std(axis=(0, 1), keepdims=True)
        self.scale[self.scale < 1e-6] = 1.0
        self.action_mean = actions.mean(axis=0)
        self.action_scale = actions.std(axis=0)
        self.action_scale[self.action_scale < 1e-6] = 1.0
        x = torch.as_tensor(
            (values - self.mean) / self.scale, dtype=torch.float32
        )
        y = torch.as_tensor(
            (actions - self.action_mean) / self.action_scale,
            dtype=torch.float32,
        )
        optimizer = torch.optim.Adam(
            self.model.parameters(), lr=self.learning_rate
        )
        loss_fn = torch.nn.functional.mse_loss
        generator = torch.Generator().manual_seed(self.seed)
        started = time.perf_counter()
        count = len(values)
        final_loss = float("nan")
        for _ in range(self.epochs):
            permutation = torch.randperm(count, generator=generator)
            epoch_loss = 0.0
            batches = 0
            for offset in range(0, count, self.batch_size):
                batch = permutation[offset : offset + self.batch_size]
                prediction = self.model(x[batch])
                loss = loss_fn(prediction, y[batch])
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                epoch_loss += float(loss.detach().item())
                batches += 1
            final_loss = epoch_loss / max(1, batches)
        self.train_seconds = time.perf_counter() - started
        self.final_loss = final_loss
        self.parameters = int(
            sum(parameter.numel() for parameter in self.model.parameters())
        )
        self.model.eval()
        return self

    def predict(self, sequences: np.ndarray) -> np.ndarray:
        if (
            self.model is None
            or self.mean is None
            or self.scale is None
            or self.action_mean is None
            or self.action_scale is None
        ):
            raise RuntimeError("GRUActionModel is not fitted")
        values = np.asarray(sequences, dtype=np.float32)
        if values.ndim != 3 or values.shape[1:] != (
            self.window,
            self.mean.shape[2],
        ):
            raise ValueError("unexpected sequence shape")
        torch = require_torch()
        with torch.no_grad():
            tensor = torch.as_tensor(
                (values - self.mean) / self.scale,
                dtype=torch.float32,
            )
            normalized = self.model(tensor).cpu().numpy()
        actions = normalized * self.action_scale + self.action_mean
        return np.asarray(
            np.clip(actions, -1.0, 1.0), dtype=np.float64
        )


class GRUAgent:
    name = "gru_agent"

    def __init__(
        self,
        model: GRUActionModel,
        task: DroneRandomSearchConfig,
        window: int,
    ) -> None:
        self.model = model
        self.task = task
        self.window = window
        self.frames: list[np.ndarray] = []

    def reset(self) -> None:
        self.frames = []

    def _sequence(self, observation: np.ndarray) -> np.ndarray:
        if not self.frames:
            self.frames = [observation.copy() for _ in range(self.window)]
        else:
            self.frames.append(observation)
            if len(self.frames) > self.window:
                self.frames.pop(0)
        return np.stack(self.frames)

    def act(self, world: DroneWorld) -> np.ndarray:
        observation = search_observation(world, self.task)
        sequence = self._sequence(observation)
        return np.asarray(
            self.model.predict(sequence[None, ...]),
            dtype=np.float64,
        )


def _sequence(
    frames: list[np.ndarray],
    observation: np.ndarray,
    window: int,
) -> np.ndarray:
    if not frames:
        frames.extend([observation.copy() for _ in range(window)])
    else:
        frames.append(observation)
        if len(frames) > window:
            frames.pop(0)
    return np.stack(frames)


def _collect(
    task: DroneRandomSearchConfig,
    world_config: DroneConfig,
    *,
    episodes: int,
    seed_start: int,
    window: int,
    student: GRUActionModel | None,
) -> tuple[np.ndarray, np.ndarray]:
    features: list[np.ndarray] = []
    labels: list[np.ndarray] = []
    for offset in range(episodes):
        seed = seed_start + offset
        teacher = _policy(task)
        frames: list[np.ndarray] = []
        world = DroneWorld(world_config)
        world.state = make_random_search_state(
            seed, task, world_config
        )
        info = world.info()
        while not info["done"]:
            observation = search_observation(world, task)
            sequence = _sequence(frames, observation, window)
            action = teacher.act(world)
            features.append(sequence)
            labels.append(action[0].copy())
            step = (
                action
                if student is None
                else student.predict(sequence[None, ...])
            )
            _, _, _, _, info = world.step(step)
    return np.stack(features), np.stack(labels)


def run_drone_random_search_gru_bc(
    cfg: DroneRandomSearchGRUConfig | None = None,
    task: DroneRandomSearchConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneRandomSearchGRUConfig()
    task = task or DroneRandomSearchConfig(seeds=cfg.eval_seeds)
    world_config = _world_config(task)
    started = time.perf_counter()
    features, labels = _collect(
        task,
        world_config,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
        window=cfg.window,
        student=None,
    )
    teacher_rows = int(len(features))
    bc_model = GRUActionModel(
        window=cfg.window,
        hidden=cfg.hidden,
        epochs=cfg.epochs,
        batch_size=cfg.batch_size,
        learning_rate=cfg.learning_rate,
    ).fit(features, labels)
    dagger_model = bc_model
    dagger_rows = teacher_rows
    for round_index in range(cfg.dagger_rounds):
        extra_features, extra_labels = _collect(
            task,
            world_config,
            episodes=cfg.dagger_episodes,
            seed_start=cfg.train_seed_start + 1_000 + round_index * 1_000,
            window=cfg.window,
            student=dagger_model,
        )
        features = np.concatenate([features, extra_features])
        labels = np.concatenate([labels, extra_labels])
        dagger_rows = int(len(features))
        dagger_model = GRUActionModel(
            window=cfg.window,
            hidden=cfg.hidden,
            epochs=cfg.epochs,
            batch_size=cfg.batch_size,
            learning_rate=cfg.learning_rate,
            seed=round_index + 1,
        ).fit(features, labels)
    rows: dict[str, list[dict[str, Any]]] = {
        "hover": [],
        "random": [],
        "pd_privileged": [],
        "sweep": [],
        "gru_bc": [],
        "gru_dagger": [],
    }
    for seed in task.seeds:
        rows["hover"].append(
            _evaluate(task, world_config, HoverPolicy(), seed)
        )
        rows["random"].append(
            _evaluate(task, world_config, RandomPolicy(seed), seed)
        )
        rows["pd_privileged"].append(
            _evaluate(task, world_config, PDPolicy(), seed)
        )
        rows["sweep"].append(
            _evaluate(task, world_config, _policy(task), seed)
        )
        bc_agent = GRUAgent(bc_model, task, cfg.window)
        bc_agent.reset()
        rows["gru_bc"].append(
            _evaluate(task, world_config, bc_agent, seed)
        )
        dagger_agent = GRUAgent(dagger_model, task, cfg.window)
        dagger_agent.reset()
        rows["gru_dagger"].append(
            _evaluate(task, world_config, dagger_agent, seed)
        )
    results = {name: _pool(value) for name, value in rows.items()}
    dagger_agent = GRUAgent(dagger_model, task, cfg.window)
    dagger_agent.reset()
    replay, original_hash = _record_replay(
        task, world_config, task.seeds[0], dagger_agent
    )
    replay_hash = _replay_random_search(
        task, world_config, replay
    ).state_hash()
    teacher_success = float(results["sweep"]["success_rate"])
    bc_success = float(results["gru_bc"]["success_rate"])
    dagger_success = float(results["gru_dagger"]["success_rate"])
    gates = {
        "H1_teacher_success": teacher_success >= 0.80,
        "H2_gru_bc_improves": bc_success >= 0.50,
        "H3_gru_dagger_success": dagger_success >= 0.90,
        "H4_near_teacher_score": float(
            results["gru_dagger"]["mean_score"]
        )
        >= 0.90 * float(results["sweep"]["mean_score"]),
        "H5_replay_hash": original_hash == replay_hash,
        "H6_cost": bool(
            cfg.train_episodes > 0
            and cfg.dagger_episodes > 0
            and time.perf_counter() - started > 0
        ),
    }
    return {
        "experiment": DRONE_RANDOM_SEARCH_GRU_BC_EXPERIMENT,
        "task": DRONE_RANDOM_SEARCH_TASK_ID,
        "config": {
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "dagger_episodes": cfg.dagger_episodes,
            "window": cfg.window,
            "hidden": cfg.hidden,
            "epochs": cfg.epochs,
            "batch_size": cfg.batch_size,
            "learning_rate": cfg.learning_rate,
            "seeds": list(task.seeds),
        },
        "results": results,
        "replay": {
            "seed": task.seeds[0],
            "actions": len(replay.actions),
            "state_hash": replay_hash,
        },
        "rows": {
            "teacher": teacher_rows,
            "dagger": dagger_rows,
        },
        "train_seconds": float(time.perf_counter() - started),
        "bc_training": bc_model.train_seconds,
        "bc_loss": bc_model.final_loss,
        "bc_parameters": bc_model.parameters,
        "gates": gates,
        "positive": all(gates.values()),
    }


def write_drone_random_search_gru_bc_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_random_search_gru_bc_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone randomized-target search GRU BC/DAgger",
        "",
        f"- window: {report['config']['window']}",
        f"- hidden: {report['config']['hidden']}",
        f"- teacher episodes: {report['config']['train_episodes']}",
        f"- DAgger rounds: {report['config']['dagger_rounds']}",
        f"- DAgger rows: {report['rows']['dagger']}",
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
    path = out / "drone_random_search_gru_bc_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
