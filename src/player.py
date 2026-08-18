from dataclasses import dataclass, field

from src.coordinates import Direction, RoomPosition, TilePosition
from src.room import Room


@dataclass(slots=True)
class Player:
    """Mutable player location and room-discovery state."""

    position: TilePosition
    room_position: RoomPosition
    _discovered_rooms: set[RoomPosition] = field(
        default_factory=set,
        init=False,
        repr=False,
    )

    def __post_init__(self) -> None:
        self._discovered_rooms.add(self.room_position)

    @property
    def discovered_rooms(self) -> frozenset[RoomPosition]:
        return frozenset(self._discovered_rooms)

    def move(self, direction: Direction, room: Room) -> bool:
        """Move one tile when possible and report whether movement succeeded."""

        next_position = self.position.moved(direction)
        if room.can_walk(next_position):
            self.position = next_position
            return True
        return False

    def enter_room(
        self,
        room_position: RoomPosition,
        entry_position: TilePosition,
    ) -> None:
        """Move into a room and remember it as discovered."""

        self.room_position = room_position
        self.position = entry_position
        self._discovered_rooms.add(room_position)
