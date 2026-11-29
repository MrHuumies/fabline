from __future__ import annotations

from fabline.harness.merge_family import (
    GLOBAL_FEATURES,
    MergeFamilyConfig,
    build_expected_summary,
)


def test_merge_family_config_seeds() -> None:
    config = MergeFamilyConfig()
    assert config.train_seeds[0] == 1_000_000
    assert config.assembler_seed_start == 1_010_000
    assert config.furnace3_seed_start == 1_020_000
    assert config.heldout_seed_start == 1_030_000


def test_global_features_have_no_queue_formula() -> None:
    assert "queue_score_norm" not in GLOBAL_FEATURES
    assert "miner_per_furnace" in GLOBAL_FEATURES


def test_expected_summary_excludes_torch_scores() -> None:
    fake = {
        "task": "factory.throughput.merge-family.v1",
        "config": {"heldout_layout": "merge-furnace2-test"},
        "gates": {"H1": True, "H2": True, "best": 0.1},
        "samples": {"train": 10, "test": 5, "heldout": 5},
        "results": {
            "queue_linear": {"heldout_relative_mae": 0.089},
            "queue_reference": {"heldout_relative_mae": 0.131},
            "count_mpnn": {"heldout_relative_mae": 0.051},
            "mean_mpnn": {"heldout_relative_mae": 0.331},
        },
        "hidden_label_mean": 27.6,
        "hidden_label_std": 2.5,
    }
    summary = build_expected_summary(fake)
    assert summary["benchmark"] == "factory-v0.10"
    assert summary["challenge_diagnostics"] == ["mean_mpnn"]
    assert summary["task"]["gates"] == {"H1": True, "H2": True}
    assert summary["task"]["samples"] == {"train": 10, "test": 5, "heldout": 5}
    assert "count_mpnn" not in summary["task"]
    assert "mean_mpnn" not in summary["task"]
