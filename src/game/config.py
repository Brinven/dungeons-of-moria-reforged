"""Game configuration constants."""

import os as _os

# Project root (two levels up from this file: src/game/config.py → project root)
_PROJECT_ROOT = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

# Window settings
WINDOW_WIDTH = 1000  # Increased for minimap
WINDOW_HEIGHT = 700  # Increased for minimap
FPS = 60

# Tile settings
TILE_SIZE = 32  # 32x32 pixels per tile
MAP_WIDTH = 80  # tiles
MAP_HEIGHT = 60  # tiles

# Colors (RGB)
COLOR_BLACK = (0, 0, 0)
COLOR_WHITE = (255, 255, 255)
COLOR_GRAY = (128, 128, 128)
COLOR_DARK_GRAY = (64, 64, 64)
COLOR_LIGHT_GRAY = (192, 192, 192)
COLOR_RED = (255, 0, 0)
COLOR_GREEN = (0, 255, 0)
COLOR_BLUE = (0, 0, 255)
COLOR_YELLOW = (255, 255, 0)
COLOR_BROWN = (139, 69, 19)
COLOR_DARK_BROWN = (101, 67, 33)

# Tile colors
COLOR_WALL = COLOR_DARK_GRAY
COLOR_FLOOR = COLOR_DARK_BROWN
COLOR_DOOR = COLOR_BROWN
COLOR_STAIRS = COLOR_LIGHT_GRAY

# Entity colors
COLOR_PLAYER = COLOR_BLUE
COLOR_MONSTER = COLOR_RED
COLOR_ITEM = COLOR_YELLOW

# Input keys
KEY_UP = "up"
KEY_DOWN = "down"
KEY_LEFT = "left"
KEY_RIGHT = "right"
KEY_UP_ALT = "w"
KEY_DOWN_ALT = "s"
KEY_LEFT_ALT = "a"
KEY_RIGHT_ALT = "d"

# Numpad keys
KEY_NUMPAD_UP = "kp8"
KEY_NUMPAD_DOWN = "kp2"
KEY_NUMPAD_LEFT = "kp4"
KEY_NUMPAD_RIGHT = "kp6"
KEY_NUMPAD_UP_LEFT = "kp7"
KEY_NUMPAD_UP_RIGHT = "kp9"
KEY_NUMPAD_DOWN_LEFT = "kp1"
KEY_NUMPAD_DOWN_RIGHT = "kp3"

# Other keys
KEY_INVENTORY = "i"
KEY_INTERACT = "e"
KEY_ESCAPE = "escape"
KEY_ENTER = "return"

# Dungeon generation
MIN_ROOM_SIZE = 5
MAX_ROOM_SIZE = 12
MAX_ROOMS = 30

# Minimap settings
MINIMAP_SIZE = 150  # Size of minimap in pixels
MINIMAP_TILE_SIZE = 2  # Pixels per minimap tile

# Paths (absolute, derived from project root)
ASSETS_DIR = _os.path.join(_PROJECT_ROOT, "assets")
DATA_DIR = _os.path.join(_PROJECT_ROOT, "src", "game", "data")
SAVES_DIR = _os.path.join(_PROJECT_ROOT, "saves")

