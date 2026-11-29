from __future__ import annotations

from fabline.harness.active_intervention import (
    ACTIVE_INTERVENTION_TASK_ID,
    ACTIVE_POLICIES,
    ActiveInterventionConfig,
    generate_active_data,
    run_active_intervention,
)


def test_active_data_has_all_policies_and_shapes() -> None:
    cfg = ActiveInterventionConfig(
        train_graphs_per_family=2,
        val_graphs=1,
        test_graphs=2,
        budget=3,
    )
    data = generate_active_data(cfg)
    graphs = 2 * len(cfg.train_families) + 1 + 2
    assert set(data["policies"]) == {
        "random",
        "active_low",
        "active_high",
        "active_var",
        "active_uncertainty",
        "oracle_degree",
    }
    for policy in data["policies"]:
        assert data["policies"][policy]["pair_features"].shape[0] == graphs
        assert data["policies"][policy]["sources"].shape[1] == cfg.budget


def test_active_harness_smoke() -> None:
    result = run_active_intervention(
        ActiveInterventionConfig(
            train_graphs_per_family=4,
            val_graphs=2,
            test_graphs=4,
            budget=3,
        )
    )
    assert result["task"] == ACTIVE_INTERVENTION_TASK_ID
    assert result["selected"] in ACTIVE_POLICIES
    assert result["gates"]["H6_replay"] is True
    assert result["gates"]["H7_frozen_hash"] is True
    assert len(result["results"]["random"]["source_counts"]) == 10
