from __future__ import annotations

import pytest

from fabline.harness.junction_search import (
    JUNCTION_SEARCH_EXPERIMENT,
    JunctionSearchConfig,
    decode_sequence,
    run_junction_search_audit,
)


def test_search_config_validation() -> None:
    with pytest.raises(ValueError, match="population"):
        JunctionSearchConfig(population=0)
    with pytest.raises(ValueError, match="elite"):
        JunctionSearchConfig(population=8, elite=9)
    with pytest.raises(ValueError, match="smoothing"):
        JunctionSearchConfig(smoothing=1.5)


def test_search_audit_negative_boundary() -> None:
    report = run_junction_search_audit(JunctionSearchConfig())
    assert report["experiment"] == JUNCTION_SEARCH_EXPERIMENT
    assert report["audit_complete"] is True
    assert report["cem"]["best_reward"] == 36.0
    assert report["cem"]["first_hit_episode"] is not None
    assert report["random"]["first_hit_episode"] is not None
    assert report["gates"]["H1_search_valid"] is True
    assert report["gates"]["H2_random_finds_ceiling"] is True
    assert report["positive"] is False
    assert report["gates"]["H3_cem_sample_efficiency"] is False
    assert report["gates"]["H4_cem_reliability"] is False
    assert decode_sequence(report["cem"]["best_sequence"])
