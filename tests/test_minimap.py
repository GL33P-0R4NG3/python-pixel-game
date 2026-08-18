from src.coordinates import Direction, RoomPosition
from src.dungeon_layout import DungeonLayout, RoomType
from src.minimap import Minimap


def test_minimap_stays_still_while_discovered_rooms_fit() -> None:
    start = RoomPosition(0, 0)
    minimap = Minimap(center=start)

    minimap.update(
        current_room=RoomPosition(2, 0),
        discovered_rooms=frozenset(
            {RoomPosition(0, 0), RoomPosition(1, 0), RoomPosition(2, 0)}
        ),
    )

    assert minimap.center == start


def test_minimap_follows_player_without_scrolling_past_discovered_rooms() -> None:
    minimap = Minimap(center=RoomPosition(0, 0))
    discovered = frozenset(RoomPosition(x, 0) for x in range(7))

    minimap.update(RoomPosition(6, 0), discovered)

    assert minimap.center == RoomPosition(4, 0)


def test_minimap_connects_only_rooms_with_doors() -> None:
    start = RoomPosition(0, 0)
    connected = RoomPosition(1, 0)
    disconnected = RoomPosition(0, 1)
    layout = DungeonLayout(
        rooms={
            start: RoomType.START,
            connected: RoomType.NORMAL,
            disconnected: RoomType.NORMAL,
        },
        connections={
            start: {Direction.EAST},
            connected: {Direction.WEST},
            disconnected: set(),
        },
    )
    minimap = Minimap(center=start)

    connections = minimap.visible_connections(
        layout,
        frozenset({start, connected, disconnected}),
    )

    assert connections == {(start, Direction.EAST)}
