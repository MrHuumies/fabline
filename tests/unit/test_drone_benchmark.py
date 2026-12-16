from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from fabline.harness.drone_benchmark import (
    DroneV01Config,
    build_drone_v01_expected_summary,
    compare_drone_expected_summary,
    split_manifest,
    write_drone_v01_report,
    write_expected_summary,
)


def _expected_path() -> Path:
    return (
        Path(__file__).resolve().parents[2]
        / "benchmarks"
        / "drone-v0.1"
        / "expected"
        / "summary.json"
    )


def _load_expected() -> dict:
    return json.loads(
        _expected_path().read_text(encoding="utf-8")
    )


def test_drone_v01_config_validation() -> None:
    with pytest.raises(ValueError, match="positive"):
        DroneV01Config(noisy_train_episodes=0)
    with pytest.raises(ValueError, match="non-negative"):
        DroneV01Config(gap_dagger_rounds=-1)
    with pytest.raises(ValueError, match="overlap"):
        DroneV01Config(
            val_seed_range=(300000, 300001)
        )
    with pytest.raises(ValueError, match="ordered"):
        DroneV01Config(
            test_seed_range=(311010, 311000)
        )


def test_split_manifest_is_disjoint_and_deterministic() -> None:
    cfg = DroneV01Config()
    first = split_manifest(cfg)
    second = split_manifest(cfg)
    assert first == second
    assert first["digest"] == second["digest"]
    assert len(first["digest"]) == 64
    assert first["train_range"] == [300000, 304000]
    assert first["val_seeds"] == list(
        range(310000, 310010)
    )
    assert first["test_seeds"] == list(
        range(312000, 312010)
    )
    assert 311000 not in first["test_seeds"]
    assert "gap-waypoint" in first["train_teacher_seeds"]
    assert first["train_teacher_seeds"]["gap-waypoint"] == [
        300000,
        300001,
        300002,
        300003,
        300004,
    ]
    assert first["train_dagger_seeds"]["gap-waypoint"][:5] == [
        301000,
        301001,
        301002,
        301003,
        301004,
    ]
    with pytest.raises(
        ValueError, match="outside train_seed_range"
    ):
        split_manifest(
            DroneV01Config(
                train_seed_range=(300000, 301000)
            )
        )


def test_committed_expected_summary_shape() -> None:
    summary = _load_expected()
    assert summary["benchmark"] == "drone-v0.1"
    assert summary["status"] == "frozen"
    assert summary["version"] == "0.1.0"
    assert summary["world"] == "drone"
    assert summary["world_version"] == "0.1.0"
    assert summary["splits"]["train_range"] == [
        300000,
        304000,
    ]
    assert summary["splits"]["val_seeds"] == list(
        range(310000, 310010)
    )
    assert summary["splits"]["test_seeds"] == list(
        range(312000, 312010)
    )
    assert set(summary["tasks"]) == {
        "gap-waypoint",
        "random-search",
        "noisy-partial-report",
        "collision-swap",
    }
    for block in summary["tasks"].values():
        assert block["task"].startswith("world.drone.")
        assert block["replay"]["exact"] is True
        assert block["replay"]["seed"] == 312000
        assert "test" in block
        assert "val" not in block
    assert set(summary["gates"]) == {
        "H1_gap_teacher",
        "H2_random_teacher",
        "H3_noisy_band",
        "H4_noisy_report_gap",
        "H5_collision_active",
        "H6_collision_teacher",
        "H7_trivial_floors_fail",
        "H8_replay_exact",
        "H9_splits_valid",
    }
    assert all(summary["gates"].values())


def test_expected_summary_round_trip_and_compare() -> None:
    summary = _load_expected()
    built = build_drone_v01_expected_summary(summary)
    assert built == summary
    in_memory = copy.deepcopy(summary)
    for key in (
        "train_seed_range",
        "val_seed_range",
        "test_seed_range",
    ):
        in_memory["config"][key] = tuple(
            in_memory["config"][key]
        )
    normalized = build_drone_v01_expected_summary(
        in_memory
    )
    assert isinstance(
        normalized["config"]["train_seed_range"], list
    )
    assert compare_drone_expected_summary(
        summary, normalized
    ) == []
    assert compare_drone_expected_summary(
        summary, summary
    ) == []
    drifted = copy.deepcopy(summary)
    drifted["tasks"]["gap-waypoint"]["test"]["dagger"][
        "success_rate"
    ] = 0.0
    mismatches = compare_drone_expected_summary(
        summary, drifted
    )
    assert any(
        "gap-waypoint.test.dagger.success_rate" in item
        for item in mismatches
    )
    ignored = copy.deepcopy(summary)
    ignored["status"] = "draft"
    ignored["date"] = "2099-01-01"
    ignored["version"] = "9.9.9"
    ignored["freeze_note"] = "ignored"
    assert compare_drone_expected_summary(
        summary, ignored
    ) == []


def test_expected_summary_and_report_writers(
    tmp_path,
) -> None:
    summary = _load_expected()
    path = write_expected_summary(
        tmp_path / "expected.json", summary
    )
    assert json.loads(path.read_text(encoding="utf-8")) == summary
    report = write_drone_v01_report(tmp_path, summary)
    text = report.read_text(encoding="utf-8")
    assert "drone-v0.1 (frozen)" in text
    assert "**Status:** frozen" in text
    assert "H9_splits_valid | pass" in text
    assert "H1_gap_teacher | pass" in text
