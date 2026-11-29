from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from fabline.harness.merge_composition import (
    MergeCompositionConfig,
    _queue_linear_metrics,
    build_expected_summary,
    run_merge_composition,
)
from fabline.harness.models import torch_available


def test_queue_linear_calibration_extrapolates() -> None:
    train_q = np.asarray([62.5, 62.5, 41.7, 41.7], dtype=np.float32)
    train_y = np.asarray([55.0, 56.0, 38.0, 39.0], dtype=np.float32)
    test_q = np.asarray([31.25], dtype=np.float32)
    test_y = np.asarray([27.6], dtype=np.float32)
    metrics, relative = _queue_linear_metrics(
        train_q, train_y, test_q, test_y
    )
    assert metrics["mae"] < 5.0
    assert relative < 0.20


def test_formal_config_seeds() -> None:
    config = MergeCompositionConfig()
    assert config.train_seeds[0] == 800_000
    assert config.heldout_seed_start == 820_000


@pytest.mark.skipif(
    not torch_available(), reason="optional Torch dependency is not installed"
)
def test_merge_composition_smoke() -> None:
    config = replace(
        MergeCompositionConfig(),
        train_seeds=(800_000, 800_001),
        val_seeds=(800_002,),
        test_seeds=(800_003,),
        heldout_seed_start=820_000,
        heldout_count=1,
        cnn_epochs=1,
        cnn_hidden=8,
    )
    result = run_merge_composition(config)
    assert "queue_linear" in result["results"]
    assert "mpnn" in result["results"]
    assert "cnn" in result["results"]
    assert "H2_queue_linear_relative_mae" in result["gates"]


def test_expected_summary_excludes_torch_diagnostics() -> None:
    fake = {
        "task": "factory.throughput.merge-composition.v1",
        "config": {"train_seeds": [800_000], "heldout_seed_start": 820_000},
        "gates": {"H1": True, "H2": True, "best": 0.1},
        "results": {
            "queue_linear": {"heldout_relative_mae": 0.095},
            "queue_reference": {"heldout_relative_mae": 0.131},
            "cnn": {"heldout_relative_mae": 0.367},
            "mpnn": {"heldout_relative_mae": 1.03},
        },
        "hidden_label_mean": 27.6,
        "hidden_label_std": 2.5,
    }
    summary = build_expected_summary(fake)
    assert summary["benchmark"] == "factory-v0.9"
    assert summary["challenge_diagnostics"] == ["cnn", "mpnn"]
    assert summary["task"]["gates"] == {"H1": True, "H2": True}
    assert "cnn" not in summary["task"]
    assert "mpnn" not in summary["task"]
    assert summary["task"]["queue_linear"]["heldout_relative_mae"] == 0.095
