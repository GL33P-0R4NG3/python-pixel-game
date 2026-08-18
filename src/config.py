import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class GameConfig:
    """User-configurable display, timing, and dungeon-generation settings."""

    screen_width: int
    screen_height: int
    fps: int
    tile_size: int
    room_count: int

    @property
    def grid_width(self) -> int:
        return self.screen_width // self.tile_size

    @property
    def grid_height(self) -> int:
        return self.screen_height // self.tile_size


def load_config() -> GameConfig:
    """Load settings relative to the project rather than the launch directory."""

    settings_path = Path(__file__).resolve().parent.parent / "settings.json"

    with settings_path.open("r", encoding="utf-8") as settings_file:
        settings = json.load(settings_file)

    return GameConfig(
        screen_width=settings["screen_width"],
        screen_height=settings["screen_height"],
        fps=settings["fps"],
        tile_size=settings["tile_size"],
        room_count=settings["room_count"],
    )
