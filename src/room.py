from enum import Enum

from src.coordinates import Direction, TilePosition


class TileType(Enum):
    """The movement and rendering role of a tile inside a room."""

    FLOOR = "floor"
    WALL = "wall"
    DOOR = "door"


class Room:
    """The immutable geometry and exits of the player's current room."""

    def __init__(
        self,
        width: int,
        height: int,
        exits: set[Direction] | frozenset[Direction] = frozenset(),
    ) -> None:
        if width < 3 or height < 3:
            raise ValueError("Room dimensions must be at least three tiles.")

        self._width = width
        self._height = height
        self._exits = frozenset(exits)
        self._wall_positions = frozenset(self._build_walls())

    @property
    def width(self) -> int:
        return self._width

    @property
    def height(self) -> int:
        return self._height

    @property
    def exits(self) -> frozenset[Direction]:
        return self._exits

    @property
    def wall_positions(self) -> frozenset[TilePosition]:
        return self._wall_positions

    def tile_type_at(self, position: TilePosition) -> TileType:
        """Return the semantic tile type used by movement and rendering."""

        if any(position in self._door_positions(direction) for direction in self.exits):
            return TileType.DOOR
        if position in self.wall_positions:
            return TileType.WALL
        return TileType.FLOOR

    def can_walk(self, position: TilePosition) -> bool:
        """Return whether the player may occupy a tile inside this room."""

        return self._contains(position) and self.tile_type_at(position) is not TileType.WALL

    def can_leave(self, position: TilePosition, direction: Direction) -> bool:
        """Return whether moving outward crosses a configured doorway."""

        return (
            direction in self.exits
            and position in self._door_positions(direction)
            and not self._contains(position.moved(direction))
        )

    def entry_position(self, entrance: Direction) -> TilePosition:
        """Return the doorway tile used when entering from one side."""

        if entrance is Direction.NORTH:
            return TilePosition(self.width // 2, 0)
        if entrance is Direction.SOUTH:
            return TilePosition(self.width // 2, self.height - 1)
        if entrance is Direction.WEST:
            return TilePosition(0, self.height // 2)
        return TilePosition(self.width - 1, self.height // 2)

    def _contains(self, position: TilePosition) -> bool:
        return 0 <= position.x < self.width and 0 <= position.y < self.height

    def _build_walls(self) -> set[TilePosition]:
        # Outer walls establish the collision boundary. Door tiles are removed
        # only for configured exits after the room's internal obstacles exist.
        walls = {
            TilePosition(x, y)
            for x in range(self.width)
            for y in (0, self.height - 1)
        }
        walls.update(
            TilePosition(x, y)
            for y in range(self.height)
            for x in (0, self.width - 1)
        )

        for x in range(6, min(16, self.width - 1)):
            if self.height > 7:
                walls.add(TilePosition(x, 6))
        if self.width > 21:
            for y in range(9, min(16, self.height - 1)):
                walls.add(TilePosition(20, y))
        if self.height > 13:
            for x in range(23, min(28, self.width - 1)):
                walls.add(TilePosition(x, 12))

        for direction in self.exits:
            walls.difference_update(self._door_positions(direction))
        return walls

    def _door_positions(self, direction: Direction) -> set[TilePosition]:
        center_x = self.width // 2
        center_y = self.height // 2

        if direction is Direction.NORTH:
            return {TilePosition(x, 0) for x in range(center_x - 1, center_x + 2)}
        if direction is Direction.SOUTH:
            return {
                TilePosition(x, self.height - 1)
                for x in range(center_x - 1, center_x + 2)
            }
        if direction is Direction.WEST:
            return {TilePosition(0, y) for y in range(center_y - 1, center_y + 2)}
        return {
            TilePosition(self.width - 1, y)
            for y in range(center_y - 1, center_y + 2)
        }
