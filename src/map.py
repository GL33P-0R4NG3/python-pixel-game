from dataclasses import dataclass
from enum import Enum
from math import sqrt
from random import Random


class Direction(Enum):
    NORTH = (0, -1)
    SOUTH = (0, 1)
    WEST = (-1, 0)
    EAST = (1, 0)

    @property
    def delta(self) -> tuple[int, int]:
        return self.value

    @property
    def opposite(self) -> "Direction":
        opposites = {
            Direction.NORTH: Direction.SOUTH,
            Direction.SOUTH: Direction.NORTH,
            Direction.WEST: Direction.EAST,
            Direction.EAST: Direction.WEST,
        }
        return opposites[self]


class RoomType(Enum):
    EMPTY = 0
    START = 1
    NORMAL = 2
    TREASURE = 3
    TRAP = 4
    BOSS = 5

MAP_ROOM_COLORS = [
    (18, 16, 24),       # EMPTY
    (105, 220, 160),    # START
    (80, 76, 96),       # NORMAL
    (235, 195, 80),     # TREASURE
    (210, 90, 90),      # TRAP
    (170, 70, 210),     # BOSS
]


@dataclass(frozen=True)
class RoomPosition:
    x: int
    y: int

    def neighbor(self, direction: Direction) -> "RoomPosition":
        delta_x, delta_y = direction.delta
        return RoomPosition(self.x + delta_x, self.y + delta_y)


class Map:
    def __init__(
        self,
        rooms: dict[RoomPosition, RoomType],
        connections: dict[RoomPosition, set[Direction]] | None = None,
    ) -> None:
        self.rooms = rooms
        self.connections = connections or {
            position: set()
            for position in rooms
        }

    @property
    def start_position(self) -> RoomPosition:
        for position, room_type in self.rooms.items():
            if room_type == RoomType.START:
                return position

        raise ValueError("Floor plan has no start room.")

    def room_type_at(self, position: RoomPosition) -> RoomType:
        return self.rooms.get(position, RoomType.EMPTY)

    def exits_for(self, position: RoomPosition) -> set[Direction]:
        return self.connections.get(position, set()).copy()

    @property
    def min_x(self) -> int:
        return min(position.x for position in self.rooms)

    @property
    def max_x(self) -> int:
        return max(position.x for position in self.rooms)

    @property
    def min_y(self) -> int:
        return min(position.y for position in self.rooms)

    @property
    def max_y(self) -> int:
        return max(position.y for position in self.rooms)


def generate_map(room_count: int = 10, seed: int | None = None) -> Map:
    if room_count < 4:
        raise ValueError("Floor plan needs at least 4 rooms.")

    random = Random(seed)
    start = RoomPosition(0, 0)
    rooms = {start: RoomType.START}
    connections = {start: set()}
    current_position = start
    path_length = min(room_count - 1, _main_path_length(room_count))

    for _ in range(path_length):
        if not _empty_directions(rooms, current_position):
            current_position = _random_expandable_room(random, rooms)

        direction = _random_empty_direction(random, rooms, current_position)
        next_position = current_position.neighbor(direction)

        rooms[next_position] = RoomType.NORMAL
        connections[next_position] = set()
        _connect_rooms(connections, current_position, direction)
        current_position = next_position

    _add_branch_rooms(
        random,
        rooms,
        connections,
        target_count=room_count,
    )
    boss_position = _farthest_normal_room_from_start(rooms, start)
    rooms[boss_position] = RoomType.BOSS
    _replace_random_normal_room(random, rooms, RoomType.TREASURE)
    _replace_random_normal_room(random, rooms, RoomType.TRAP)

    return Map(rooms, connections)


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

    if directions:
        return directions[0]

    raise ValueError("No empty neighboring room position found.")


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
        if any(position.neighbor(direction) not in rooms for direction in Direction)
    ]

    return random.choice(expandable_rooms)


def _connect_rooms(
    connections: dict[RoomPosition, set[Direction]],
    position: RoomPosition,
    direction: Direction,
) -> None:
    neighbor = position.neighbor(direction)
    connections.setdefault(position, set()).add(direction)
    connections.setdefault(neighbor, set()).add(direction.opposite)


def _replace_random_normal_room(
    random: Random,
    rooms: dict[RoomPosition, RoomType],
    replacement: RoomType,
) -> None:
    normal_rooms = [
        position
        for position, room_type in rooms.items()
        if room_type == RoomType.NORMAL
    ]

    if normal_rooms:
        rooms[random.choice(normal_rooms)] = replacement


def _farthest_normal_room_from_start(
    rooms: dict[RoomPosition, RoomType],
    start: RoomPosition,
) -> RoomPosition:
    normal_rooms = [
        position
        for position, room_type in rooms.items()
        if room_type == RoomType.NORMAL
    ]

    return max(
        normal_rooms,
        key=lambda position: abs(position.x - start.x) + abs(position.y - start.y),
    )
