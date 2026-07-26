from dataclasses import dataclass

from src.map import Direction

TILE_COLORS = {
    "background": (12, 10, 18),
    "floor": (34, 31, 45),
    "wall": (82, 72, 102),
    "door": (151, 116, 74),
    "grid_line": (20, 18, 28),
    "player": (105, 220, 160),
    "minimap_background": (12, 10, 18, 180),
    "minimap_connection": (151, 116, 74),
    "minimap_current_room": (255, 255, 255),
    "minimap_indicator": (235, 195, 80),
}


@dataclass(frozen=True)
class Position:
    x: int
    y: int


class Dungeon:
    def __init__(
        self,
        width: int,
        height: int,
        exits: set[Direction] | None = None,
    ) -> None:
        self.width = width
        self.height = height
        self.exits = exits or set()
        self.wall_positions = self._build_walls()

    def is_walkable(self, position: Position) -> bool:
        return (
            0 <= position.x < self.width
            and 0 <= position.y < self.height
            and position not in self.wall_positions
        )

    def is_door_tile(self, position: Position, direction: Direction) -> bool:
        return position in self._door_positions(direction)

    def _build_walls(self) -> set[Position]:
        walls: set[Position] = set()

        for x in range(self.width):
            walls.add(Position(x, 0))
            walls.add(Position(x, self.height - 1))

        for y in range(self.height):
            walls.add(Position(0, y))
            walls.add(Position(self.width - 1, y))

        for x in range(6, min(16, self.width - 1)):
            if self.height > 7:
                walls.add(Position(x, 6))

        if self.width > 21:
            for y in range(9, min(16, self.height - 1)):
                walls.add(Position(20, y))

        if self.height > 13:
            for x in range(23, min(28, self.width - 1)):
                walls.add(Position(x, 12))

        for direction in self.exits:
            walls.difference_update(self._door_positions(direction))

        return walls

    def _door_positions(self, direction: Direction) -> set[Position]:
        center_x = self.width // 2
        center_y = self.height // 2

        if direction == Direction.NORTH:
            return {Position(x, 0) for x in range(center_x - 1, center_x + 2)}

        if direction == Direction.SOUTH:
            return {
                Position(x, self.height - 1)
                for x in range(center_x - 1, center_x + 2)
            }

        if direction == Direction.WEST:
            return {Position(0, y) for y in range(center_y - 1, center_y + 2)}

        return {
            Position(self.width - 1, y)
            for y in range(center_y - 1, center_y + 2)
        }
