import pygame

from src.config import load_config
from src.dungeon import TILE_COLORS, Dungeon, Position
from src.map import MAP_ROOM_COLORS, Direction, RoomPosition, generate_map
from src.player import Player


class Game:
    MINIMAP_SIZE = 5
    KEY_REPEAT_DELAY = 500
    KEY_REPEAT_INTERVAL = 150

    def __init__(self) -> None:
        self.config = load_config()
        pygame.init()
        pygame.key.set_repeat(
            self.KEY_REPEAT_DELAY,
            self.KEY_REPEAT_INTERVAL,
        )
        pygame.display.set_caption("Pixel Dungeon")
        self.screen = pygame.display.set_mode(
            (self.config.screen_width, self.config.screen_height)
        )
        self.clock = pygame.time.Clock()
        self.map = generate_map(room_count=self.config.room_count)
        self.player = Player(
            position=Position(
                self.config.grid_width // 2,
                self.config.grid_height // 2,
            ),
            room_position=self.map.start_position,
        )
        self.minimap_center = self.player.room_position
        self.dungeon = self._build_current_dungeon()
        self.is_running = True

    def run(self) -> None:
        while self.is_running:
            self._handle_events()
            self._draw()
            self.clock.tick(self.config.fps)

        pygame.quit()

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.is_running = False
            elif event.type == pygame.KEYDOWN:
                self._handle_keydown(event.key)

    def _handle_keydown(self, key: int) -> None:
        if key in (pygame.K_ESCAPE, pygame.K_q):
            self.is_running = False
        elif key in (pygame.K_w, pygame.K_UP):
            self._try_move_player(0, -1, Direction.NORTH)
        elif key in (pygame.K_s, pygame.K_DOWN):
            self._try_move_player(0, 1, Direction.SOUTH)
        elif key in (pygame.K_a, pygame.K_LEFT):
            self._try_move_player(-1, 0, Direction.WEST)
        elif key in (pygame.K_d, pygame.K_RIGHT):
            self._try_move_player(1, 0, Direction.EAST)

    def _try_move_player(
        self,
        delta_x: int,
        delta_y: int,
        direction: Direction,
    ) -> None:
        next_position = Position(
            self.player.position.x + delta_x,
            self.player.position.y + delta_y,
        )

        if self.dungeon.is_walkable(next_position):
            self.player.position = next_position
        elif self._is_leaving_room(next_position, direction):
            self._change_room(direction)

    def _is_leaving_room(self, next_position: Position, direction: Direction) -> bool:
        is_outside = not (
            0 <= next_position.x < self.dungeon.width
            and 0 <= next_position.y < self.dungeon.height
        )

        return (
            is_outside
            and direction in self.dungeon.exits
            and self.dungeon.is_door_tile(self.player.position, direction)
        )

    def _change_room(self, direction: Direction) -> None:
        next_room_position = self.player.room_position.neighbor(direction)
        self.player.enter_room(next_room_position)
        self._update_minimap_view()
        self.dungeon = self._build_current_dungeon()
        self.player.position = self._entry_position_from(direction.opposite)

    def _update_minimap_view(self) -> None:
        discovered_rooms = self.player.discovered_rooms
        min_x = min(room.x for room in discovered_rooms)
        max_x = max(room.x for room in discovered_rooms)
        min_y = min(room.y for room in discovered_rooms)
        max_y = max(room.y for room in discovered_rooms)
        self.minimap_center = RoomPosition(
            self._minimap_axis_center(
                self.player.room_position.x,
                self.minimap_center.x,
                min_x,
                max_x,
            ),
            self._minimap_axis_center(
                self.player.room_position.y,
                self.minimap_center.y,
                min_y,
                max_y,
            ),
        )

    def _minimap_axis_center(
        self,
        player_coordinate: int,
        current_center: int,
        minimum: int,
        maximum: int,
    ) -> int:
        radius = self.MINIMAP_SIZE // 2
        discovered_size = maximum - minimum + 1

        if discovered_size <= self.MINIMAP_SIZE:
            lowest_center = maximum - radius
            highest_center = minimum + radius
            return max(lowest_center, min(current_center, highest_center))

        lowest_center = minimum + radius
        highest_center = maximum - radius
        return max(lowest_center, min(player_coordinate, highest_center))

    def _minimap_bounds(self) -> tuple[int, int, int, int]:
        radius = self.MINIMAP_SIZE // 2
        return (
            self.minimap_center.x - radius,
            self.minimap_center.x + radius,
            self.minimap_center.y - radius,
            self.minimap_center.y + radius,
        )

    def _build_current_dungeon(self) -> Dungeon:
        return Dungeon(
            self.config.grid_width,
            self.config.grid_height,
            exits=self.map.exits_for(self.player.room_position),
        )

    def _entry_position_from(self, direction: Direction) -> Position:
        if direction == Direction.NORTH:
            return Position(self.config.grid_width // 2, 1)

        if direction == Direction.SOUTH:
            return Position(self.config.grid_width // 2, self.config.grid_height - 2)

        if direction == Direction.WEST:
            return Position(1, self.config.grid_height // 2)

        return Position(self.config.grid_width - 2, self.config.grid_height // 2)

    def _draw(self) -> None:
        self.screen.fill(TILE_COLORS["background"])
        self._draw_dungeon()
        self._draw_player()
        self._draw_minimap()
        pygame.display.flip()

    def _draw_dungeon(self) -> None:
        for y in range(self.dungeon.height):
            for x in range(self.dungeon.width):
                position = Position(x, y)
                color = self._tile_color(position)
                rect = pygame.Rect(
                    x * self.config.tile_size,
                    y * self.config.tile_size,
                    self.config.tile_size,
                    self.config.tile_size,
                )
                pygame.draw.rect(self.screen, color, rect)
                pygame.draw.rect(self.screen, TILE_COLORS["grid_line"], rect, 1)

    def _tile_color(self, position: Position) -> tuple[int, int, int]:
        if position in self.dungeon.wall_positions:
            return TILE_COLORS["wall"]

        for direction in self.dungeon.exits:
            if self.dungeon.is_door_tile(position, direction):
                return TILE_COLORS["door"]

        return TILE_COLORS["floor"]

    def _draw_player(self) -> None:
        padding = 5
        rect = pygame.Rect(
            self.player.position.x * self.config.tile_size + padding,
            self.player.position.y * self.config.tile_size + padding,
            self.config.tile_size - padding * 2,
            self.config.tile_size - padding * 2,
        )
        pygame.draw.rect(self.screen, TILE_COLORS["player"], rect)

    def _draw_minimap(self) -> None:
        tile_size = 12
        spacing = 5
        margin = 16
        panel_padding = 12
        discovered_rooms = self.player.discovered_rooms
        min_x, max_x, min_y, max_y = self._minimap_bounds()
        minimap_size = (
            self.MINIMAP_SIZE * tile_size
            + (self.MINIMAP_SIZE - 1) * spacing
        )
        panel_size = minimap_size + panel_padding * 2
        panel_x = self.config.screen_width - panel_size - margin
        panel_y = self.config.screen_height - panel_size - margin
        panel = pygame.Surface((panel_size, panel_size), pygame.SRCALPHA)
        panel.fill(TILE_COLORS["minimap_background"])
        self.screen.blit(panel, (panel_x, panel_y))
        start_x = panel_x + panel_padding
        start_y = panel_y + panel_padding

        self._draw_minimap_connections(
            discovered_rooms,
            min_x,
            max_x,
            min_y,
            max_y,
            start_x,
            start_y,
            tile_size,
            spacing,
        )

        for room_position in discovered_rooms:
            if not (
                min_x <= room_position.x <= max_x
                and min_y <= room_position.y <= max_y
            ):
                continue

            room_type = self.map.room_type_at(room_position)
            color = MAP_ROOM_COLORS[room_type.value]
            rect = pygame.Rect(
                start_x + (room_position.x - min_x) * (tile_size + spacing),
                start_y + (room_position.y - min_y) * (tile_size + spacing),
                tile_size,
                tile_size,
            )
            pygame.draw.rect(self.screen, color, rect)

            if room_position == self.player.room_position:
                pygame.draw.rect(
                    self.screen,
                    TILE_COLORS["minimap_current_room"],
                    rect,
                    2,
                )

        self._draw_minimap_indicators(
            discovered_rooms,
            panel_x,
            panel_y,
            panel_size,
            min_x,
            max_x,
            min_y,
            max_y,
        )

    def _draw_minimap_connections(
        self,
        discovered_rooms: set[RoomPosition],
        min_x: int,
        max_x: int,
        min_y: int,
        max_y: int,
        start_x: int,
        start_y: int,
        tile_size: int,
        spacing: int,
    ) -> None:
        for room_position, direction in self._visible_minimap_connections(
            discovered_rooms,
            min_x,
            max_x,
            min_y,
            max_y,
        ):
            room_x = start_x + (room_position.x - min_x) * (tile_size + spacing)
            room_y = start_y + (room_position.y - min_y) * (tile_size + spacing)

            if direction == Direction.EAST:
                connection_x = room_x + tile_size
                connection_y = room_y + (tile_size - spacing) // 2
            else:
                connection_x = room_x + (tile_size - spacing) // 2
                connection_y = room_y + tile_size

            pygame.draw.rect(
                self.screen,
                TILE_COLORS["minimap_connection"],
                pygame.Rect(connection_x, connection_y, spacing, spacing),
            )

    def _visible_minimap_connections(
        self,
        discovered_rooms: set[RoomPosition],
        min_x: int,
        max_x: int,
        min_y: int,
        max_y: int,
    ) -> list[tuple[RoomPosition, Direction]]:
        visible_connections = []

        for room_position in discovered_rooms:
            if not (
                min_x <= room_position.x <= max_x
                and min_y <= room_position.y <= max_y
            ):
                continue

            for direction in (Direction.EAST, Direction.SOUTH):
                neighbor = room_position.neighbor(direction)

                if (
                    direction in self.map.exits_for(room_position)
                    and neighbor in discovered_rooms
                    and min_x <= neighbor.x <= max_x
                    and min_y <= neighbor.y <= max_y
                ):
                    visible_connections.append((room_position, direction))

        return visible_connections

    def _draw_minimap_indicators(
        self,
        discovered_rooms: set[RoomPosition],
        panel_x: int,
        panel_y: int,
        panel_size: int,
        min_x: int,
        max_x: int,
        min_y: int,
        max_y: int,
    ) -> None:
        center_x = panel_x + panel_size // 2
        center_y = panel_y + panel_size // 2
        color = TILE_COLORS["minimap_indicator"]
        indicators = {
            Direction.NORTH: (
                any(room.y < min_y for room in discovered_rooms),
                [
                    (center_x, panel_y + 3),
                    (center_x - 4, panel_y + 9),
                    (center_x + 4, panel_y + 9),
                ],
            ),
            Direction.SOUTH: (
                any(room.y > max_y for room in discovered_rooms),
                [
                    (center_x, panel_y + panel_size - 3),
                    (center_x - 4, panel_y + panel_size - 9),
                    (center_x + 4, panel_y + panel_size - 9),
                ],
            ),
            Direction.WEST: (
                any(room.x < min_x for room in discovered_rooms),
                [
                    (panel_x + 3, center_y),
                    (panel_x + 9, center_y - 4),
                    (panel_x + 9, center_y + 4),
                ],
            ),
            Direction.EAST: (
                any(room.x > max_x for room in discovered_rooms),
                [
                    (panel_x + panel_size - 3, center_y),
                    (panel_x + panel_size - 9, center_y - 4),
                    (panel_x + panel_size - 9, center_y + 4),
                ],
            ),
        }

        for is_visible, points in indicators.values():
            if is_visible:
                pygame.draw.polygon(self.screen, color, points)
