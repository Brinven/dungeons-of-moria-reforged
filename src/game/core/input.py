"""Input handling utilities."""

import pygame
from ..config import (
    KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT,
    KEY_UP_ALT, KEY_DOWN_ALT, KEY_LEFT_ALT, KEY_RIGHT_ALT,
    KEY_NUMPAD_UP, KEY_NUMPAD_DOWN, KEY_NUMPAD_LEFT, KEY_NUMPAD_RIGHT,
    KEY_NUMPAD_UP_LEFT, KEY_NUMPAD_UP_RIGHT, KEY_NUMPAD_DOWN_LEFT, KEY_NUMPAD_DOWN_RIGHT,
    KEY_INVENTORY, KEY_INTERACT, KEY_ESCAPE, KEY_ENTER
)


def get_key_name(key: int) -> str:
    """Convert pygame key constant to string name."""
    return pygame.key.name(key)


def is_movement_key(key: int) -> bool:
    """Check if the key is a movement key."""
    key_name = get_key_name(key)
    movement_keys = [
        KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT,
        KEY_UP_ALT, KEY_DOWN_ALT, KEY_LEFT_ALT, KEY_RIGHT_ALT,
        KEY_NUMPAD_UP, KEY_NUMPAD_DOWN, KEY_NUMPAD_LEFT, KEY_NUMPAD_RIGHT,
        KEY_NUMPAD_UP_LEFT, KEY_NUMPAD_UP_RIGHT, KEY_NUMPAD_DOWN_LEFT, KEY_NUMPAD_DOWN_RIGHT,
    ]
    return key_name in movement_keys


def get_movement_direction(key: int) -> tuple[int, int]:
    """
    Get movement direction from key press.
    Returns (dx, dy) tuple.
    """
    key_name = get_key_name(key)
    
    # Arrow keys and WASD
    if key_name in [KEY_UP, KEY_UP_ALT, KEY_NUMPAD_UP]:
        return (0, -1)
    elif key_name in [KEY_DOWN, KEY_DOWN_ALT, KEY_NUMPAD_DOWN]:
        return (0, 1)
    elif key_name in [KEY_LEFT, KEY_LEFT_ALT, KEY_NUMPAD_LEFT]:
        return (-1, 0)
    elif key_name in [KEY_RIGHT, KEY_RIGHT_ALT, KEY_NUMPAD_RIGHT]:
        return (1, 0)
    # Diagonal numpad keys
    elif key_name == KEY_NUMPAD_UP_LEFT:
        return (-1, -1)
    elif key_name == KEY_NUMPAD_UP_RIGHT:
        return (1, -1)
    elif key_name == KEY_NUMPAD_DOWN_LEFT:
        return (-1, 1)
    elif key_name == KEY_NUMPAD_DOWN_RIGHT:
        return (1, 1)
    
    return (0, 0)


def is_action_key(key: int, action: str) -> bool:
    """Check if key matches an action."""
    key_name = get_key_name(key)
    
    action_map = {
        KEY_INVENTORY: "inventory",
        KEY_INTERACT: "interact",
        KEY_ESCAPE: "escape",
        KEY_ENTER: "enter",
    }
    
    return action_map.get(key_name) == action


