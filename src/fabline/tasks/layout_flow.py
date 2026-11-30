"""Static series-parallel flow model for splitter/merger layouts.

This is a task-layer throughput proxy, not `FactoryWorld` physics. Module
capacities are fixed; diamonds can bypass belt bottlenecks and raise output.

Item flow:
  miner -> ore -> furnace -> ingot -> assembler -> gear -> depot
"""

from __future__ import annotations

from dataclasses import dataclass

from fabline.tasks.layout_grammar import (
    LayoutExpr,
    Module,
    ModuleType,
    Parallel,
)

ORE = "ore"
INGOT = "ingot"
GEAR = "gear"


@dataclass(frozen=True)
class FlowConfig:
    miner_rate: float = 2.0
    belt_rate: float = 1.0
    splitter_rate: float = 2.0
    merger_rate: float = 2.0
    furnace_rate: float = 2.0
    assembler_rate: float = 1.0
    assembler_input_per_output: float = 2.0
    depot_rate: float = 2.0

    def __post_init__(self) -> None:
        for name, value in self.__dict__.items():
            if value <= 0:
                raise ValueError(f"{name} must be positive")


def _module(
    kind: ModuleType,
    rate: float,
    item: str,
    cfg: FlowConfig,
) -> tuple[float, str]:
    if kind is ModuleType.MINER:
        return cfg.miner_rate, ORE
    if kind is ModuleType.BELT:
        return min(rate, cfg.belt_rate), item
    if kind is ModuleType.SPLITTER:
        return min(rate, cfg.splitter_rate), item
    if kind is ModuleType.MERGER:
        return min(rate, cfg.merger_rate), item
    if kind is ModuleType.FURNACE:
        if item != ORE:
            return 0.0, item
        return min(rate, cfg.furnace_rate), INGOT
    if kind is ModuleType.ASSEMBLER:
        if item != INGOT:
            return 0.0, item
        output = rate / cfg.assembler_input_per_output
        return min(output, cfg.assembler_rate), GEAR
    if kind is ModuleType.DEPOT:
        return min(rate, cfg.depot_rate), item
    raise ValueError(f"unknown module {kind}")


def _eval_parallel(
    expr: Parallel,
    rate: float,
    item: str,
    cfg: FlowConfig,
) -> tuple[float, str]:
    if not expr.children:
        return 0.0, item
    share = rate / len(expr.children)
    outputs: list[float] = []
    output_items: set[str] = set()
    for child in expr.children:
        child_rate, child_item = eval_expr(child, share, item, cfg)
        outputs.append(child_rate)
        output_items.add(child_item)
    if len(output_items) != 1:
        return 0.0, item
    return min(sum(outputs), cfg.merger_rate), output_items.pop()


def eval_expr(
    expr: LayoutExpr,
    rate: float = 0.0,
    item: str = ORE,
    cfg: FlowConfig | None = None,
) -> tuple[float, str]:
    cfg = cfg or FlowConfig()
    if isinstance(expr, Module):
        return _module(expr.kind, rate, item, cfg)
    if isinstance(expr, Parallel):
        return _eval_parallel(expr, rate, item, cfg)
    # Series: scan for split-diamond patterns S (Parallel) J.
    current_rate = rate
    current_item = item
    index = 0
    while index < len(expr.children):
        child = expr.children[index]
        branch = expr.children[index + 1] if index + 1 < len(expr.children) else None
        close = expr.children[index + 2] if index + 2 < len(expr.children) else None
        if (
            isinstance(child, Module)
            and child.kind is ModuleType.SPLITTER
            and isinstance(branch, Parallel)
            and isinstance(close, Module)
            and close.kind is ModuleType.MERGER
        ):
            current_rate = min(current_rate, cfg.splitter_rate)
            current_rate, current_item = _eval_parallel(
                branch, current_rate, current_item, cfg
            )
            index += 3
            continue
        current_rate, current_item = eval_expr(
            child, current_rate, current_item, cfg
        )
        index += 1
    return current_rate, current_item


def max_throughput(target: str, cfg: FlowConfig | None = None) -> float:
    """Best possible output for a target, ignoring layout bottlenecks."""
    cfg = cfg or FlowConfig()
    ingot_rate = min(cfg.miner_rate, cfg.furnace_rate)
    if target == "ingot":
        return min(ingot_rate, cfg.depot_rate)
    if target == "gear":
        gear_rate = min(
            ingot_rate / cfg.assembler_input_per_output,
            cfg.assembler_rate,
        )
        return min(gear_rate, cfg.depot_rate)
    raise ValueError("target must be ingot or gear")


def throughput(
    spec_target: str,
    expr: LayoutExpr,
    cfg: FlowConfig | None = None,
) -> float:
    rate, item = eval_expr(expr, cfg=cfg)
    desired = GEAR if spec_target == "gear" else INGOT
    if item != desired:
        return 0.0
    return rate
