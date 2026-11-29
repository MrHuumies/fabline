from __future__ import annotations

import numpy as np
import pytest

from fabline.harness.models import (
    CountMPNNRegressor,
    TorchTrainConfig,
    torch_available,
)

pytestmark = pytest.mark.skipif(
    not torch_available(), reason="optional Torch dependency is not installed"
)


def test_count_mpnn_fit_and_predict() -> None:
    rng = np.random.default_rng(0)
    count = 8
    nodes = 4
    features = rng.normal(size=(count, nodes, 3)).astype(np.float32)
    mask = np.ones((count, nodes), dtype=bool)
    adjacency = np.zeros((count, nodes, nodes), dtype=np.float32)
    for index in range(count):
        adjacency[index, 0, 1] = 1.0
        adjacency[index, 1, 2] = 1.0
    global_features = rng.normal(size=(count, 2)).astype(np.float32)
    targets = rng.normal(size=count).astype(np.float32)
    model = CountMPNNRegressor(
        TorchTrainConfig(epochs=1, hidden=8)
    ).fit(features, mask, adjacency, global_features, targets)
    predictions = model.predict(
        features, mask, adjacency, global_features
    )
    assert predictions.shape == (count,)
    assert np.all(np.isfinite(predictions))
