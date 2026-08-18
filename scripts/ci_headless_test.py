import pygame

from src.game import Game


def main() -> None:
    """Initialize and draw one frame without opening a real display."""

    game = Game()
    game._draw()
    pygame.quit()


if __name__ == "__main__":
    main()
