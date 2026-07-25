from dataclasses import dataclass

from dungeon import Dungeon, Position
from map import RoomPosition


@dataclass
class Player:
    position: Position
    room_position: RoomPosition

    def move(self, delta_x: int, delta_y: int, dungeon: Dungeon) -> None:
        next_position = Position(
            self.position.x + delta_x,
            self.position.y + delta_y,
        )

        if dungeon.is_walkable(next_position):
            self.position = next_position
