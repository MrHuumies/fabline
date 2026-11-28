from __future__ import annotations

from fabline.harness.layout_shift import LayoutShiftConfig
from fabline.harness.spatial_v07 import queueing_prediction
from fabline.worlds.factory.config import FactoryConfig
from fabline.worlds.factory.generator import SCENARIOS
from fabline.worlds.factory.world import FactoryWorld


def test_path_and_merge_configs_select_the_right_shifts() -> None:
    path = LayoutShiftConfig.spatial_v2_path()
    merge = LayoutShiftConfig.spatial_v2_merge()
    assert [shift.layout.name for shift in path.shifts] == [
        "bend-24x20",
        "wall-24x20",
    ]
    assert [shift.layout.name for shift in merge.shifts] == [
        "merge-furnace-24x20",
        "merge-assembler-24x20",
    ]
    assert path.primary_shifts == ("bend-24x20", "wall-24x20")
    assert merge.primary_shifts == (
        "merge-furnace-24x20",
        "merge-assembler-24x20",
    )
    assert path.gate_model == "cnn"
    assert merge.gate_model == "mpnn"


def test_formal_spatial_configs_use_fresh_seeds() -> None:
    path = LayoutShiftConfig.spatial_v2_path_formal()
    merge = LayoutShiftConfig.spatial_v2_merge_formal()
    assert path.train_seeds[0] == 600_000
    assert path.test_seeds[0] == 600_022
    assert path.shifts[0].seed_start == 630_000
    assert merge.train_seeds[0] == 600_000
    assert merge.shifts[0].seed_start == 610_000


def test_queueing_reference_prefers_the_shared_furnace() -> None:
    config = FactoryConfig(
        width=24,
        height=20,
        ticks_per_episode=300,
        rock_density=0.04,
        ore_patches=2,
        entity_budget=64,
        starter_line=True,
    )
    gear = FactoryWorld(config)
    gear.reset(3, SCENARIOS["gear"])
    merge = FactoryWorld(config)
    merge.reset(3, SCENARIOS["merge_furnace_gear"])
    gear_prediction = queueing_prediction(
        gear.state, config, horizon=100, normalizer=1
    )
    merge_prediction = queueing_prediction(
        merge.state, config, horizon=100, normalizer=2
    )
    assert gear_prediction > 0
    assert merge_prediction > 0
    assert merge_prediction < gear_prediction
