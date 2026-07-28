# Pixel Dungeon

A small tile-based rogue-lite prototype made with Python and pygame-ce.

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

- 2D rendering
- Player movement by tile
- Wall collision
- Randomly generated map that consist from number of configured rooms
- Each room has to have at least one way inside from start - this results in that not all rooms will be connected
- Different room types - each has different color on minimap
- Minimap that shows nearby rooms and their entrances in 5x5 grid revealing rooms as the player discovers them
- JSON-based game settings in `settings.json` described bellow

## Settings

`settings.json` contains options that will later be implemented into the in-game menu.

## Test

```bash
python -m pytest
```

## Continuous Integration

There are configured GitHub Actions that runs the test suite and a headless Pygame startup check for every push and 
pull request. The workflow can also be started manually from the repository's **Actions** page.

After a successful push to `main`, Python Semantic Release reads the Conventional Commit messages since the previous 
release. Releasable changes update the version in `pyproject.toml`, generate release entries in `CHANGELOG.md`, create
a version Git tag, and publish a GitHub Release (currently without building).

- `fix:` creates a patch release.
- `feat:` creates a minor release.
- Breaking changes create a minor release while the project remains below `1.0.0`.
- Other commits do not create a release.
