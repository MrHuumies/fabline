from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from fabline.harness.drone_benchmark_v02 import (
    DroneV02Config,
    build_drone_v02_expected_summary,
    compare_drone_v02_expected_summary,
    run_drone_v02,
    split_manifest,
    write_drone_v02_report,
    write_expected_summary,
)


def test_drone_v02_config_validation() -> None:
    with pytest.raises(ValueError, match="positive"):
        DroneV02Config(corridor_train_episodes=0)
    with pytest.raises(ValueError, match="positive"):
        DroneV02Config(formation_dagger_episodes=0)
    with pytest.raises(ValueError, match="positive"):
        DroneV02Config(moving_train_episodes=0)
    with pytest.raises(ValueError, match="non-negative"):
        DroneV02Config(corridor_dagger_rounds=-1)
    with pytest.raises(ValueError, match="sensor_range"):
        DroneV02Config(sensor_range=0.0)
    with pytest.raises(
        ValueError, match="corridor_teacher_settle_radius"
    ):
        DroneV02Config(
            corridor_teacher_settle_radius=0.0
        )
    with pytest.raises(ValueError, match="overlap"):
        DroneV02Config(
            val_seed_range=(320000, 320010)
        )
    with pytest.raises(ValueError, match="ordered"):
        DroneV02Config(
            test_seed_range=(328010, 328000)
        )


def test_drone_v02_split_manifest_and_validation() -> None:
    cfg = DroneV02Config()
    first = split_manifest(cfg)
    second = split_manifest(cfg)
    assert first == second
    assert len(first["digest"]) == 64
    assert first["train_range"] == [320000, 324000]
    assert first["val_seeds"] == list(
        range(326000, 326010)
    )
    assert first["test_seeds"] == list(
        range(328000, 328010)
    )
    assert set(first["train_teacher_seeds"]) == {
        "corridor-swap",
        "formation-convoy",
        "moving-formation",
    }
    assert first["train_teacher_seeds"][
        "corridor-swap"
    ] == list(range(320000, 320020))
    assert first["train_dagger_seeds"][
        "corridor-swap"
    ][:20] == list(range(321000, 321020))
    with pytest.raises(
        ValueError, match="outside train_seed_range"
    ):
        split_manifest(
            DroneV02Config(
                train_seed_range=(320000, 320010)
            )
        )


def _expected_path() -> Path:
    return (
        Path(__file__).resolve().parents[2]
        / "benchmarks"
        / "drone-v0.2"
        / "expected"
        / "summary.json"
    )


def test_committed_expected_summary_shape() -> None:
    summary = json.loads(
        _expected_path().read_text(encoding="utf-8")
    )
    assert summary["benchmark"] == "drone-v0.2"
    assert summary["status"] == "frozen"
    assert summary["version"] == "0.2.0"
    assert summary["world"] == "drone"
    assert summary["world_version"] == "0.1.0"
    assert summary["splits"]["train_range"] == [
        320000,
        324000,
    ]
    assert summary["splits"]["val_seeds"] == list(
        range(326000, 326010)
    )
    assert summary["splits"]["test_seeds"] == list(
        range(328000, 328010)
    )
    assert set(summary["tasks"]) == {
        "corridor-swap",
        "formation-convoy",
        "moving-formation",
    }
    for block in summary["tasks"].values():
        assert block["task"].startswith("world.drone.")
        assert block["replay"]["exact"] is True
        assert block["replay"]["seed"] == 328000
        assert "test" in block
        assert "val" not in block
    assert set(summary["gates"]) == {
        "H1_corridor_teacher",
        "H2_corridor_collision_active",
        "H3_formation_teacher",
        "H4_formation_avoidance_fails",
        "H5_moving_teacher",
        "H6_moving_avoidance_fails",
        "H7_trivial_floors_fail",
        "H8_replay_exact",
        "H9_splits_valid",
    }
    assert all(summary["gates"].values())
    assert compare_drone_v02_expected_summary(
        summary, summary
    ) == []


def test_drone_v02_smoke_expected_summary_and_report(
    tmp_path: Path,
) -> None:
    cfg = DroneV02Config(
        val_seed_range=(329400, 329401),
        test_seed_range=(329500, 329501),
        hidden=8,
        max_iter=10,
        corridor_train_episodes=1,
        corridor_dagger_rounds=0,
        corridor_dagger_episodes=1,
        formation_train_episodes=1,
        formation_dagger_rounds=0,
        formation_dagger_episodes=1,
        moving_train_episodes=1,
        moving_dagger_rounds=0,
        moving_dagger_episodes=1,
    )
    report = run_drone_v02(tmp_path, cfg)
    assert report["benchmark"] == "drone-v0.2"
    assert report["status"] == "frozen"
    assert report["version"] == "0.2.0"
    assert set(report["tasks"]) == {
        "corridor-swap",
        "formation-convoy",
        "moving-formation",
    }
    assert set(report["gates"]) == {
        "H1_corridor_teacher",
        "H2_corridor_collision_active",
        "H3_formation_teacher",
        "H4_formation_avoidance_fails",
        "H5_moving_teacher",
        "H6_moving_avoidance_fails",
        "H7_trivial_floors_fail",
        "H8_replay_exact",
        "H9_splits_valid",
    }
    assert report["gates"]["H8_replay_exact"] is True
    assert report["gates"]["H9_splits_valid"] is True
    summary = build_drone_v02_expected_summary(report)
    assert summary["benchmark"] == "drone-v0.2"
    assert summary["splits"]["digest"] == report[
        "splits"
    ]["digest"]
    assert compare_drone_v02_expected_summary(
        summary, summary
    ) == []
    normalized = copy.deepcopy(summary)
    for key in (
        "train_seed_range",
        "val_seed_range",
        "test_seed_range",
    ):
        normalized["config"][key] = tuple(
            normalized["config"][key]
        )
    normalized = build_drone_v02_expected_summary(
        {
            **report,
            "config": normalized["config"],
        }
    )
    assert normalized == summary
    drifted = copy.deepcopy(summary)
    drifted["tasks"]["corridor-swap"]["test"][
        "teacher"
    ]["success_rate"] = 0.0
    assert compare_drone_v02_expected_summary(
        summary, drifted
    )
    path = write_expected_summary(
        tmp_path / "expected.json", summary
    )
    assert json.loads(
        path.read_text(encoding="utf-8")
    ) == summary
    report_path = write_drone_v02_report(
        tmp_path, report
    )
    text = report_path.read_text(encoding="utf-8")
    assert "drone-v0.2 (frozen)" in text
    assert "corridor-swap" in text
    assert "H8_replay_exact | pass" in text
