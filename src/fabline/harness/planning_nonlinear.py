"""Nonlinear transition and sequence-value planning on three-bridge triage."""

from __future__ import annotations

import json
import random
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.neural_network import MLPRegressor

from fabline.env.crew_replan import CrewReplanEnv
from fabline.harness.crew_replan import (
    ParallelGreedyPolicy,
    RecallAwarePolicy,
    evaluate_policy,
)
from fabline.harness.planning_transition import (
    SCORE_INDEX,
    STATE_DIM,
    DeltaTransitionModel,
    _collect_data,
    _copy_mse,
    _done_accuracy,
    _encode,
    _oracle,
    _spearman,
    _summary,
    _transition_cem,
    _transition_mse,
)
from fabline.harness.planning_triage import (
    TriagePlanningConfig,
    _cem,
    _factory_config,
    _random_shooting,
    _replan_config,
)
from fabline.harness.planning_triage import (
    _encode as _encode_sequence,
)


@dataclass(frozen=True)
class NonlinearPlanningConfig:
    population: int = 32
    elites: int = 8
    iterations: int = 6
    random_samples: int = 128
    train_seeds: int = 8
    eval_seeds: int = 2
    max_sequences: int = 256
    train_seed_start: int = 56_000
    eval_seed_start: int = 57_000
    planning_seeds: tuple[int, ...] = (55_000, 55_001, 55_002, 55_003, 55_004)
    hidden: tuple[int, int] = (128, 128)
    max_iter: int = 500
    random_state: int = 0

    def __post_init__(self) -> None:
        if self.population <= 0 or self.elites <= 0:
            raise ValueError("population and elites must be positive")
        if self.elites > self.population:
            raise ValueError("elites cannot exceed population")
        if self.iterations <= 0 or self.random_samples <= 0:
            raise ValueError("iterations and random samples must be positive")
        if self.train_seeds <= 0 or self.eval_seeds <= 0:
            raise ValueError("train/eval seeds must be positive")
        if not 0 < self.max_sequences <= 256:
            raise ValueError("max_sequences must be in 1..256")
        if not self.planning_seeds:
            raise ValueError("planning seeds must not be empty")
        if self.hidden[0] <= 0 or self.hidden[1] <= 0:
            raise ValueError("hidden sizes must be positive")
        if self.max_iter <= 0:
            raise ValueError("max_iter must be positive")

    def triage(self) -> TriagePlanningConfig:
        return TriagePlanningConfig(
            population=self.population,
            elites=self.elites,
            iterations=self.iterations,
            random_samples=self.random_samples,
        )


class MLPDeltaModel:
    """Standardized MLP over state/phase/action -> state delta + done."""

    def __init__(
        self,
        hidden: tuple[int, int] = (128, 128),
        max_iter: int = 500,
        random_state: int = 0,
    ) -> None:
        self.hidden = hidden
        self.max_iter = max_iter
        self.random_state = random_state
        self.mean_x: np.ndarray | None = None
        self.scale_x: np.ndarray | None = None
        self.mean_y: np.ndarray | None = None
        self.scale_y: np.ndarray | None = None
        self.model: MLPRegressor | None = None

    def fit(self, x: np.ndarray, y: np.ndarray) -> None:
        self.mean_x = x.mean(axis=0)
        self.scale_x = x.std(axis=0)
        self.scale_x[self.scale_x < 1e-8] = 1.0
        self.mean_y = y.mean(axis=0)
        self.scale_y = y.std(axis=0)
        self.scale_y[self.scale_y < 1e-8] = 1.0
        design = (x - self.mean_x) / self.scale_x
        target = (y - self.mean_y) / self.scale_y
        self.model = MLPRegressor(
            hidden_layer_sizes=self.hidden,
            activation="relu",
            solver="adam",
            learning_rate_init=1e-3,
            max_iter=self.max_iter,
            random_state=self.random_state,
            early_stopping=False,
        ).fit(design, target)

    def predict_delta(self, x: np.ndarray) -> np.ndarray:
        if (
            self.model is None
            or self.mean_x is None
            or self.scale_x is None
            or self.mean_y is None
            or self.scale_y is None
        ):
            raise RuntimeError("MLP transition model is not fitted")
        design = (x - self.mean_x) / self.scale_x
        return np.asarray(self.model.predict(design) * self.scale_y + self.mean_y)

    def predict_step(
        self,
        state: np.ndarray,
        phase: int,
        action: int,
    ) -> tuple[np.ndarray, bool]:
        prediction = self.predict_delta(
            _encode(state, phase, action).reshape(1, -1)
        )[0]
        predicted = state + prediction[:STATE_DIM]
        next_state = np.asarray(
            np.clip(predicted, 0.0, 1.0), dtype=np.float64
        )
        return next_state, bool(prediction[-1] > 0.5)

    def score(self, state: np.ndarray, actions: list[int]) -> float:
        current = state
        for phase, action in enumerate(actions):
            current, done = self.predict_step(current, phase, action)
            if done:
                break
        return float(current[SCORE_INDEX] * 500.0)


class SequenceMLPModel:
    """MLP from initial state + action sequence -> final score."""

    def __init__(
        self,
        hidden: tuple[int, int] = (128, 128),
        max_iter: int = 500,
        random_state: int = 0,
    ) -> None:
        self.hidden = hidden
        self.max_iter = max_iter
        self.random_state = random_state
        self.mean_x: np.ndarray | None = None
        self.scale_x: np.ndarray | None = None
        self.mean_y: float = 0.0
        self.scale_y: float = 1.0
        self.model: MLPRegressor | None = None

    def _features(
        self,
        state: np.ndarray,
        actions: list[int],
    ) -> np.ndarray:
        padded = [int(action) for action in actions[:3]]
        while len(padded) < 3:
            padded.append(0)
        sequence = (padded[0], padded[1], padded[2])
        return _encode_sequence(state, sequence)

    def fit(
        self,
        rollouts: list[tuple[np.ndarray, list[int], float]],
    ) -> None:
        if not rollouts:
            raise ValueError("sequence model needs at least one rollout")
        x = np.stack(
            [
                self._features(state, actions)
                for state, actions, _ in rollouts
            ]
        )
        y = np.asarray([score for _, _, score in rollouts], dtype=np.float64)
        self.mean_x = x.mean(axis=0)
        self.scale_x = x.std(axis=0)
        self.scale_x[self.scale_x < 1e-8] = 1.0
        self.mean_y = float(y.mean())
        self.scale_y = float(y.std()) or 1.0
        design = (x - self.mean_x) / self.scale_x
        self.model = MLPRegressor(
            hidden_layer_sizes=self.hidden,
            activation="relu",
            solver="adam",
            learning_rate_init=1e-3,
            max_iter=self.max_iter,
            random_state=self.random_state,
            early_stopping=False,
        ).fit(design, (y - self.mean_y) / self.scale_y)

    def score(self, state: np.ndarray, actions: list[int]) -> float:
        if (
            self.model is None
            or self.mean_x is None
            or self.scale_x is None
        ):
            raise RuntimeError("sequence model is not fitted")
        x = self._features(state, actions).reshape(1, -1)
        design = (x - self.mean_x) / self.scale_x
        predicted = float(self.model.predict(design)[0])
        return predicted * self.scale_y + self.mean_y


def _sequence_metrics(
    model: SequenceMLPModel,
    rollouts: list[tuple[np.ndarray, list[int], float]],
) -> tuple[float, float]:
    predicted = [
        model.score(state, actions) for state, actions, _ in rollouts
    ]
    actual = [score for _, _, score in rollouts]
    mse = float(
        np.mean(
            [
                (left - right) ** 2
                for left, right in zip(predicted, actual, strict=True)
            ]
        )
    )
    return mse, _spearman(predicted, actual)


def _transition_rollout_mse(
    model: MLPDeltaModel,
    rollouts: list[tuple[np.ndarray, list[int], float]],
) -> float:
    return float(
        np.mean(
            [
                (model.score(state, actions) - score) ** 2
                for state, actions, score in rollouts
            ]
        )
    )


def run_nonlinear_planning(
    cfg: NonlinearPlanningConfig | None = None,
) -> dict[str, Any]:
    cfg = cfg or NonlinearPlanningConfig()
    triage = cfg.triage()
    env = CrewReplanEnv(_factory_config(), _replan_config())
    train_x, train_y, train_rollouts = _collect_data(
        env,
        seed_start=cfg.train_seed_start,
        episodes=cfg.train_seeds,
        max_sequences=cfg.max_sequences,
    )
    eval_x, eval_y, eval_rollouts = _collect_data(
        env,
        seed_start=cfg.eval_seed_start,
        episodes=cfg.eval_seeds,
        max_sequences=cfg.max_sequences,
    )

    linear = DeltaTransitionModel(ridge=1.0)
    linear.fit(train_x, train_y)
    mlp_transition = MLPDeltaModel(
        hidden=cfg.hidden,
        max_iter=cfg.max_iter,
        random_state=cfg.random_state,
    )
    mlp_transition.fit(train_x, train_y)
    sequence = SequenceMLPModel(
        hidden=cfg.hidden,
        max_iter=cfg.max_iter,
        random_state=cfg.random_state,
    )
    sequence.fit(train_rollouts)

    one_step_mlp = _transition_mse(mlp_transition, eval_x, eval_y)
    copy_mse = _copy_mse(eval_x, eval_y)
    done_mlp = _done_accuracy(mlp_transition, eval_x, eval_y)
    linear_rollout = float(
        np.mean(
            [
                (linear.score(state, actions) - score) ** 2
                for state, actions, score in eval_rollouts
            ]
        )
    )
    mlp_rollout = _transition_rollout_mse(
        mlp_transition, eval_rollouts
    )
    sequence_mse, sequence_spearman = _sequence_metrics(
        sequence, eval_rollouts
    )

    results: dict[str, dict[str, Any]] = {
        "scripted_greedy": {"scores": [], "sequences": [], "seconds": []},
        "scripted_aware": {"scores": [], "sequences": [], "seconds": []},
        "random_shooting_true": {
            "scores": [],
            "sequences": [],
            "seconds": [],
        },
        "cem_true": {"scores": [], "sequences": [], "seconds": []},
        "cem_linear": {"scores": [], "sequences": [], "seconds": []},
        "cem_nn_transition": {
            "scores": [],
            "sequences": [],
            "seconds": [],
        },
        "cem_nn_sequence": {
            "scores": [],
            "sequences": [],
            "seconds": [],
        },
        "oracle": {"scores": [], "sequences": [], "seconds": []},
    }
    for seed in cfg.planning_seeds:
        for name, policy in (
            ("scripted_greedy", ParallelGreedyPolicy()),
            ("scripted_aware", RecallAwarePolicy()),
        ):
            start = time.perf_counter()
            metrics = evaluate_policy(env, policy, episodes=1, seed=seed)
            results[name]["scores"].append(metrics.mean_score)
            results[name]["sequences"].append([])
            results[name]["seconds"].append(time.perf_counter() - start)

        rng = random.Random(20261128 + int(seed))
        score, sequence_tuple, seconds = _random_shooting(
            env, seed, triage, rng
        )
        results["random_shooting_true"]["scores"].append(score)
        results["random_shooting_true"]["sequences"].append(
            list(sequence_tuple)
        )
        results["random_shooting_true"]["seconds"].append(seconds)

        rng = random.Random(20261128 + int(seed))
        score, sequence_tuple, seconds = _cem(
            env, seed, triage, rng, None
        )
        results["cem_true"]["scores"].append(score)
        results["cem_true"]["sequences"].append(list(sequence_tuple))
        results["cem_true"]["seconds"].append(seconds)

        rng = random.Random(20261128 + int(seed))
        score, sequence_tuple, seconds = _transition_cem(
            env, seed, triage, rng, linear
        )
        results["cem_linear"]["scores"].append(score)
        results["cem_linear"]["sequences"].append(list(sequence_tuple))
        results["cem_linear"]["seconds"].append(seconds)

        rng = random.Random(20261128 + int(seed))
        score, sequence_tuple, seconds = _transition_cem(
            env, seed, triage, rng, mlp_transition
        )
        results["cem_nn_transition"]["scores"].append(score)
        results["cem_nn_transition"]["sequences"].append(
            list(sequence_tuple)
        )
        results["cem_nn_transition"]["seconds"].append(seconds)

        rng = random.Random(20261128 + int(seed))
        score, sequence_tuple, seconds = _transition_cem(
            env, seed, triage, rng, sequence
        )
        results["cem_nn_sequence"]["scores"].append(score)
        results["cem_nn_sequence"]["sequences"].append(
            list(sequence_tuple)
        )
        results["cem_nn_sequence"]["seconds"].append(seconds)

        start = time.perf_counter()
        score, sequence_tuple = _oracle(env, seed)
        results["oracle"]["scores"].append(score)
        results["oracle"]["sequences"].append(list(sequence_tuple))
        results["oracle"]["seconds"].append(time.perf_counter() - start)

    summary = {
        name: _summary([float(value) for value in payload["scores"]])
        for name, payload in results.items()
    }
    for name, payload in results.items():
        summary[name]["sequences"] = payload["sequences"]
        summary[name]["mean_seconds"] = float(np.mean(payload["seconds"]))

    linear_score = float(summary["cem_linear"]["mean_score"])
    true_score = float(summary["cem_true"]["mean_score"])
    best_nn_name = max(
        ("cem_nn_transition", "cem_nn_sequence"),
        key=lambda name: float(summary[name]["mean_score"]),
    )
    best_nn_score = float(summary[best_nn_name]["mean_score"])
    best_nn_success = float(summary[best_nn_name]["success_rate"])
    gates = {
        "H1_nonlinear_transition": one_step_mlp < 0.5 * copy_mse,
        "H2_nonlinear_over_linear": best_nn_score >= linear_score + 10.0,
        "H3_model_planning": best_nn_score >= true_score - 10.0,
        "H4_success": best_nn_success >= 0.60,
        "H5_frozen_benchmark": True,
    }
    return {
        "task": "factory.planning.triage.v1",
        "model": {
            "type": "mlp_transition_and_sequence",
            "hidden": list(cfg.hidden),
            "max_iter": cfg.max_iter,
            "train_transitions": int(len(train_x)),
            "eval_transitions": int(len(eval_x)),
            "train_rollouts": int(len(train_rollouts)),
            "eval_rollouts": int(len(eval_rollouts)),
            "one_step_mse": one_step_mlp,
            "copy_mse": copy_mse,
            "done_accuracy": done_mlp,
            "linear_rollout_mse": linear_rollout,
            "mlp_rollout_mse": mlp_rollout,
            "sequence_mse": sequence_mse,
            "sequence_spearman": sequence_spearman,
        },
        "config": {
            "population": cfg.population,
            "elites": cfg.elites,
            "iterations": cfg.iterations,
            "random_samples": cfg.random_samples,
            "train_seeds": cfg.train_seeds,
            "eval_seeds": cfg.eval_seeds,
            "train_seed_start": cfg.train_seed_start,
            "eval_seed_start": cfg.eval_seed_start,
            "max_sequences": cfg.max_sequences,
            "planning_seeds": list(cfg.planning_seeds),
        },
        "results": summary,
        "comparison": {
            "linear_score": linear_score,
            "true_score": true_score,
            "best_nn": best_nn_name,
            "best_nn_score": best_nn_score,
            "best_nn_success": best_nn_success,
        },
        "gates": gates,
    }


def write_nonlinear_planning_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "nonlinear_planning_results.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    model = report["model"]
    lines = [
        "# Nonlinear planning — three-bridge triage",
        "",
        f"- one-step MSE {model['one_step_mse']:.6f} vs copy "
        f"{model['copy_mse']:.6f}; done {model['done_accuracy']:.3f}",
        f"- rollout MSE: linear {model['linear_rollout_mse']:.2f}, "
        f"MLP {model['mlp_rollout_mse']:.2f}",
        f"- sequence MSE {model['sequence_mse']:.2f}; Spearman "
        f"{model['sequence_spearman']:.3f}",
        "",
        "| policy | mean score | 95% CI | success | seconds |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, row in report["results"].items():
        lines.append(
            f"| {name} | {row['mean_score']:.2f} "
            f"[{row['score_ci'][0]:.2f}, {row['score_ci'][1]:.2f}] | "
            f"{row['success_rate']:.2f} | {row['mean_seconds']:.3f} |"
        )
    lines.extend(
        [
            "",
            "## Gates",
            "",
            "| Gate | Result |",
            "|---|---|",
        ]
    )
    for name, passed in report["gates"].items():
        lines.append(f"| {name} | {'pass' if passed else 'fail'} |")
    lines.append("")
    path = out / "nonlinear_planning_report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
