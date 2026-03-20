"""Main entry point for Dungeons of Moria: Reforged."""

import sys
import os

# Add src directory to path
src_path = os.path.join(os.path.dirname(__file__), 'src')
sys.path.insert(0, src_path)

from game.main import main

if __name__ == "__main__":
    main()


