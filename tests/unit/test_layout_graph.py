from __future__ import annotations

import random

import numpy as np
import pytest

from fabline.harness.layout_graph import (
    LAYOUT_GRAPH_EXPERIMENT,
    GraphPolicy,
    LayoutGraphConfig,
    _build_graph,
    run_layout_graph,
)
from fabline.tasks.layout_grammar import _base, validate_layout

pytest.importorskip("torch")

def test_graph_has_belt_nodes_and_symmetric_edges() -> None:
    features, adjacency, belts = _build_graph(_base("ingot"))
    assert features.shape[0] == adjacency.shape[0]
    assert len(belts) == 2
    assert np.allclose(adjacency, adjacency.T)
    assert np.all(np.diag(adjacency) == 1.0)


def test_graph_policy_is_valid_and_deterministic() -> None:
    cfg = LayoutGraphConfig(
        configurations=(("ingot", 14),),
        train_layouts=50,
        samples=5,
        epochs=1,
        hidden=8,
        layers=1,
    )
    policy = GraphPolicy(cfg)
    info = policy.fit({("ingot", 14): list(range(70_000, 70_050))})
    assert info["rows"] > 0
    first = policy.sample("ingot", 14, random.Random(0))
    second = policy.sample("ingot", 14, random.Random(0))
    assert first.root == second.root
    assert not validate_layout(first)


def test_graph_run_reports_gates_and_baselines() -> None:
    report = run_layout_graph(
        LayoutGraphConfig(
            configurations=(("ingot", 14),),
            train_layouts=100,
            samples=5,
            epochs=1,
            hidden=8,
            layers=1,
        )
    )
    assert report["experiment"] == LAYOUT_GRAPH_EXPERIMENT
    assert report["gates"]["H1_graph_valid"] is True
    assert report["gates"]["H7_oracle_ceiling"] is True
    assert report["gates"]["H8_reported"] is True
    assert report["models"]["graph"]["rows"] > 0
    assert report["mean_success"]["spine_oracle"] == 1.0
    assert "structural" in report["results"]["ingot_14"]
