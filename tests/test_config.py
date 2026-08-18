from src.config import GameConfig


def test_grid_dimensions_update_when_tile_size_changes() -> None:
    config = GameConfig(
        screen_width=1280,
        screen_height=720,
        fps=60,
        tile_size=40,
        room_count=30,
    )

    config.tile_size = 20

    assert config.grid_width == 64
    assert config.grid_height == 36
