"""Reverse-weighted offline recovery-flight-log velocity coverage."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from fabline.harness.drone_moving_formation_flight_log_coverage import (
    TRAIN_VARIANTS,
    run_drone_moving_formation_flight_log_coverage,
    write_drone_moving_formation_flight_log_coverage_report,
)
from fabline.harness.drone_moving_formation_flight_log_coverage_scale import (
    DroneMovingFormationFlightLogCoverageScaleConfig,
)
from fabline.harness.drone_moving_formation_robustness import (
    MovingFormationVariant,
)

DRONE_MOVING_FORMATION_FLIGHT_LOG_COVERAGE_REVERSE_EXPERIMENT = (
    "0246"
)

REVERSE_VARIANT_NAMES = frozenset(
    {"reverse_target", "extrap_reverse_fast"}
)
REVERSE_WEIGHT = 3
REVERSE_WEIGHTED_VARIANTS: tuple[
    MovingFormationVariant, ...
] = tuple(
    variant
    for variant in TRAIN_VARIANTS
    for _ in range(
        REVERSE_WEIGHT
        if variant.name in REVERSE_VARIANT_NAMES
        else 1
    )
)


@dataclass(frozen=True)
class DroneMovingFormationFlightLogCoverageReverseConfig(
    DroneMovingFormationFlightLogCoverageScaleConfig
):
    eval_seeds: tuple[int, ...] = tuple(
        range(790150, 790170)
    )
    recovery_variants: tuple[
        MovingFormationVariant, ...
    ] | None = REVERSE_WEIGHTED_VARIANTS


def run_drone_moving_formation_flight_log_coverage_reverse(
    cfg: DroneMovingFormationFlightLogCoverageReverseConfig
    | None = None,
) -> dict[str, Any]:
    cfg = (
        cfg
        or DroneMovingFormationFlightLogCoverageReverseConfig()
    )
    return run_drone_moving_formation_flight_log_coverage(
        cfg,
        experiment_id=(
            DRONE_MOVING_FORMATION_FLIGHT_LOG_COVERAGE_REVERSE_EXPERIMENT
        ),
    )


def write_drone_moving_formation_flight_log_coverage_reverse_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    return write_drone_moving_formation_flight_log_coverage_report(
        out, report
    )
