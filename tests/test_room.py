import pytest

from src.coordinates import Direction, TilePosition
from src.room import Room, TileType


def test_room_opens_three_tile_door_for_exit() -> None:
    room = Room(width=11, height=11, exits={Direction.NORTH})

    assert room.tile_type_at(TilePosition(4, 0)) is TileType.DOOR
    assert room.tile_type_at(TilePosition(5, 0)) is TileType.DOOR
    assert room.tile_type_at(TilePosition(6, 0)) is TileType.DOOR
    assert room.tile_type_at(TilePosition(3, 0)) is TileType.WALL


def test_room_allows_leaving_only_through_configured_exit() -> None:
    north_door = TilePosition(5, 0)
    room = Room(width=11, height=11, exits={Direction.NORTH})

    assert room.can_leave(north_door, Direction.NORTH)
    assert not room.can_leave(north_door, Direction.WEST)


def test_room_rejects_invalid_dimensions() -> None:
    with pytest.raises(ValueError, match="at least three"):
        Room(width=2, height=10)


def test_room_state_cannot_be_mutated_through_returned_collections() -> None:
    room = Room(width=11, height=11, exits={Direction.NORTH})

    with pytest.raises(AttributeError):
        room.exits.add(Direction.SOUTH)
