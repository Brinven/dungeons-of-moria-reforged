"""Main entry point for the game."""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from game.core.engine import Engine
from game.scenes.main_menu import MainMenuScene


def main():
    """Main function to start the game."""
    engine = Engine()
    menu = MainMenuScene(engine)
    engine.set_scene(menu)
    engine.run()


if __name__ == "__main__":
    main()

