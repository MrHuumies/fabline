"""2x-budget offline recovery-flight-log velocity coverage for moving formation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from fabline.harness.drone_moving_formation_flight_log_coverage import (
    DroneMovingFormationFlightLogCoverageConfig,
    run_drone_moving_formation_flight_log_coverage,
    write_drone_moving_formation_flight_log_coverage_report,
)

DRONE_MOVING_FORMATION_FLIGHT_LOG_COVERAGE_SCALE_EXPERIMENT = (
    "0245"
)


@dataclass(frozen=True)
class DroneMovingFormationFlightLogCoverageScaleConfig(
    DroneMovingFormationFlightLogCoverageConfig
):
    eval_seeds: tuple[int, ...] = tuple(
        range(770150, 770170)
    )
    clean_episodes: int = 150
    matched_clean_episodes: int = 220
    recovery_episodes: int = 150


def run_drone_moving_formation_flight_log_coverage_scale(
    cfg: DroneMovingFormationFlightLogCoverageScaleConfig
    | None = None,
) -> dict[str, Any]:
    cfg = (
        cfg
        or DroneMovingFormationFlightLogCoverageScaleConfig()
    )
    return run_drone_moving_formation_flight_log_coverage(
        cfg,
        experiment_id=(
            DRONE_MOVING_FORMATION_FLIGHT_LOG_COVERAGE_SCALE_EXPERIMENT
        ),
    )


def write_drone_moving_formation_flight_log_coverage_scale_report(
    out: str | Path,
    report: dict[str, Any],
) -> Path:
    return write_drone_moving_formation_flight_log_coverage_report(
        out, report
    )
