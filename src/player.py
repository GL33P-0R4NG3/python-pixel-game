from dataclasses import dataclass, field

from src.dungeon import Dungeon, Position
from src.map import RoomPosition


@dataclass
class Player:
    position: Position
    room_position: RoomPosition
    discovered_rooms: set[RoomPosition] = field(default_factory=set)

    def __post_init__(self) -> None:
        self.discovered_rooms.add(self.room_position)

    def move(self, delta_x: int, delta_y: int, dungeon: Dungeon) -> None:
        next_position = Position(
            self.position.x + delta_x,
            self.position.y + delta_y,
        )

        if dungeon.is_walkable(next_position):
            self.position = next_position

    def enter_room(self, room_position: RoomPosition) -> None:
        self.room_position = room_position
        self.discovered_rooms.add(room_position)
