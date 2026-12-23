from __future__ import annotations

from collections import Counter

import pytest

from fabline.harness.drone_moving_formation_flight_log_coverage import (
    BASE_VARIANTS,
    HELDOUT_VARIANTS,
)
from fabline.harness.drone_moving_formation_flight_log_coverage_reverse import (
    REVERSE_WEIGHTED_VARIANTS,
    DroneMovingFormationFlightLogCoverageReverseConfig,
    run_drone_moving_formation_flight_log_coverage_reverse,
)


def test_moving_flight_log_reverse_config_validation() -> None:
    cfg = DroneMovingFormationFlightLogCoverageReverseConfig()
    assert cfg.eval_seeds[0] == 790150
    assert cfg.recovery_episodes == 150
    assert cfg.recovery_variants == REVERSE_WEIGHTED_VARIANTS
    counts = Counter(
        variant.name
        for variant in REVERSE_WEIGHTED_VARIANTS
    )
    assert len(REVERSE_WEIGHTED_VARIANTS) == 19
    assert counts["reverse_target"] == 3
    assert counts["extrap_reverse_fast"] == 3
    assert all(
        count == 1
        for name, count in counts.items()
        if name
        not in {"reverse_target", "extrap_reverse_fast"}
    )
    with pytest.raises(
        ValueError, match="recovery_variants must not be empty"
    ):
        DroneMovingFormationFlightLogCoverageReverseConfig(
            recovery_variants=()
        )
    with pytest.raises(
        ValueError, match="must be train variants"
    ):
        DroneMovingFormationFlightLogCoverageReverseConfig(
            recovery_variants=(
                HELDOUT_VARIANTS[0],
            )
        )
    with pytest.raises(
        ValueError, match="must cover all train variants"
    ):
        DroneMovingFormationFlightLogCoverageReverseConfig(
            recovery_variants=(BASE_VARIANTS[0],)
        )


def test_moving_flight_log_reverse_smoke() -> None:
    report = (
        run_drone_moving_formation_flight_log_coverage_reverse(
            DroneMovingFormationFlightLogCoverageReverseConfig(
                eval_seeds=(790150, 790151),
                heldout_variants=(HELDOUT_VARIANTS[0],),
                clean_episodes=1,
                matched_clean_episodes=2,
                recovery_episodes=2,
                perturbation_levels=(0.0, 0.5),
                hidden=8,
                max_iter=10,
                max_steps=600,
                rotation_steps=300,
            )
        )
    )
    assert report["experiment"] == "0246"
    assert report["task"] == (
        "world.drone.moving-formation.v1"
    )
    assert report["collection"]["student_queries"] == 0
    assert len(report["variants"]) == 6
    assert report["logs"]["recovery_log_bc"][
        "variant_schedule"
    ] == [variant.name for variant in REVERSE_WEIGHTED_VARIANTS]
    assert report["gates"]["H9_replay_hash"] is True
    assert report["gates"]["H10_cost"] is True
