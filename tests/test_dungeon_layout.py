import pytest

from src.coordinates import Direction, RoomPosition
from src.dungeon_layout import (
    DungeonLayout,
    RoomType,
    generate_dungeon_layout,
)


def test_generated_dungeon_has_required_special_rooms() -> None:
    layout = generate_dungeon_layout(room_count=10, seed=1)

    assert {
        RoomType.START,
        RoomType.BOSS,
        RoomType.TREASURE,
        RoomType.TRAP,
    } <= layout.room_types


def test_generated_dungeon_uses_requested_room_count() -> None:
    layout = generate_dungeon_layout(room_count=15, seed=1)

    assert layout.room_count == 15


def test_generated_dungeon_rooms_are_reachable() -> None:
    layout = generate_dungeon_layout(room_count=12, seed=1)
    visited = {layout.start_position}
    rooms_to_visit = [layout.start_position]

    while rooms_to_visit:
        position = rooms_to_visit.pop()
        for direction in layout.exits_for(position):
            neighbor = position.neighbor(direction)
            if neighbor not in visited:
                visited.add(neighbor)
                rooms_to_visit.append(neighbor)

    assert visited == set(layout.room_positions)


def test_generated_dungeon_exits_are_bidirectional() -> None:
    layout = generate_dungeon_layout(room_count=12, seed=1)

    for position in layout.room_positions:
        for direction in layout.exits_for(position):
            neighbor = position.neighbor(direction)
            assert direction.opposite in layout.exits_for(neighbor)


def test_dungeon_rejects_one_way_exit() -> None:
    start = RoomPosition(0, 0)
    neighbor = RoomPosition(1, 0)

    with pytest.raises(ValueError, match="bidirectional"):
        DungeonLayout(
            rooms={start: RoomType.START, neighbor: RoomType.NORMAL},
            connections={start: {Direction.EAST}, neighbor: set()},
        )


def test_dungeon_requires_enough_rooms_for_special_types() -> None:
    with pytest.raises(ValueError, match="at least four"):
        generate_dungeon_layout(room_count=3, seed=1)
