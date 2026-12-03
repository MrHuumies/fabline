"""Phase 2c per-crew observations with a one-report channel."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from fabline.env.crew_shared_local import (
    LocalViewSharedCrewEnv,
    SharedLocalCrewConfig,
)
from fabline.env.crew_shared_sequential import N_CREWS
from fabline.harness.crew_shared_sequential import _nearest_target

SHARED_REPORT_TASK_ID = "factory.power.crew-shared-report.v1"
SHARED_REPORT_TASK_VERSION = "0.1.0"


@dataclass(frozen=True)
class SharedReportCrewConfig(SharedLocalCrewConfig):
    pass


class ReportChannelSharedCrewEnv(LocalViewSharedCrewEnv):
    def __init__(
        self,
        config: Any,
        crew: SharedReportCrewConfig | None = None,
    ) -> None:
        self.reports: list[int | None] = [None, None, None]
        super().__init__(config, crew or SharedReportCrewConfig())

    def _update_reports(self) -> None:
        for crew_index in range(N_CREWS):
            visible = [
                target_index
                for target_index in range(len(self.targets))
                if self.visible(crew_index, target_index)
            ]
            failed = [
                target_index
                for target_index in visible
                if self.targets[target_index].failed
            ]
            candidates = failed or visible
            self.reports[crew_index] = (
                _nearest_target(self, crew_index, candidates)
                if candidates
                else None
            )

    def known(self, target_index: int) -> bool:
        return target_index in self.reports

    def known_targets(self) -> list[int]:
        return sorted(
            {
                target_index
                for target_index in self.reports
                if target_index is not None
            }
        )

    def _overlay(self, observation: np.ndarray) -> np.ndarray:
        observation = observation.copy()
        start = 2 + 2 * N_CREWS
        scale = max(1, self.world.state.width + self.world.state.height)
        for target_index in range(len(self.targets)):
            base = start + target_index * 5
            if target_index not in self.reports:
                observation[base : base + 5] = 0.0
                continue
            target = self.targets[target_index]
            observation[base] = 1.0 if target.failed else 0.0
            for crew_index in range(N_CREWS):
                observation[base + 1 + crew_index] = (
                    self.distance(
                        self.positions[crew_index], target
                    )
                    / scale
                )
            observation[base + 4] = (
                self.repair_progress[target_index]
                / max(1, self.crew.repair_ticks)
            )
        return observation

    def reset(
        self, seed: int = 0
    ) -> tuple[np.ndarray, dict[str, Any]]:
        self.reports = [None, None, None]
        observation, info = super().reset(seed)
        self._update_reports()
        info["reports"] = list(self.reports)
        return self._overlay(observation), info

    def clone(self) -> ReportChannelSharedCrewEnv:
        base = super().clone()
        clone = object.__new__(ReportChannelSharedCrewEnv)
        clone.__dict__ = dict(base.__dict__)
        clone.local_crew = self.local_crew
        clone.radius = self.radius
        clone.reports = list(self.reports)
        return clone

    def step(
        self, action: tuple[int, int, int] | int
    ) -> tuple[np.ndarray, float, bool, bool, dict[str, Any]]:
        observation, reward, terminated, truncated, info = super().step(
            action
        )
        self._update_reports()
        info["reports"] = list(self.reports)
        return (
            self._overlay(observation),
            reward,
            terminated,
            truncated,
            info,
        )
