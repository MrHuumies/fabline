from __future__ import annotations

import pytest

from fabline.tasks.layout_flow import (
    INGOT,
    FlowConfig,
    eval_expr,
    max_throughput,
    throughput,
)
from fabline.tasks.layout_grammar import (
    LayoutExpr,
    Module,
    ModuleType,
    Parallel,
    Series,
    _diamond,
)


def _ingot_line(*, first: bool = True, second: bool = True) -> Series:
    first_belt: LayoutExpr = (
        _diamond() if first else Module(ModuleType.BELT)
    )
    second_belt: LayoutExpr = (
        _diamond() if second else Module(ModuleType.BELT)
    )
    return Series(
        (
            Module(ModuleType.MINER),
            first_belt,
            Module(ModuleType.FURNACE),
            second_belt,
            Module(ModuleType.DEPOT),
        )
    )


def _gear_line(*, first: bool = True, second: bool = True) -> Series:
    first_belt: LayoutExpr = (
        _diamond() if first else Module(ModuleType.BELT)
    )
    second_belt: LayoutExpr = (
        _diamond() if second else Module(ModuleType.BELT)
    )
    return Series(
        (
            Module(ModuleType.MINER),
            first_belt,
            Module(ModuleType.FURNACE),
            second_belt,
            Module(ModuleType.ASSEMBLER),
            Module(ModuleType.BELT),
            Module(ModuleType.DEPOT),
        )
    )


def test_base_throughput_is_belt_limited() -> None:
    assert throughput("ingot", _ingot_line(first=False, second=False)) == 1.0
    assert throughput("gear", _gear_line(first=False, second=False)) == 0.5


def test_one_diamond_does_not_remove_both_bottlenecks() -> None:
    assert throughput("ingot", _ingot_line(first=True, second=False)) == 1.0
    assert throughput("ingot", _ingot_line(first=False, second=True)) == 1.0


def test_two_diamonds_reach_maximum() -> None:
    assert throughput("ingot", _ingot_line()) == 2.0
    assert throughput("gear", _gear_line()) == 1.0


def test_max_throughput_matches_best_line() -> None:
    assert max_throughput("ingot") == 2.0
    assert max_throughput("gear") == 1.0


def test_item_mismatch_produces_zero() -> None:
    # A second furnace receives ingots, not ore, so the line stops.
    line = Series(
        (
            Module(ModuleType.MINER),
            Module(ModuleType.BELT),
            Module(ModuleType.FURNACE),
            Module(ModuleType.FURNACE),
            Module(ModuleType.DEPOT),
        )
    )
    assert throughput("ingot", line) == 0.0
    rate, item = eval_expr(line)
    assert rate == 0.0
    assert item == INGOT


def test_flow_config_rejects_non_positive_rates() -> None:
    with pytest.raises(ValueError):
        FlowConfig(belt_rate=0.0)


def test_parallel_branch_capacity_is_shared() -> None:
    line = Series(
        (
            Module(ModuleType.MINER),
            _diamond(),
            Module(ModuleType.BELT),
            Module(ModuleType.FURNACE),
            Module(ModuleType.BELT),
            Module(ModuleType.DEPOT),
        )
    )
    # The diamond removes the first belt limit, but the post-furnace belt
    # still caps the line at one item per tick.
    assert throughput("ingot", line) == 1.0


def test_parallel_output_items_must_agree() -> None:
    line = Series(
        (
            Module(ModuleType.MINER),
            Module(ModuleType.BELT),
            Module(ModuleType.FURNACE),
            Module(ModuleType.BELT),
            Parallel(
                (
                    Module(ModuleType.DEPOT),
                    Module(ModuleType.ASSEMBLER),
                )
            ),
        )
    )
    assert throughput("ingot", line) == 0.0
