# mypy: ignore-errors
"""A read-only pygame view of 2D drone state."""

from __future__ import annotations

from typing import Any

import pygame

BACKGROUND = (16, 19, 25)
BOARD = (22, 26, 34)
GRID = (36, 42, 54)
PANEL = (24, 28, 37)
TEXT = (232, 236, 244)
MUTED = (150, 158, 174)
WIND = (120, 190, 235)
TARGET = (240, 196, 80)
OBSTACLE_FILL = (78, 84, 98)
OBSTACLE_EDGE = (124, 132, 150)
DEAD = (135, 140, 150)
LINK = (58, 70, 90)
GOOD = (100, 210, 140)
BAD = (230, 100, 90)
DRONE_COLORS = (
    (92, 200, 255),
    (255, 132, 190),
    (130, 220, 140),
    (255, 176, 88),
    (196, 150, 255),
    (86, 220, 214),
    (235, 228, 128),
    (238, 110, 96),
)


class DroneView:
    """Draws a drone render_state and telemetry panel. Never mutates state."""

    def __init__(
        self,
        width: float = 100.0,
        height: float = 100.0,
        *,
        board_size: int = 720,
        panel_width: int = 300,
    ) -> None:
        pygame.font.init()
        self.world_width = max(1.0, float(width))
        self.world_height = max(1.0, float(height))
        self.scale = min(
            board_size / self.world_width,
            board_size / self.world_height,
        )
        self.board_width = max(
            1, round(self.world_width * self.scale)
        )
        self.board_height = max(
            1, round(self.world_height * self.scale)
        )
        self.panel_width = panel_width
        self.width = self.board_width + self.panel_width
        self.height = max(self.board_height, 480)
        self.surface = pygame.Surface((self.width, self.height))
        self.font = pygame.font.Font(None, 24)
        self.small = pygame.font.Font(None, 18)
        self.tiny = pygame.font.Font(None, 15)

    def _to_screen(self, x: float, y: float) -> tuple[int, int]:
        return (
            round(float(x) * self.scale),
            round(self.board_height - float(y) * self.scale),
        )

    def render(
        self,
        state: dict[str, Any],
        info: dict[str, Any] | None = None,
    ) -> pygame.Surface:
        info = info or {}
        self.surface.fill(BACKGROUND)
        self._draw_board()
        self._draw_links(state)
        self._draw_obstacles(state)
        self._draw_targets(state)
        self._draw_drones(state)
        self._draw_panel(state, info)
        return self.surface

    def _draw_board(self) -> None:
        board_rect = pygame.Rect(
            0, 0, self.board_width, self.board_height
        )
        pygame.draw.rect(self.surface, BOARD, board_rect)
        step = 10.0
        x = step
        while x < self.world_width:
            sx = round(x * self.scale)
            pygame.draw.line(
                self.surface,
                GRID,
                (sx, 0),
                (sx, self.board_height),
                1,
            )
            x += step
        y = step
        while y < self.world_height:
            sy = round(self.board_height - y * self.scale)
            pygame.draw.line(
                self.surface,
                GRID,
                (0, sy),
                (self.board_width, sy),
                1,
            )
            y += step
        pygame.draw.rect(
            self.surface,
            (64, 72, 88),
            board_rect,
            2,
        )

    def _draw_links(self, state: dict[str, Any]) -> None:
        drones = list(state.get("drones", []))
        targets = list(state.get("targets", []))
        for index, drone in enumerate(drones):
            if not bool(drone.get("alive", True)):
                continue
            if index >= len(targets):
                continue
            start = self._to_screen(
                drone.get("x", 0.0), drone.get("y", 0.0)
            )
            end = self._to_screen(
                targets[index][0], targets[index][1]
            )
            pygame.draw.line(
                self.surface, LINK, start, end, 1
            )

    def _draw_obstacles(self, state: dict[str, Any]) -> None:
        for obstacle in state.get("obstacles", []):
            if len(obstacle) < 3:
                continue
            center = self._to_screen(obstacle[0], obstacle[1])
            radius = max(
                2, round(float(obstacle[2]) * self.scale)
            )
            pygame.draw.circle(
                self.surface, OBSTACLE_FILL, center, radius
            )
            pygame.draw.circle(
                self.surface,
                OBSTACLE_EDGE,
                center,
                radius,
                2,
            )

    def _draw_targets(self, state: dict[str, Any]) -> None:
        radius = max(6, round(self.scale * 0.8))
        for index, target in enumerate(
            state.get("targets", [])
        ):
            center = self._to_screen(target[0], target[1])
            pygame.draw.circle(
                self.surface, TARGET, center, radius, 2
            )
            pygame.draw.line(
                self.surface,
                TARGET,
                (center[0] - radius, center[1]),
                (center[0] + radius, center[1]),
                1,
            )
            pygame.draw.line(
                self.surface,
                TARGET,
                (center[0], center[1] - radius),
                (center[0], center[1] + radius),
                1,
            )
            label = self.tiny.render(
                f"T{index}", True, TARGET
            )
            self.surface.blit(
                label,
                (center[0] + radius + 2, center[1] - radius),
            )

    def _draw_drones(self, state: dict[str, Any]) -> None:
        radius = max(7, round(self.scale * 0.75))
        for drone in state.get("drones", []):
            drone_id = int(drone.get("id", 0))
            center = self._to_screen(
                drone.get("x", 0.0), drone.get("y", 0.0)
            )
            alive = bool(drone.get("alive", True))
            if alive:
                color = DRONE_COLORS[
                    drone_id % len(DRONE_COLORS)
                ]
                pygame.draw.circle(
                    self.surface, color, center, radius
                )
                pygame.draw.circle(
                    self.surface,
                    (14, 17, 22),
                    center,
                    radius,
                    2,
                )
                label = self.tiny.render(
                    f"D{drone_id}", True, (14, 17, 22)
                )
                rect = label.get_rect(center=center)
                self.surface.blit(label, rect)
            else:
                pygame.draw.circle(
                    self.surface,
                    (52, 56, 66),
                    center,
                    radius,
                )
                pygame.draw.line(
                    self.surface,
                    DEAD,
                    (center[0] - radius, center[1] - radius),
                    (center[0] + radius, center[1] + radius),
                    2,
                )
                pygame.draw.line(
                    self.surface,
                    DEAD,
                    (center[0] - radius, center[1] + radius),
                    (center[0] + radius, center[1] - radius),
                    2,
                )
                label = self.tiny.render(
                    f"D{drone_id} dead", True, DEAD
                )
                self.surface.blit(
                    label,
                    (center[0] + radius + 3, center[1] - radius),
                )

    def _text(
        self,
        text: str,
        x: int,
        y: int,
        *,
        font: Any | None = None,
        color: tuple[int, int, int] = TEXT,
    ) -> int:
        rendered = (font or self.small).render(
            text, True, color
        )
        self.surface.blit(rendered, (x, y))
        return rendered.get_height()

    def _draw_panel(
        self,
        state: dict[str, Any],
        info: dict[str, Any],
    ) -> None:
        panel = pygame.Rect(
            self.board_width,
            0,
            self.panel_width,
            self.height,
        )
        pygame.draw.rect(self.surface, PANEL, panel)
        pygame.draw.line(
            self.surface,
            (62, 70, 86),
            (self.board_width, 0),
            (self.board_width, self.height),
            2,
        )
        x = self.board_width + 16
        y = 16
        y += self._text(
            "FABLINE — drone", x, y, font=self.font
        ) + 8
        mode = str(info.get("mode", "view"))
        label = str(info.get("label", ""))
        y += self._text(
            f"mode: {mode}", x, y, color=MUTED
        ) + 4
        if label:
            y += self._text(
                f"source: {label}", x, y, color=MUTED
            ) + 4
        policy = str(info.get("policy", ""))
        if policy:
            y += self._text(
                f"policy: {policy}", x, y, color=MUTED
            ) + 4
        drones = list(state.get("drones", []))
        alive = sum(
            1
            for drone in drones
            if bool(drone.get("alive", True))
        )
        targets = list(state.get("targets", []))
        wind = state.get("wind", [0.0, 0.0])
        y += 10
        y += self._text(
            f"tick: {state.get('tick', 0)}", x, y
        ) + 4
        y += self._text(
            f"drones alive: {alive}/{len(drones)}", x, y
        ) + 4
        y += self._text(
            f"targets: {len(targets)}", x, y
        ) + 4
        y += self._text(
            f"wind: ({float(wind[0]):.2f}, "
            f"{float(wind[1]):.2f})",
            x,
            y,
        ) + 4
        done = bool(state.get("done", False))
        success = bool(state.get("success", False))
        status = (
            "success"
            if success
            else ("done" if done else "running")
        )
        status_color = (
            GOOD
            if success
            else (BAD if done else MUTED)
        )
        y += self._text(
            f"status: {status}", x, y, color=status_color
        ) + 4
        position = info.get("position")
        if position is not None:
            y += self._text(
                f"step: {position[0]}/{position[1]}",
                x,
                y,
                color=MUTED,
            ) + 4
        speed = info.get("speed")
        if speed is not None:
            y += self._text(
                f"speed: {float(speed):.1f} tps",
                x,
                y,
                color=MUTED,
            ) + 4
        if bool(info.get("paused", False)):
            y += self._text(
                "PAUSED", x, y, color=TARGET
            ) + 4
        message = str(info.get("message", ""))
        if message:
            y += 8
            y += self._text(
                message, x, y, color=TARGET
            ) + 4
        self._draw_wind_arrow(wind)
        controls = list(
            info.get("controls")
            or (
                "Space pause · N step · +/- speed",
                "R reset · Esc quit",
            )
        )
        footer_y = (
            self.height - 18 * len(controls) - 14
        )
        for offset, line in enumerate(controls):
            self._text(
                str(line),
                x,
                footer_y + offset * 18,
                color=MUTED,
                font=self.tiny,
            )

    def _draw_wind_arrow(self, wind: list[float] | tuple[float, float]) -> None:
        wx = float(wind[0])
        wy = float(wind[1])
        if abs(wx) < 1e-9 and abs(wy) < 1e-9:
            return
        center_x = self.board_width + self.panel_width - 54
        center_y = self.height - 130
        scale = 24.0 / max(1e-9, max(abs(wx), abs(wy)))
        end_x = round(center_x + wx * scale)
        end_y = round(center_y - wy * scale)
        pygame.draw.circle(
            self.surface,
            (44, 52, 66),
            (center_x, center_y),
            34,
            1,
        )
        pygame.draw.line(
            self.surface,
            WIND,
            (center_x, center_y),
            (end_x, end_y),
            3,
        )
        pygame.draw.circle(
            self.surface, WIND, (end_x, end_y), 4
        )


def render_drone_frame(
    state: dict[str, Any],
    *,
    board_size: int = 720,
    panel_width: int = 300,
    info: dict[str, Any] | None = None,
) -> pygame.Surface:
    view = DroneView(
        float(state.get("width", 100.0)),
        float(state.get("height", 100.0)),
        board_size=board_size,
        panel_width=panel_width,
    )
    return view.render(state, info)
