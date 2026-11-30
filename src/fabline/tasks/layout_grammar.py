"""Series-parallel splitter/merger layout grammar.

This is a task-layer content grammar, not canonical world physics. A layout is
a series-parallel expression of modules:

    Module(M/B/S/J/F/A/D)
    Series(children)
    Parallel(children)

A diamond rewrite replaces a belt with a splitter, two parallel belt branches,
and a merger. The grammar preserves item flow by construction; the validator
checks target type, module budget, and split/merge arity.

The grammar is the first splitter/merger slice. A world builder and throughput
simulator are follow-ups.
"""

from __future__ import annotations

import random
from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum

TASK_ID = "factory.layout.grammar.v1"
TASK_VERSION = "0.1.0"


class ModuleType(StrEnum):
    MINER = "M"
    BELT = "B"
    SPLITTER = "S"
    MERGER = "J"
    FURNACE = "F"
    ASSEMBLER = "A"
    DEPOT = "D"


@dataclass(frozen=True)
class Module:
    kind: ModuleType


@dataclass(frozen=True)
class Series:
    children: tuple[LayoutExpr, ...]


@dataclass(frozen=True)
class Parallel:
    children: tuple[LayoutExpr, ...]


LayoutExpr = Module | Series | Parallel


@dataclass(frozen=True)
class LayoutSpec:
    target: str
    budget: int
    root: LayoutExpr

    def module_count(self) -> int:
        return count_modules(self.root)


def count_modules(expr: LayoutExpr) -> int:
    if isinstance(expr, Module):
        return 1
    return sum(count_modules(child) for child in expr.children)


def canonical(expr: LayoutExpr) -> str:
    if isinstance(expr, Module):
        return expr.kind.value
    if isinstance(expr, Series):
        return "S(" + ",".join(canonical(child) for child in expr.children) + ")"
    return "P(" + ",".join(sorted(canonical(child) for child in expr.children)) + ")"


def _modules(expr: LayoutExpr) -> Iterable[ModuleType]:
    if isinstance(expr, Module):
        yield expr.kind
        return
    for child in expr.children:
        yield from _modules(child)


def _replace_belt(
    expr: LayoutExpr,
    index: int,
    replacement: LayoutExpr,
    counter: list[int],
) -> LayoutExpr:
    if isinstance(expr, Module):
        if expr.kind is ModuleType.BELT:
            if counter[0] == index:
                counter[0] += 1
                return replacement
            counter[0] += 1
        return expr
    children: list[LayoutExpr] = []
    for child in expr.children:
        children.append(_replace_belt(child, index, replacement, counter))
    if isinstance(expr, Series):
        return Series(tuple(children))
    return Parallel(tuple(children))


def _belt_count(expr: LayoutExpr) -> int:
    return sum(1 for kind in _modules(expr) if kind is ModuleType.BELT)


def _diamond() -> LayoutExpr:
    return Series(
        (
            Module(ModuleType.SPLITTER),
            Parallel(
                (
                    Series((Module(ModuleType.BELT),)),
                    Series((Module(ModuleType.BELT),)),
                )
            ),
            Module(ModuleType.MERGER),
        )
    )


def _base(target: str) -> LayoutExpr:
    modules = [
        ModuleType.MINER,
        ModuleType.BELT,
        ModuleType.FURNACE,
        ModuleType.BELT,
    ]
    if target == "gear":
        modules.extend((ModuleType.ASSEMBLER, ModuleType.BELT))
    modules.append(ModuleType.DEPOT)
    return Series(tuple(Module(kind) for kind in modules))


def _generate_with_actions(
    seed: int,
    target: str,
    budget: int,
) -> tuple[LayoutSpec, list[tuple[str, int, int]]]:
    if target not in ("ingot", "gear"):
        raise ValueError("target must be ingot or gear")
    base = _base(target)
    if budget < count_modules(base):
        raise ValueError("budget is below the base line")
    rng = random.Random(seed * 104_729 + 211)
    current = base
    actions: list[tuple[str, int, int]] = []
    while True:
        count = count_modules(current)
        options: list[str] = []
        if count + 3 <= budget:
            options.append("diamond")
        if count + 1 <= budget:
            options.append("belt")
        if not options:
            break
        if "diamond" in options and (len(options) == 1 or rng.random() < 0.75):
            kind = "diamond"
        else:
            kind = "belt"
        belts = _belt_count(current)
        if belts == 0:
            break
        index = rng.randrange(belts)
        actions.append((kind, index, belts))
        replacement = _diamond() if kind == "diamond" else Series(
            (Module(ModuleType.BELT), Module(ModuleType.BELT))
        )
        current = _replace_belt(current, index, replacement, [0])
    return LayoutSpec(target=target, budget=budget, root=current), actions


def generate_layout(
    seed: int,
    target: str,
    budget: int,
) -> LayoutSpec:
    return _generate_with_actions(seed, target, budget)[0]


def generate_layout_with_actions(
    seed: int,
    target: str,
    budget: int,
) -> tuple[LayoutSpec, list[tuple[str, int, int]]]:
    return _generate_with_actions(seed, target, budget)


def apply_actions(
    target: str,
    budget: int,
    actions: list[tuple[str, int, int]],
) -> LayoutSpec:
    current = _base(target)
    for kind, index, belts in actions:
        if _belt_count(current) != belts:
            raise ValueError("action belt count mismatch")
        replacement = (
            _diamond()
            if kind == "diamond"
            else Series((Module(ModuleType.BELT), Module(ModuleType.BELT)))
        )
        current = _replace_belt(current, index, replacement, [0])
        if count_modules(current) > budget:
            raise ValueError("action exceeds budget")
    return LayoutSpec(target=target, budget=budget, root=current)


def validate_layout(spec: LayoutSpec) -> list[str]:
    errors: list[str] = []
    modules = list(_modules(spec.root))
    counts = {kind: modules.count(kind) for kind in ModuleType}
    if counts[ModuleType.MINER] != 1:
        errors.append("expected exactly one miner")
    if counts[ModuleType.DEPOT] != 1:
        errors.append("expected exactly one depot")
    if counts[ModuleType.FURNACE] != 1:
        errors.append("expected exactly one furnace")
    if spec.target == "gear" and counts[ModuleType.ASSEMBLER] != 1:
        errors.append("gear layout needs one assembler")
    if spec.target == "ingot" and counts[ModuleType.ASSEMBLER] != 0:
        errors.append("ingot layout must not contain an assembler")
    if counts[ModuleType.SPLITTER] != counts[ModuleType.MERGER]:
        errors.append("splitter/merger counts must match")
    if spec.module_count() > spec.budget:
        errors.append("budget exceeded")
    if spec.module_count() != len(modules):
        errors.append("module count mismatch")
    return errors


def module_counts(spec: LayoutSpec) -> dict[str, int]:
    modules = list(_modules(spec.root))
    return {
        kind.name.lower(): modules.count(kind)
        for kind in ModuleType
    }
