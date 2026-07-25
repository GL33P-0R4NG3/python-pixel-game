import pygame

from src.config import load_config
from src.dungeon import TILE_COLORS, Dungeon, Position
from src.map import MAP_ROOM_COLORS, Direction, generate_map
from src.player import Player


class Game:
    def __init__(self) -> None:
        self.config = load_config()
        pygame.init()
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
        self.dungeon = self._build_current_dungeon()
        self.player.position = self._entry_position_from(direction.opposite)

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
        spacing = 3
        margin = 16
        discovered_rooms = self.player.discovered_rooms
        min_x = min(position.x for position in discovered_rooms)
        max_x = max(position.x for position in discovered_rooms)
        min_y = min(position.y for position in discovered_rooms)
        max_y = max(position.y for position in discovered_rooms)
        minimap_columns = max_x - min_x + 1
        minimap_rows = max_y - min_y + 1
        minimap_width = minimap_columns * tile_size + (minimap_columns - 1) * spacing
        minimap_height = minimap_rows * tile_size + (minimap_rows - 1) * spacing
        start_x = self.config.screen_width - minimap_width - margin
        start_y = self.config.screen_height - minimap_height - margin

        for room_position in discovered_rooms:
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
