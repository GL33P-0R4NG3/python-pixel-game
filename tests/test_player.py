from src.coordinates import Direction, RoomPosition, TilePosition
from src.player import Player
from src.room import Room


def test_player_moves_to_walkable_tile() -> None:
    player = Player(TilePosition(3, 3), RoomPosition(0, 0))

    moved = player.move(Direction.EAST, Room(width=10, height=10))

    assert moved
    assert player.position == TilePosition(4, 3)


def test_player_cannot_move_through_wall() -> None:
    player = Player(TilePosition(1, 1), RoomPosition(0, 0))

    moved = player.move(Direction.WEST, Room(width=10, height=10))

    assert not moved
    assert player.position == TilePosition(1, 1)


def test_player_tracks_visited_rooms() -> None:
    start = RoomPosition(0, 0)
    next_room = start.neighbor(Direction.EAST)
    player = Player(TilePosition(3, 3), start)

    player.enter_room(next_room, TilePosition(0, 5))

    assert player.room_position == next_room
    assert player.position == TilePosition(0, 5)
    assert player.discovered_rooms == frozenset({start, next_room})
