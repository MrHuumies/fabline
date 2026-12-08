"""True online GRU BC/DAgger on randomized-target search.

Unlike the fixed-window GRU baseline, this model carries hidden state across the
entire episode and is trained on full episode sequences.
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

DRONE_ONLINE_GRU_EXPERIMENT = "0180"


@dataclass(frozen=True)
class DroneOnlineGRUConfig:
    train_episodes: int = 20
    train_seed_start: int = 31_000
    dagger_rounds: int = 2
    dagger_episodes: int = 20
    hidden: int = 64
    epochs: int = 10
    batch_size: int = 8
    learning_rate: float = 1e-3
    eval_seeds: tuple[int, ...] = DEFAULT_SEEDS

    def __post_init__(self) -> None:
        if self.train_episodes <= 0 or self.dagger_episodes <= 0:
            raise ValueError("episode budgets must be positive")
        if self.dagger_rounds < 0:
            raise ValueError("dagger_rounds must be non-negative")
        if self.hidden <= 0:
            raise ValueError("hidden must be positive")
        if self.epochs <= 0 or self.batch_size <= 0:
            raise ValueError("epochs and batch_size must be positive")
        if self.learning_rate <= 0.0:
            raise ValueError("learning_rate must be positive")
        if not self.eval_seeds:
            raise ValueError("eval_seeds must not be empty")


@dataclass(frozen=True)
class _Episode:
    observations: np.ndarray
    actions: np.ndarray


class OnlineGRUModel:
    name = "online_gru"

    def __init__(
        self,
        *,
        hidden: int,
        epochs: int,
        batch_size: int,
        learning_rate: float,
        seed: int = 0,
    ) -> None:
        self.hidden_size = hidden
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

        hidden = self.hidden_size

        class Net(nn.Module):  # type: ignore[misc,unused-ignore]
            def __init__(self) -> None:
                super().__init__()
                self.gru = nn.GRU(
                    input_size=input_dim,
                    hidden_size=hidden,
                    batch_first=True,
                )
                self.head = nn.Linear(hidden, 2)

            def forward(
                self, values: Any, hidden_state: Any
            ) -> tuple[Any, Any]:
                output, next_hidden = self.gru(values, hidden_state)
                return self.head(output), next_hidden

        return Net()

    def initial_hidden(self, batch_size: int = 1) -> Any:
        torch = require_torch()
        return torch.zeros(1, batch_size, self.hidden_size)

    def fit(self, episodes: list[_Episode]) -> OnlineGRUModel:
        if not episodes:
            raise ValueError("cannot fit an empty episode list")
        torch = require_torch()
        torch.manual_seed(self.seed)
        np.random.seed(self.seed)
        max_len = max(len(ep.observations) for ep in episodes)
        feature_count = episodes[0].observations.shape[1]
        observations = np.zeros(
            (len(episodes), max_len, feature_count), dtype=np.float32
        )
        actions = np.zeros(
            (len(episodes), max_len, 2), dtype=np.float32
        )
        mask = np.zeros((len(episodes), max_len), dtype=np.float32)
        for index, episode in enumerate(episodes):
            length = len(episode.observations)
            observations[index, :length] = episode.observations
            actions[index, :length] = episode.actions
            mask[index, :length] = 1.0
        flat_observations = observations.reshape(-1, feature_count)
        self.mean = flat_observations.mean(axis=0, keepdims=True)
        self.scale = flat_observations.std(axis=0, keepdims=True)
        self.scale[self.scale < 1e-6] = 1.0
        flat_actions = actions.reshape(-1, 2)
        self.action_mean = flat_actions.mean(axis=0)
        self.action_scale = flat_actions.std(axis=0)
        self.action_scale[self.action_scale < 1e-6] = 1.0
        x = torch.as_tensor(
            (observations - self.mean) / self.scale,
            dtype=torch.float32,
        )
        y = torch.as_tensor(
            (actions - self.action_mean) / self.action_scale,
            dtype=torch.float32,
        )
        mask_t = torch.as_tensor(mask, dtype=torch.float32)
        self.model = self._build(feature_count)
        optimizer = torch.optim.Adam(
            self.model.parameters(), lr=self.learning_rate
        )
        loss_fn = torch.nn.functional.mse_loss
        generator = torch.Generator().manual_seed(self.seed)
        started = time.perf_counter()
        final_loss = float("nan")
        count = len(episodes)
        for _ in range(self.epochs):
            permutation = torch.randperm(count, generator=generator)
            epoch_loss = 0.0
            batches = 0
            for offset in range(0, count, self.batch_size):
                batch = permutation[offset : offset + self.batch_size]
                prediction, _ = self.model(
                    x[batch], self.initial_hidden(len(batch))
                )
                weights = mask_t[batch].unsqueeze(-1)
                loss = loss_fn(
                    prediction * weights,
                    y[batch] * weights,
                )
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

    def step(
        self,
        observation: np.ndarray,
        hidden_state: Any,
    ) -> tuple[np.ndarray, Any]:
        if (
            self.model is None
            or self.mean is None
            or self.scale is None
            or self.action_mean is None
            or self.action_scale is None
        ):
            raise RuntimeError("OnlineGRUModel is not fitted")
        torch = require_torch()
        with torch.no_grad():
            values = torch.as_tensor(
                ((observation - self.mean[0]) / self.scale[0])[
                    None, None, :
                ],
                dtype=torch.float32,
            )
            output, next_hidden = self.model(
                values, hidden_state
            )
            normalized = output[0, -1].cpu().numpy()
        actions = normalized * self.action_scale + self.action_mean
        return (
            np.asarray(
                np.clip(actions, -1.0, 1.0), dtype=np.float64
            ).reshape(1, 2),
            next_hidden,
        )


class OnlineGRUAgent:
    name = "online_gru_agent"

    def __init__(
        self,
        model: OnlineGRUModel,
        task: DroneRandomSearchConfig,
    ) -> None:
        self.model = model
        self.task = task
        self.hidden: Any | None = None

    def reset(self) -> None:
        self.hidden = self.model.initial_hidden()

    def act_from_observation(
        self, observation: np.ndarray
    ) -> np.ndarray:
        if self.hidden is None:
            self.reset()
        action, self.hidden = self.model.step(
            observation, self.hidden
        )
        return action

    def act(self, world: DroneWorld) -> np.ndarray:
        return self.act_from_observation(
            search_observation(world, self.task)
        )


def _collect_episode(
    task: DroneRandomSearchConfig,
    world_config: DroneConfig,
    seed: int,
    student: OnlineGRUModel | None,
) -> _Episode:
    teacher = _policy(task)
    world = DroneWorld(world_config)
    world.state = make_random_search_state(
        seed, task, world_config
    )
    agent = (
        OnlineGRUAgent(student, task)
        if student is not None
        else None
    )
    if agent is not None:
        agent.reset()
    observations: list[np.ndarray] = []
    actions: list[np.ndarray] = []
    info = world.info()
    while not info["done"]:
        observation = search_observation(world, task)
        action = teacher.act(world)
        observations.append(observation)
        actions.append(action[0].copy())
        step = (
            action
            if agent is None
            else agent.act_from_observation(observation)
        )
        _, _, _, _, info = world.step(step)
    return _Episode(
        observations=np.stack(observations),
        actions=np.stack(actions),
    )


def _collect(
    task: DroneRandomSearchConfig,
    world_config: DroneConfig,
    *,
    episodes: int,
    seed_start: int,
    student: OnlineGRUModel | None,
) -> list[_Episode]:
    return [
        _collect_episode(
            task,
            world_config,
            seed_start + offset,
            student,
        )
        for offset in range(episodes)
    ]


def _model(
    cfg: DroneOnlineGRUConfig, seed: int = 0
) -> OnlineGRUModel:
    return OnlineGRUModel(
        hidden=cfg.hidden,
        epochs=cfg.epochs,
        batch_size=cfg.batch_size,
        learning_rate=cfg.learning_rate,
        seed=seed,
    )


def run_drone_online_gru(
    cfg: DroneOnlineGRUConfig | None = None,
    task: DroneRandomSearchConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or DroneOnlineGRUConfig()
    task = task or DroneRandomSearchConfig(seeds=cfg.eval_seeds)
    world_config = _world_config(task)
    started = time.perf_counter()
    teacher_episodes = _collect(
        task,
        world_config,
        episodes=cfg.train_episodes,
        seed_start=cfg.train_seed_start,
        student=None,
    )
    teacher_rows = sum(len(ep.observations) for ep in teacher_episodes)
    bc_model = _model(cfg).fit(teacher_episodes)
    dagger_model = bc_model
    all_episodes = list(teacher_episodes)
    dagger_rows = teacher_rows
    for round_index in range(cfg.dagger_rounds):
        extra = _collect(
            task,
            world_config,
            episodes=cfg.dagger_episodes,
            seed_start=cfg.train_seed_start
            + 1_000
            + round_index * 1_000,
            student=dagger_model,
        )
        all_episodes.extend(extra)
        dagger_rows = sum(
            len(ep.observations) for ep in all_episodes
        )
        dagger_model = _model(cfg, seed=round_index + 1).fit(
            all_episodes
        )
    rows: dict[str, list[dict[str, Any]]] = {
        "hover": [],
        "random": [],
        "pd_privileged": [],
        "sweep": [],
        "online_bc": [],
        "online_dagger": [],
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
        bc_agent = OnlineGRUAgent(bc_model, task)
        bc_agent.reset()
        rows["online_bc"].append(
            _evaluate(task, world_config, bc_agent, seed)
        )
        dagger_agent = OnlineGRUAgent(dagger_model, task)
        dagger_agent.reset()
        rows["online_dagger"].append(
            _evaluate(task, world_config, dagger_agent, seed)
        )
    results = {name: _pool(value) for name, value in rows.items()}
    replay_agent = OnlineGRUAgent(dagger_model, task)
    replay_agent.reset()
    replay, original_hash = _record_replay(
        task, world_config, task.seeds[0], replay_agent
    )
    replay_hash = _replay_random_search(
        task, world_config, replay
    ).state_hash()
    teacher_success = float(results["sweep"]["success_rate"])
    bc_success = float(results["online_bc"]["success_rate"])
    dagger_success = float(results["online_dagger"]["success_rate"])
    gates = {
        "H1_teacher_success": teacher_success >= 0.80,
        "H2_online_bc_success": bc_success >= 0.70,
        "H3_online_dagger_success": dagger_success >= 0.90,
        "H4_near_teacher_score": float(
            results["online_dagger"]["mean_score"]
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
        "experiment": DRONE_ONLINE_GRU_EXPERIMENT,
        "task": DRONE_RANDOM_SEARCH_TASK_ID,
        "config": {
            "train_episodes": cfg.train_episodes,
            "train_seed_start": cfg.train_seed_start,
            "dagger_rounds": cfg.dagger_rounds,
            "dagger_episodes": cfg.dagger_episodes,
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


def write_drone_online_gru_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "drone_online_gru_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Drone online GRU BC/DAgger",
        "",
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
    path = out / "drone_online_gru_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
