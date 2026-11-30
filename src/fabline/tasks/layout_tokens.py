"""Token serialization and parsing for layout expressions."""

from __future__ import annotations

from fabline.tasks.layout_grammar import (
    LayoutExpr,
    Module,
    ModuleType,
    Parallel,
    Series,
)

SERIES_OPEN = "("
SERIES_CLOSE = ")"
PARALLEL_OPEN = "["
PARALLEL_CLOSE = "]"
EOS = "X"
MODULE_TOKENS = {kind.value: kind for kind in ModuleType}
TOKENS = (
    SERIES_OPEN,
    SERIES_CLOSE,
    PARALLEL_OPEN,
    PARALLEL_CLOSE,
    EOS,
    *MODULE_TOKENS,
)


def to_tokens(expr: LayoutExpr) -> list[str]:
    if isinstance(expr, Module):
        return [expr.kind.value]
    if isinstance(expr, Series):
        tokens = [SERIES_OPEN]
        for child in expr.children:
            tokens.extend(to_tokens(child))
        tokens.append(SERIES_CLOSE)
        return tokens
    tokens = [PARALLEL_OPEN]
    for child in expr.children:
        tokens.extend(to_tokens(child))
    tokens.append(PARALLEL_CLOSE)
    return tokens


def parse_tokens(tokens: list[str]) -> LayoutExpr:
    position = 0

    def parse_expr() -> LayoutExpr:
        nonlocal position
        if position >= len(tokens):
            raise ValueError("unexpected end of tokens")
        token = tokens[position]
        position += 1
        if token in MODULE_TOKENS:
            return Module(MODULE_TOKENS[token])
        if token == SERIES_OPEN:
            children: list[LayoutExpr] = []
            while position < len(tokens) and tokens[position] != SERIES_CLOSE:
                children.append(parse_expr())
            if position >= len(tokens):
                raise ValueError("missing series close")
            position += 1
            if not children:
                raise ValueError("empty series")
            return Series(tuple(children))
        if token == PARALLEL_OPEN:
            children = []
            while position < len(tokens) and tokens[position] != PARALLEL_CLOSE:
                children.append(parse_expr())
            if position >= len(tokens):
                raise ValueError("missing parallel close")
            position += 1
            if len(children) < 2:
                raise ValueError("parallel needs two children")
            return Parallel(tuple(children))
        raise ValueError(f"unexpected token {token!r}")

    root = parse_expr()
    if position != len(tokens):
        raise ValueError("trailing tokens")
    return root
