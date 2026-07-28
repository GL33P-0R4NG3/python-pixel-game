import pytest

from src.dungeon import Dungeon, Position
from src.game import Game
from src.map import Direction, Map, RoomPosition, RoomType, generate_map
from src.player import Player


def test_player_moves_to_walkable_tile() -> None:
    dungeon = Dungeon(width=10, height=10)
    player = Player(Position(3, 3), RoomPosition(2, 2))

    player.move(1, 0, dungeon)

    assert player.position == Position(4, 3)


def test_player_cannot_move_through_wall() -> None:
    dungeon = Dungeon(width=10, height=10)
    player = Player(Position(1, 1), RoomPosition(2, 2))

    player.move(-1, 0, dungeon)

    assert player.position == Position(1, 1)


def test_dungeon_opens_three_tile_door_for_exit() -> None:
    dungeon = Dungeon(width=11, height=11, exits={Direction.NORTH})

    assert dungeon.is_walkable(Position(4, 0))
    assert dungeon.is_walkable(Position(5, 0))
    assert dungeon.is_walkable(Position(6, 0))
    assert not dungeon.is_walkable(Position(3, 0))


def test_map_has_required_special_rooms() -> None:
    map_ = generate_map(room_count=10, seed=1)
    room_types = set(map_.rooms.values())

    assert RoomType.START in room_types
    assert RoomType.BOSS in room_types
    assert RoomType.TREASURE in room_types
    assert RoomType.TRAP in room_types


def test_map_start_has_at_least_one_exit() -> None:
    map_ = generate_map(room_count=10, seed=1)

    assert map_.exits_for(map_.start_position)


def test_generated_map_rooms_are_reachable() -> None:
    map_ = generate_map(room_count=12, seed=1)
    visited = {map_.start_position}
    rooms_to_visit = [map_.start_position]

    while rooms_to_visit:
        room_position = rooms_to_visit.pop()

        for direction in map_.exits_for(room_position):
            neighbor = room_position.neighbor(direction)

            if neighbor not in visited:
                visited.add(neighbor)
                rooms_to_visit.append(neighbor)

    assert visited == set(map_.rooms)


def test_generated_map_doors_are_bidirectional() -> None:
    map_ = generate_map(room_count=12, seed=1)

    for room_position in map_.rooms:
        for direction in map_.exits_for(room_position):
            neighbor = room_position.neighbor(direction)

            assert direction.opposite in map_.exits_for(neighbor)


def test_generated_map_uses_requested_room_count() -> None:
    map_ = generate_map(room_count=15, seed=1)

    assert len(map_.rooms) == 15


def test_map_requires_enough_rooms_for_special_room_types() -> None:
    with pytest.raises(ValueError):
        generate_map(room_count=3, seed=1)


def test_player_tracks_map_room_position() -> None:
    player = Player(Position(3, 3), RoomPosition(2, 2))
    next_room = player.room_position.neighbor(Direction.EAST)

    player.enter_room(next_room)

    assert player.room_position == RoomPosition(3, 2)


def test_player_starts_with_only_current_room_discovered() -> None:
    start_room = RoomPosition(2, 2)
    player = Player(Position(3, 3), start_room)

    assert player.discovered_rooms == {start_room}


def test_player_remembers_discovered_rooms() -> None:
    start_room = RoomPosition(2, 2)
    next_room = start_room.neighbor(Direction.EAST)
    player = Player(Position(3, 3), start_room)

    player.enter_room(next_room)

    assert player.discovered_rooms == {start_room, next_room}


def test_minimap_stays_still_while_discovered_rooms_fit() -> None:
    game = Game.__new__(Game)
    game.player = Player(Position(3, 3), RoomPosition(0, 0))
    game.minimap_center = game.player.room_position

    for _ in range(2):
        next_room = game.player.room_position.neighbor(Direction.EAST)
        game.player.enter_room(next_room)
        game._update_minimap_view()

    assert game.minimap_center == RoomPosition(0, 0)


def test_minimap_follows_player_without_scrolling_past_discovered_rooms() -> None:
    game = Game.__new__(Game)
    game.player = Player(Position(3, 3), RoomPosition(0, 0))
    game.minimap_center = game.player.room_position

    for _ in range(6):
        next_room = game.player.room_position.neighbor(Direction.EAST)
        game.player.enter_room(next_room)
        game._update_minimap_view()

    assert game.minimap_center == RoomPosition(4, 0)

    for expected_center_x in (4, 4, 3):
        next_room = game.player.room_position.neighbor(Direction.WEST)
        game.player.enter_room(next_room)
        game._update_minimap_view()

        assert game.minimap_center.x == expected_center_x


def test_minimap_connects_only_rooms_with_doors() -> None:
    start = RoomPosition(0, 0)
    connected_room = RoomPosition(1, 0)
    disconnected_room = RoomPosition(0, 1)
    game = Game.__new__(Game)
    game.map = Map(
        rooms={
            start: RoomType.START,
            connected_room: RoomType.NORMAL,
            disconnected_room: RoomType.NORMAL,
        },
        connections={
            start: {Direction.EAST},
            connected_room: {Direction.WEST},
            disconnected_room: set(),
        },
    )
    discovered_rooms = {start, connected_room, disconnected_room}

    connections = game._visible_minimap_connections(
        discovered_rooms,
        min_x=-2,
        max_x=2,
        min_y=-2,
        max_y=2,
    )

    assert connections == [(start, Direction.EAST)]
