from __future__ import annotations

import numpy as np

from fabline.harness.planning_nonlinear import (
    MLPDeltaModel,
    SequenceMLPModel,
)
from fabline.harness.planning_transition import STATE_DIM, TRANSITION_DIM


def test_mlp_transition_fit_and_score() -> None:
    rng = np.random.default_rng(0)
    x = rng.normal(size=(64, TRANSITION_DIM))
    y = rng.normal(size=(64, STATE_DIM + 1))
    model = MLPDeltaModel(hidden=(8, 8), max_iter=10)
    model.fit(x, y)
    prediction = model.predict_delta(x[:4])
    assert prediction.shape == (4, STATE_DIM + 1)
    state = x[0, :STATE_DIM]
    score = model.score(state, [0, 4, 8])
    assert np.isfinite(score)


def test_sequence_model_fit_and_score() -> None:
    rng = np.random.default_rng(1)
    rollouts = []
    for index in range(32):
        state = rng.normal(size=STATE_DIM)
        actions = [0, 4, 8] if index % 2 == 0 else [0, 4]
        score = float(rng.uniform(0.0, 500.0))
        rollouts.append((state, actions, score))
    model = SequenceMLPModel(hidden=(8, 8), max_iter=10)
    model.fit(rollouts)
    state = rng.normal(size=STATE_DIM)
    assert np.isfinite(model.score(state, [0, 4, 8]))
    assert np.isfinite(model.score(state, [0, 4, 12]))
