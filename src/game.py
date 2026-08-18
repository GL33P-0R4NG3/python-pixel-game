import pygame

from src.config import load_config
from src.coordinates import Direction, RoomPosition, TilePosition
from src.dungeon_layout import generate_dungeon_layout
from src.minimap import Minimap
from src.player import Player
from src.room import Room
from src.theme import (
    BACKGROUND_COLOR,
    GRID_LINE_COLOR,
    PLAYER_COLOR,
    TILE_COLORS,
)


class Game:
    """Coordinate input, domain state, and rendering for the running game."""

    KEY_REPEAT_DELAY = 500
    KEY_REPEAT_INTERVAL = 150

    def __init__(self) -> None:
        self.config = load_config()
        pygame.init()
        pygame.key.set_repeat(self.KEY_REPEAT_DELAY, self.KEY_REPEAT_INTERVAL)
        pygame.display.set_caption("Pixel Dungeon")
        self.screen = pygame.display.set_mode(
            (self.config.screen_width, self.config.screen_height)
        )
        self.clock = pygame.time.Clock()
        self.dungeon_layout = generate_dungeon_layout(
            room_count=self.config.room_count
        )
        self.player = Player(
            position=TilePosition(
                self.config.grid_width // 2,
                self.config.grid_height // 2,
            ),
            room_position=self.dungeon_layout.start_position,
        )
        self.minimap = Minimap(center=self.player.room_position)
        self.room = self._build_current_room()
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
            return

        directions_by_key = {
            pygame.K_w: Direction.NORTH,
            pygame.K_UP: Direction.NORTH,
            pygame.K_s: Direction.SOUTH,
            pygame.K_DOWN: Direction.SOUTH,
            pygame.K_a: Direction.WEST,
            pygame.K_LEFT: Direction.WEST,
            pygame.K_d: Direction.EAST,
            pygame.K_RIGHT: Direction.EAST,
        }
        direction = directions_by_key.get(key)
        if direction is not None:
            self._move_player(direction)

    def _move_player(self, direction: Direction) -> None:
        # A doorway is still a normal walkable tile. The room transition occurs
        # on the following step, when movement would leave the room boundary.
        if self.player.move(direction, self.room):
            return
        if self.room.can_leave(self.player.position, direction):
            self._enter_neighboring_room(direction)

    def _enter_neighboring_room(self, direction: Direction) -> None:
        """Enter the connected room and place the player at its matching door."""

        next_room_position = self.player.room_position.neighbor(direction)
        next_room = self._build_room_at(next_room_position)
        entry_position = next_room.entry_position(direction.opposite)
        self.player.enter_room(next_room_position, entry_position)
        self.room = next_room
        self.minimap.update(
            self.player.room_position,
            self.player.discovered_rooms,
        )

    def _build_current_room(self) -> Room:
        return self._build_room_at(self.player.room_position)

    def _build_room_at(self, room_position: RoomPosition) -> Room:
        return Room(
            self.config.grid_width,
            self.config.grid_height,
            exits=self.dungeon_layout.exits_for(room_position),
        )

    def _draw(self) -> None:
        self.screen.fill(BACKGROUND_COLOR)
        self._draw_room()
        self._draw_player()
        self.minimap.draw(
            self.screen,
            self.dungeon_layout,
            self.player.room_position,
            self.player.discovered_rooms,
        )
        pygame.display.flip()

    def _draw_room(self) -> None:
        for y in range(self.room.height):
            for x in range(self.room.width):
                position = TilePosition(x, y)
                rect = pygame.Rect(
                    x * self.config.tile_size,
                    y * self.config.tile_size,
                    self.config.tile_size,
                    self.config.tile_size,
                )
                pygame.draw.rect(
                    self.screen,
                    TILE_COLORS[self.room.tile_type_at(position)],
                    rect,
                )
                pygame.draw.rect(self.screen, GRID_LINE_COLOR, rect, 1)

    def _draw_player(self) -> None:
        padding = 5
        rect = pygame.Rect(
            self.player.position.x * self.config.tile_size + padding,
            self.player.position.y * self.config.tile_size + padding,
            self.config.tile_size - padding * 2,
            self.config.tile_size - padding * 2,
        )
        pygame.draw.rect(self.screen, PLAYER_COLOR, rect)
