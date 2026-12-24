from __future__ import annotations

import pytest

from fabline.harness.drone_crossing_swap_geometry_range import (
    DroneCrossingSwapGeometryRangeConfig,
    run_drone_crossing_swap_geometry_range,
)
from fabline.harness.drone_crossing_swap_robustness import (
    DEFAULT_VARIANTS,
)


def test_crossing_geometry_range_config_validation() -> None:
    with pytest.raises(ValueError, match="eval_seeds"):
        DroneCrossingSwapGeometryRangeConfig(
            eval_seeds=()
        )
    with pytest.raises(
        ValueError, match="geometry_variants"
    ):
        DroneCrossingSwapGeometryRangeConfig(
            geometry_variants=()
        )
    with pytest.raises(ValueError, match="unique"):
        DroneCrossingSwapGeometryRangeConfig(
            geometry_variants=(
                DEFAULT_VARIANTS[0],
                DEFAULT_VARIANTS[0],
            )
        )
    with pytest.raises(
        ValueError, match="missing required"
    ):
        DroneCrossingSwapGeometryRangeConfig(
            geometry_variants=DEFAULT_VARIANTS[1:]
        )
    with pytest.raises(ValueError, match="sensor_ranges"):
        DroneCrossingSwapGeometryRangeConfig(
            sensor_ranges=()
        )
    with pytest.raises(
        ValueError, match="sensor_ranges must be positive"
    ):
        DroneCrossingSwapGeometryRangeConfig(
            sensor_ranges=(0.0, 20.0)
        )
    with pytest.raises(
        ValueError, match="sorted and unique"
    ):
        DroneCrossingSwapGeometryRangeConfig(
            sensor_ranges=(60.0, 20.0)
        )
    with pytest.raises(
        ValueError, match="eval_sensor_ranges"
    ):
        DroneCrossingSwapGeometryRangeConfig(
            eval_sensor_ranges=()
        )
    with pytest.raises(
        ValueError, match="must be in sensor_ranges"
    ):
        DroneCrossingSwapGeometryRangeConfig(
            eval_sensor_ranges=(30.0,)
        )
    with pytest.raises(
        ValueError,
        match="control_sensor_range must be in",
    ):
        DroneCrossingSwapGeometryRangeConfig(
            eval_sensor_ranges=(20.0, 100.0)
        )
    with pytest.raises(
        ValueError, match="width and height"
    ):
        DroneCrossingSwapGeometryRangeConfig(
            width=0.0
        )
    with pytest.raises(ValueError, match="max_steps"):
        DroneCrossingSwapGeometryRangeConfig(
            max_steps=0
        )
    with pytest.raises(ValueError, match="target_radius"):
        DroneCrossingSwapGeometryRangeConfig(
            target_radius=0.0
        )
    with pytest.raises(ValueError, match="separation_min"):
        DroneCrossingSwapGeometryRangeConfig(
            separation_min=0.0
        )
    with pytest.raises(
        ValueError, match="episode budgets"
    ):
        DroneCrossingSwapGeometryRangeConfig(
            control_episodes=0
        )
    with pytest.raises(
        ValueError, match="episode budgets"
    ):
        DroneCrossingSwapGeometryRangeConfig(
            augmented_episodes=0
        )
    with pytest.raises(ValueError, match="dagger_rounds"):
        DroneCrossingSwapGeometryRangeConfig(
            dagger_rounds=-1
        )
    with pytest.raises(ValueError, match="model budgets"):
        DroneCrossingSwapGeometryRangeConfig(hidden=0)


def _derived_crossing_gates(
    report: dict,
) -> dict[str, bool]:
    cfg = report["config"]
    separation_min = float(cfg["separation_min"])
    control_sensor_range = float(
        cfg["control_sensor_range"]
    )
    variants = list(cfg["geometry_variants"])
    combos = report["combos"]
    by_combo = {
        (item["geometry"], float(item["sensor_range"])): (
            item["results"]
        )
        for item in combos
    }
    teacher = report["baselines"]["teacher"]
    independent = report["baselines"][
        "independent"
    ]

    def clean(row: dict) -> bool:
        return (
            float(row["success_rate"]) >= 0.80
            and float(row["violation_rate"])
            <= 0.05
            and float(row["min_min_separation"])
            >= separation_min
        )

    def mean_success(
        items: list[dict], name: str
    ) -> float:
        values = [
            float(item["results"][name]["success_rate"])
            for item in items
        ]
        return sum(values) / len(values)

    mismatch = [
        item
        for item in combos
        if not (
            item["geometry"] == "default"
            and float(item["sensor_range"])
            == control_sensor_range
        )
    ]
    range_mismatch = [
        item
        for item in combos
        if float(item["sensor_range"])
        != control_sensor_range
    ]
    control_range_mean = (
        mean_success(range_mismatch, "control_dagger")
        if range_mismatch
        else 0.0
    )
    h1 = all(
        float(teacher[name]["success_rate"]) >= 0.80
        and float(teacher[name]["violation_rate"])
        <= 0.05
        for name in variants
    )
    h2 = all(
        float(independent[name]["success_rate"])
        <= 0.20
        and float(independent[name]["violation_rate"])
        >= 0.80
        for name in variants
    )
    h3 = all(
        clean(item["results"]["augmented_dagger"])
        for item in combos
    )
    h4 = clean(
        by_combo[("default", control_sensor_range)][
            "control_dagger"
        ]
    )
    h5 = (
        bool(range_mismatch)
        and all(
            float(
                item["results"]["control_dagger"][
                    "success_rate"
                ]
            )
            <= 0.70
            for item in range_mismatch
        )
        and control_range_mean <= 0.40
    )
    h6 = (
        mean_success(mismatch, "augmented_dagger")
        >= mean_success(mismatch, "control_dagger") + 0.30
    )
    h7 = (
        mean_success(combos, "augmented_dagger")
        >= mean_success(combos, "control_dagger") + 0.30
    )
    h8 = (
        mean_success(combos, "augmented_bc")
        <= 0.40
    )
    h9 = bool(report["replay"]["state_hash"])
    h10 = (
        all(
            value > 0
            for value in report["rows"].values()
        )
        and report["train_seconds"] > 0
    )
    return {
        "H1_teacher_robust": h1,
        "H2_independent_fails_all": h2,
        "H3_augmented_all_combos": h3,
        "H4_control_default_range_works": h4,
        "H5_control_range_mismatch_weak": h5,
        "H6_augmented_over_control_mismatch": h6,
        "H7_augmented_over_control_all": h7,
        "H8_augmented_bc_weak": h8,
        "H9_replay_hash": h9,
        "H10_cost": h10,
    }


def test_crossing_geometry_range_smoke() -> None:
    report = run_drone_crossing_swap_geometry_range(
        DroneCrossingSwapGeometryRangeConfig(
            eval_seeds=(850150, 850151),
            sensor_ranges=(20.0, 60.0),
            eval_sensor_ranges=(60.0,),
            control_episodes=1,
            augmented_episodes=2,
            dagger_rounds=0,
            hidden=8,
            max_iter=10,
            max_steps=300,
        )
    )
    assert report["experiment"] == "0247"
    assert report["task"] == (
        "world.drone.crossing-swap.v1"
    )
    assert len(report["combos"]) == 6
    assert report["rows"]["combos"] == 6
    assert set(report["combos"][0]["results"]) == {
        "control_dagger",
        "augmented_bc",
        "augmented_dagger",
    }
    assert report["gates"]["H9_replay_hash"] is True
    assert report["gates"]["H10_cost"] is True
    assert report["replay"]["state_hash"]
    derived = _derived_crossing_gates(report)
    assert report["gates"] == derived
    assert report["positive"] == all(
        report["gates"].values()
    )
