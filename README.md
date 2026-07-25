# Pixel Dungeon

A small tile-based roguelite prototype built with Python and pygame-ce.

## Setup

Using Conda:

```powershell
conda env create -f environment.yml
conda activate python-game
```

## Run

```powershell
python src/main.py
```

## Controls

- `WASD` or arrow keys: move
- `Esc` or `Q`: quit

## Current Features

- Pixel-style grid rendering
- Player movement by tile
- Wall collision
- Randomly generated map that consist from number of configured rooms
- Start, normal, treasure, trap, and boss room types
- Each room doesn't have to be connected to adjacent rooms, but it has to have a way inside 
- Minimap showing the generated map
- JSON-based game settings in `src/settings.json`

## Settings

Change `room_count` in `src/settings.json` to control dungeon size.

## Test

```powershell
pytest
```
