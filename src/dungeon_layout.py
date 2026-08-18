from enum import Enum
from math import sqrt
from random import Random

from src.coordinates import Direction, RoomPosition


class RoomType(Enum):
    """The gameplay role assigned to a generated room."""

    START = "start"
    NORMAL = "normal"
    TREASURE = "treasure"
    TRAP = "trap"
    BOSS = "boss"


class DungeonLayout:
    """Rooms and the explicit door connections between them.

    Neighboring coordinates do not automatically share a door. A connection
    must exist in both directions so movement cannot become one-way by mistake.
    """

    def __init__(
        self,
        rooms: dict[RoomPosition, RoomType],
        connections: dict[RoomPosition, set[Direction]],
    ) -> None:
        if not rooms:
            raise ValueError("Dungeon layout needs at least one room.")

        start_rooms = [
            position
            for position, room_type in rooms.items()
            if room_type is RoomType.START
        ]
        if len(start_rooms) != 1:
            raise ValueError("Dungeon layout needs exactly one start room.")

        self._rooms = rooms.copy()
        self._connections = {
            position: set(connections.get(position, set()))
            for position in rooms
        }
        self._validate_connections()

    @property
    def start_position(self) -> RoomPosition:
        return next(
            position
            for position, room_type in self._rooms.items()
            if room_type is RoomType.START
        )

    @property
    def room_positions(self) -> frozenset[RoomPosition]:
        return frozenset(self._rooms)

    @property
    def room_types(self) -> frozenset[RoomType]:
        return frozenset(self._rooms.values())

    @property
    def room_count(self) -> int:
        return len(self._rooms)

    def room_type_at(self, position: RoomPosition) -> RoomType | None:
        return self._rooms.get(position)

    def exits_for(self, position: RoomPosition) -> frozenset[Direction]:
        return frozenset(self._connections.get(position, set()))

    def _validate_connections(self) -> None:
        for position, directions in self._connections.items():
            for direction in directions:
                neighbor = position.neighbor(direction)
                if neighbor not in self._rooms:
                    raise ValueError("Dungeon exit points to a missing room.")
                if direction.opposite not in self._connections.get(neighbor, set()):
                    raise ValueError("Dungeon exits must be bidirectional.")


def generate_dungeon_layout(
    room_count: int = 10,
    seed: int | None = None,
) -> DungeonLayout:
    """Generate a connected dungeon with the required special room types."""

    if room_count < 4:
        raise ValueError("Dungeon layout needs at least four rooms.")

    random = Random(seed)
    start = RoomPosition(0, 0)
    rooms = {start: RoomType.START}
    connections = {start: set()}
    current_position = start
    path_length = min(room_count - 1, _main_path_length(room_count))

    # Build a longer path first so the boss can be placed meaningfully far from
    # the start. Remaining rooms are then attached as branches.
    for _ in range(path_length):
        if not _empty_directions(rooms, current_position):
            current_position = _random_expandable_room(random, rooms)

        direction = _random_empty_direction(random, rooms, current_position)
        next_position = current_position.neighbor(direction)
        rooms[next_position] = RoomType.NORMAL
        connections[next_position] = set()
        _connect_rooms(connections, current_position, direction)
        current_position = next_position

    _add_branch_rooms(random, rooms, connections, room_count)
    boss_position = _farthest_normal_room_from_start(rooms, start)
    rooms[boss_position] = RoomType.BOSS
    _replace_random_normal_room(random, rooms, RoomType.TREASURE)
    _replace_random_normal_room(random, rooms, RoomType.TRAP)

    return DungeonLayout(rooms, connections)


def _add_branch_rooms(
    random: Random,
    rooms: dict[RoomPosition, RoomType],
    connections: dict[RoomPosition, set[Direction]],
    target_count: int,
) -> None:
    while len(rooms) < target_count:
        position = _random_expandable_room(random, rooms)
        direction = _random_empty_direction(random, rooms, position)
        neighbor = position.neighbor(direction)
        rooms[neighbor] = RoomType.NORMAL
        connections[neighbor] = set()
        _connect_rooms(connections, position, direction)


def _main_path_length(room_count: int) -> int:
    return max(3, round(sqrt(room_count) * 1.5))


def _random_empty_direction(
    random: Random,
    rooms: dict[RoomPosition, RoomType],
    position: RoomPosition,
) -> Direction:
    directions = _empty_directions(rooms, position)
    random.shuffle(directions)
    if not directions:
        raise ValueError("No empty neighboring room position found.")
    return directions[0]


def _empty_directions(
    rooms: dict[RoomPosition, RoomType],
    position: RoomPosition,
) -> list[Direction]:
    return [
        direction
        for direction in Direction
        if position.neighbor(direction) not in rooms
    ]


def _random_expandable_room(
    random: Random,
    rooms: dict[RoomPosition, RoomType],
) -> RoomPosition:
    expandable_rooms = [
        position
        for position in rooms
        if _empty_directions(rooms, position)
    ]
    return random.choice(expandable_rooms)


def _connect_rooms(
    connections: dict[RoomPosition, set[Direction]],
    position: RoomPosition,
    direction: Direction,
) -> None:
    neighbor = position.neighbor(direction)
    connections[position].add(direction)
    connections[neighbor].add(direction.opposite)


def _replace_random_normal_room(
    random: Random,
    rooms: dict[RoomPosition, RoomType],
    replacement: RoomType,
) -> None:
    normal_rooms = [
        position
        for position, room_type in rooms.items()
        if room_type is RoomType.NORMAL
    ]
    rooms[random.choice(normal_rooms)] = replacement


def _farthest_normal_room_from_start(
    rooms: dict[RoomPosition, RoomType],
    start: RoomPosition,
) -> RoomPosition:
    normal_rooms = [
        position
        for position, room_type in rooms.items()
        if room_type is RoomType.NORMAL
    ]
    return max(
        normal_rooms,
        key=lambda position: abs(position.x - start.x) + abs(position.y - start.y),
    )
