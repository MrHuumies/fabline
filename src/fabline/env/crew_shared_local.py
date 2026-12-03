"""Local-view Phase 2 wrapper for the shared repair bay.

Target status and progress are observable only when a crew is within a radius;
distances from a crew that cannot see the target are zeroed. The action and
reward contracts are unchanged. A full-view assigned policy is an oracle, not a
local baseline.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from fabline.env.crew_shared_sequential import (
    N_CREWS,
    SharedSequentialCrewConfig,
    SharedSequentialCrewEnv,
)
from fabline.worlds.factory.config import FactoryConfig

SHARED_LOCAL_TASK_ID = "factory.power.crew-shared-local.v1"
SHARED_LOCAL_TASK_VERSION = "0.1.0"


@dataclass(frozen=True)
class SharedLocalCrewConfig(SharedSequentialCrewConfig):
    radius: int = 10

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.radius < 1:
            raise ValueError("radius must be positive")


class LocalViewSharedCrewEnv(SharedSequentialCrewEnv):
    def __init__(
        self,
        config: FactoryConfig,
        crew: SharedLocalCrewConfig | None = None,
    ) -> None:
        self.local_crew = crew or SharedLocalCrewConfig()
        self.radius = self.local_crew.radius
        super().__init__(config, self.local_crew)

    def visible(self, crew_index: int, target_index: int) -> bool:
        return (
            self.distance(
                self.positions[crew_index],
                self.targets[target_index],
            )
            <= self.radius
        )

    def known(self, target_index: int) -> bool:
        return any(
            self.visible(crew_index, target_index)
            for crew_index in range(N_CREWS)
        )

    def known_targets(self) -> list[int]:
        return [
            target_index
            for target_index in range(len(self.targets))
            if self.known(target_index)
        ]

    def observe(self) -> np.ndarray:
        observation = super().observe().copy()
        start = 2 + 2 * N_CREWS
        for target_index in range(len(self.targets)):
            base = start + target_index * 5
            if not self.known(target_index):
                observation[base : base + 5] = 0.0
                continue
            for crew_index in range(N_CREWS):
                if not self.visible(crew_index, target_index):
                    observation[base + 1 + crew_index] = 0.0
        return observation
