from dataclasses import dataclass
from enum import Enum


class Direction(Enum):
    """A cardinal direction shared by tile movement and room connections."""

    NORTH = (0, -1)
    SOUTH = (0, 1)
    WEST = (-1, 0)
    EAST = (1, 0)

    @property
    def delta(self) -> tuple[int, int]:
        return self.value

    @property
    def opposite(self) -> "Direction":
        opposites = {
            Direction.NORTH: Direction.SOUTH,
            Direction.SOUTH: Direction.NORTH,
            Direction.WEST: Direction.EAST,
            Direction.EAST: Direction.WEST,
        }
        return opposites[self]


@dataclass(frozen=True, slots=True)
class TilePosition:
    """A position on the tile grid inside one room."""

    x: int
    y: int

    def moved(self, direction: Direction) -> "TilePosition":
        delta_x, delta_y = direction.delta
        return TilePosition(self.x + delta_x, self.y + delta_y)


@dataclass(frozen=True, slots=True)
class RoomPosition:
    """A room's position in the overall dungeon layout."""

    x: int
    y: int

    def neighbor(self, direction: Direction) -> "RoomPosition":
        delta_x, delta_y = direction.delta
        return RoomPosition(self.x + delta_x, self.y + delta_y)
