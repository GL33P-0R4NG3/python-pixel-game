from pygame import Color

from src.dungeon_layout import RoomType
from src.room import TileType

BACKGROUND_COLOR = Color(12, 10, 18, 255)
GRID_LINE_COLOR = Color(20, 18, 28, 255)
PLAYER_COLOR = Color(105, 220, 160, 255)

TILE_COLORS: dict[TileType, Color] = {
    TileType.FLOOR: Color(34, 31, 45, 255),
    TileType.WALL: Color(82, 72, 102, 255),
    TileType.DOOR: Color(151, 116, 74, 255),
}

ROOM_COLORS: dict[RoomType, Color] = {
    RoomType.START: Color(105, 220, 160, 255),
    RoomType.NORMAL: Color(80, 76, 96, 255),
    RoomType.TREASURE: Color(235, 195, 80, 255),
    RoomType.TRAP: Color(210, 90, 90, 255),
    RoomType.BOSS: Color(170, 70, 210, 255),
}

MINIMAP_BACKGROUND_COLOR = Color(12, 10, 18, 180)
MINIMAP_CONNECTION_COLOR = Color(151, 116, 74, 255)
MINIMAP_CURRENT_ROOM_COLOR = Color(255, 255, 255, 255)
MINIMAP_INDICATOR_COLOR = Color(235, 195, 80, 255)
