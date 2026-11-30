"""Opt-in splitter/merger routing settings.

The default is disabled so the frozen world, action space, observations, and
hashes stay unchanged. The mechanic is item-level: one held item, two splitter
outputs, and a merger that accepts from any side.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class JunctionConfig:
    enabled: bool = False
    splitter_side: str = "clockwise"
    splitter_policy: str = "alternate"
    junction_capacity: int = 1

    def __post_init__(self) -> None:
        if self.splitter_side not in ("clockwise", "counterclockwise"):
            raise ValueError(
                "splitter_side must be clockwise or counterclockwise"
            )
        if self.splitter_policy != "alternate":
            raise ValueError("splitter_policy must be alternate")
        if self.junction_capacity != 1:
            raise ValueError("junction_capacity must be 1 in v1")
