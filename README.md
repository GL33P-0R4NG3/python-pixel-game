# Pixel Dungeon

A small tile-based roguelite prototype built with Python and pygame-ce.

## Setup

Using Conda:

```bash
conda create --name python-game python=3.12 pip
conda activate python-game
python -m pip install --upgrade "pip>=25.1"
python -m pip install --group runtime
```

This command is required if you want to run tests:

```bash
python -m pip install --group test
```

## Run

```bash
python main.py
```

## Controls

- `WASD` or arrow keys: move
- `Esc` or `Q`: quit

## Current Features

- 2D tile-based rendering
- Player movement with wall collision
- Doorway-based transitions between rooms
- Procedurally generated, fully reachable dungeon layouts
- Configurable dungeon size
- Explicit bidirectional connections between rooms
- Start, normal, treasure, trap, and boss room types
- Discovery-based 5x5 minimap showing rooms and their door connections
- Minimap indicators for discovered rooms outside the visible area
- JSON-based game settings

## Project Structure

- `coordinates.py` defines distinct tile and dungeon-room coordinate types.
- `dungeon_layout.py` generates the dungeon and manages room connections.
- `room.py` contains tile, wall, doorway, and movement rules for individual rooms.
- `player.py` manages player position and discovered rooms.
- `minimap.py` manages minimap visibility, scrolling, and rendering.
- `game.py` coordinates input, gameplay state, and rendering.
- `theme.py` contains the game's RGBA color theme.

## Settings

`settings.json` contains display, timing, tile-size, and dungeon-generation settings. These settings may later be
exposed through an in-game menu.

## Tests

Run the behavior test suite with:

```bash
python -m pytest
```

The tests cover player movement, wall collision, doorway behavior, dungeon reachability, bidirectional room
connections, room discovery, and minimap behavior.

## Continuous Integration

GitHub Actions runs the test suite and a headless Pygame drawing check for every push and pull request. The workflow
can also be started manually from the repository's **Actions** page.

After a successful push to `main`, Python Semantic Release reads the Conventional Commit messages since the previous 
release. Releasable changes update the version in `pyproject.toml`, generate release entries in `CHANGELOG.md`, create
a version Git tag, and publish a GitHub Release (currently without building).

- `fix:` creates a patch release.
- `feat:` creates a minor release.
- Breaking changes create a minor release while the project remains below `1.0.0`.
- Other commits do not create a release.
