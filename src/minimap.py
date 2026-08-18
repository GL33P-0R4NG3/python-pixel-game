from dataclasses import dataclass

import pygame

from src.coordinates import Direction, RoomPosition
from src.dungeon_layout import DungeonLayout
from src.theme import (
    MINIMAP_BACKGROUND_COLOR,
    MINIMAP_CONNECTION_COLOR,
    MINIMAP_CURRENT_ROOM_COLOR,
    MINIMAP_INDICATOR_COLOR,
    ROOM_COLORS,
)


@dataclass(slots=True)
class Minimap:
    """Track and draw a fixed-size view of the player's discovered rooms."""

    center: RoomPosition
    size: int = 5

    def update(
        self,
        current_room: RoomPosition,
        discovered_rooms: frozenset[RoomPosition],
    ) -> None:
        """Move the view only when discovered rooms no longer fit inside it."""

        min_x = min(room.x for room in discovered_rooms)
        max_x = max(room.x for room in discovered_rooms)
        min_y = min(room.y for room in discovered_rooms)
        max_y = max(room.y for room in discovered_rooms)
        self.center = RoomPosition(
            self._axis_center(current_room.x, self.center.x, min_x, max_x),
            self._axis_center(current_room.y, self.center.y, min_y, max_y),
        )

    def visible_connections(
        self,
        layout: DungeonLayout,
        discovered_rooms: frozenset[RoomPosition],
    ) -> set[tuple[RoomPosition, Direction]]:
        """Return visible doors whose two rooms have both been discovered."""

        min_x, max_x, min_y, max_y = self.bounds
        connections: set[tuple[RoomPosition, Direction]] = set()

        for room_position in discovered_rooms:
            if not self._is_visible(room_position):
                continue
            # Checking only east and south draws every bidirectional connection
            # once instead of drawing the same doorway from both rooms.
            for direction in (Direction.EAST, Direction.SOUTH):
                neighbor = room_position.neighbor(direction)
                if (
                    direction in layout.exits_for(room_position)
                    and neighbor in discovered_rooms
                    and min_x <= neighbor.x <= max_x
                    and min_y <= neighbor.y <= max_y
                ):
                    connections.add((room_position, direction))
        return connections

    @property
    def bounds(self) -> tuple[int, int, int, int]:
        radius = self.size // 2
        return (
            self.center.x - radius,
            self.center.x + radius,
            self.center.y - radius,
            self.center.y + radius,
        )

    def draw(
        self,
        surface: pygame.Surface,
        layout: DungeonLayout,
        current_room: RoomPosition,
        discovered_rooms: frozenset[RoomPosition],
    ) -> None:
        """Draw discovered rooms, connections, and off-screen indicators."""

        tile_size = 12
        spacing = 5
        margin = 16
        panel_padding = 12
        min_x, max_x, min_y, max_y = self.bounds
        minimap_size = self.size * tile_size + (self.size - 1) * spacing
        panel_size = minimap_size + panel_padding * 2
        panel_x = surface.get_width() - panel_size - margin
        panel_y = surface.get_height() - panel_size - margin
        start_x = panel_x + panel_padding
        start_y = panel_y + panel_padding

        panel = pygame.Surface((panel_size, panel_size), pygame.SRCALPHA)
        panel.fill(MINIMAP_BACKGROUND_COLOR)
        surface.blit(panel, (panel_x, panel_y))

        self._draw_connections(
            surface,
            layout,
            discovered_rooms,
            start_x,
            start_y,
            tile_size,
            spacing,
        )

        for room_position in discovered_rooms:
            if not self._is_visible(room_position):
                continue
            room_type = layout.room_type_at(room_position)
            if room_type is None:
                continue
            rect = pygame.Rect(
                start_x + (room_position.x - min_x) * (tile_size + spacing),
                start_y + (room_position.y - min_y) * (tile_size + spacing),
                tile_size,
                tile_size,
            )
            pygame.draw.rect(surface, ROOM_COLORS[room_type], rect)
            if room_position == current_room:
                pygame.draw.rect(surface, MINIMAP_CURRENT_ROOM_COLOR, rect, 2)

        self._draw_indicators(
            surface,
            discovered_rooms,
            panel_x,
            panel_y,
            panel_size,
        )

    def _axis_center(
        self,
        current_coordinate: int,
        center_coordinate: int,
        minimum: int,
        maximum: int,
    ) -> int:
        radius = self.size // 2
        discovered_size = maximum - minimum + 1

        # Keep the initial center while everything fits. Once it does not, clamp
        # the player-following center so empty space is not shown unnecessarily.
        if discovered_size <= self.size:
            lowest_center = maximum - radius
            highest_center = minimum + radius
            return max(lowest_center, min(center_coordinate, highest_center))
        return max(minimum + radius, min(current_coordinate, maximum - radius))

    def _is_visible(self, position: RoomPosition) -> bool:
        min_x, max_x, min_y, max_y = self.bounds
        return min_x <= position.x <= max_x and min_y <= position.y <= max_y

    def _draw_connections(
        self,
        surface: pygame.Surface,
        layout: DungeonLayout,
        discovered_rooms: frozenset[RoomPosition],
        start_x: int,
        start_y: int,
        tile_size: int,
        spacing: int,
    ) -> None:
        min_x, _, min_y, _ = self.bounds
        for room_position, direction in self.visible_connections(
            layout,
            discovered_rooms,
        ):
            room_x = start_x + (room_position.x - min_x) * (tile_size + spacing)
            room_y = start_y + (room_position.y - min_y) * (tile_size + spacing)
            if direction is Direction.EAST:
                connection_x = room_x + tile_size
                connection_y = room_y + (tile_size - spacing) // 2
            else:
                connection_x = room_x + (tile_size - spacing) // 2
                connection_y = room_y + tile_size
            pygame.draw.rect(
                surface,
                MINIMAP_CONNECTION_COLOR,
                pygame.Rect(connection_x, connection_y, spacing, spacing),
            )

    def _draw_indicators(
        self,
        surface: pygame.Surface,
        discovered_rooms: frozenset[RoomPosition],
        panel_x: int,
        panel_y: int,
        panel_size: int,
    ) -> None:
        # Indicators appear only when a discovered room lies beyond an edge of
        # the currently visible minimap window.
        min_x, max_x, min_y, max_y = self.bounds
        center_x = panel_x + panel_size // 2
        center_y = panel_y + panel_size // 2
        indicators = (
            (
                any(room.y < min_y for room in discovered_rooms),
                [(center_x, panel_y + 3), (center_x - 4, panel_y + 9), (center_x + 4, panel_y + 9)],
            ),
            (
                any(room.y > max_y for room in discovered_rooms),
                [
                    (center_x, panel_y + panel_size - 3),
                    (center_x - 4, panel_y + panel_size - 9),
                    (center_x + 4, panel_y + panel_size - 9),
                ],
            ),
            (
                any(room.x < min_x for room in discovered_rooms),
                [(panel_x + 3, center_y), (panel_x + 9, center_y - 4), (panel_x + 9, center_y + 4)],
            ),
            (
                any(room.x > max_x for room in discovered_rooms),
                [
                    (panel_x + panel_size - 3, center_y),
                    (panel_x + panel_size - 9, center_y - 4),
                    (panel_x + panel_size - 9, center_y + 4),
                ],
            ),
        )
        for is_visible, points in indicators:
            if is_visible:
                pygame.draw.polygon(surface, MINIMAP_INDICATOR_COLOR, points)
