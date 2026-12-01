from __future__ import annotations

import pytest

from fabline.harness.junction_backpressure import (
    JUNCTION_BACKPRESSURE_EXPERIMENT,
    JUNCTION_BACKPRESSURE_TASK,
    JunctionBackpressureConfig,
    build_dataset,
    run_junction_backpressure,
)


def test_backpressure_dataset_labels_and_fixed_downstream() -> None:
    samples = build_dataset(JunctionBackpressureConfig(ticks=500))
    assert len(samples) == 14
    assert len({round(sample.label, 6) for sample in samples}) == 14
    assert {sample.gears for sample in samples} == {26, 36}
    assert all(sample.blocked_ticks > 0 for sample in samples)
    assert all(sample.observation.entity_features.shape == (32, 24) for sample in samples)


def test_backpressure_config_validation() -> None:
    with pytest.raises(ValueError, match="ticks"):
        JunctionBackpressureConfig(ticks=0)
    with pytest.raises(ValueError, match="model dimensions"):
        JunctionBackpressureConfig(hidden=0)
    with pytest.raises(ValueError, match="ridge_alpha"):
        JunctionBackpressureConfig(ridge_alpha=-1.0)


def test_backpressure_run_gates() -> None:
    pytest.importorskip("torch")
    report = run_junction_backpressure(JunctionBackpressureConfig(ticks=500))
    assert report["experiment"] == JUNCTION_BACKPRESSURE_EXPERIMENT
    assert report["task"] == JUNCTION_BACKPRESSURE_TASK
    assert report["positive"] is True
    for gate in report["gates"].values():
        assert gate is True
    assert len(report["predictions"]["graph"]) == 14
    assert report["metrics"]["graph"]["mae"] < report["metrics"]["mean"]["mae"]
    assert report["metrics"]["graph"]["spearman"] >= 0.70
