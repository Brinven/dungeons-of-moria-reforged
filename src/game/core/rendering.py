"""Rendering utilities for tiles and entities."""

import pygame
from typing import Tuple, Optional
from ..config import TILE_SIZE, COLOR_WALL, COLOR_FLOOR, COLOR_DOOR, COLOR_STAIRS


class TileRenderer:
    """Handles rendering of dungeon/town tiles."""

    def __init__(self, sprite_manager=None, style: str = 'dungeon'):
        self.sprite_manager = sprite_manager
        self.style = style

    def render_tile(self, surface: pygame.Surface, x: int, y: int, tile_type: str):
        """Render a tile at screen coordinates, using sprites if available."""
        if self.sprite_manager:
            sprite = self.sprite_manager.get(f"{self.style}_{tile_type}")
            if sprite:
                surface.blit(sprite, (x, y))
                return

        # Fallback to primitive rendering
        rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)

        if tile_type == 'wall':
            pygame.draw.rect(surface, COLOR_WALL, rect)
            pygame.draw.rect(surface, (0, 0, 0), rect, 1)
        elif tile_type == 'floor':
            pygame.draw.rect(surface, COLOR_FLOOR, rect)
        elif tile_type == 'door':
            pygame.draw.rect(surface, COLOR_DOOR, rect)
            pygame.draw.rect(surface, (0, 0, 0), rect, 2)
        elif tile_type == 'stairs':
            pygame.draw.rect(surface, COLOR_STAIRS, rect)
            pygame.draw.line(surface, (0, 0, 0),
                             (x + 5, y + TILE_SIZE - 5),
                             (x + TILE_SIZE - 5, y + 5), 3)
        else:
            pygame.draw.rect(surface, COLOR_FLOOR, rect)


class EntityRenderer:
    """Handles rendering of game entities."""

    def __init__(self, sprite_manager=None):
        self.sprite_manager = sprite_manager

    def render_entity(self, surface: pygame.Surface, x: int, y: int,
                      entity_type: str, color: Tuple[int, int, int],
                      char: str = None, sprite_key: str = None):
        """Render an entity at screen coordinates, using sprites if available."""
        if sprite_key and self.sprite_manager:
            sprite = self.sprite_manager.get(sprite_key)
            if sprite:
                surface.blit(sprite, (x, y))
                return

        # Fallback to primitive rendering
        center_x = x + TILE_SIZE // 2
        center_y = y + TILE_SIZE // 2
        radius = TILE_SIZE // 2 - 2

        if entity_type in ['player', 'monster']:
            pygame.draw.circle(surface, color, (center_x, center_y), radius)
            pygame.draw.circle(surface, (0, 0, 0), (center_x, center_y), radius, 2)
            if char and entity_type == 'monster':
                font = pygame.font.Font(None, 20)
                char_surface = font.render(char, True, (255, 255, 255))
                char_rect = char_surface.get_rect(center=(center_x, center_y))
                surface.blit(char_surface, char_rect)
        elif entity_type == 'item':
            item_size = TILE_SIZE // 3
            item_rect = pygame.Rect(
                center_x - item_size // 2,
                center_y - item_size // 2,
                item_size, item_size
            )
            pygame.draw.rect(surface, color, item_rect)
            pygame.draw.rect(surface, (0, 0, 0), item_rect, 1)
        elif entity_type == 'npc':
            points = [
                (center_x, center_y - radius),
                (center_x + radius, center_y),
                (center_x, center_y + radius),
                (center_x - radius, center_y)
            ]
            pygame.draw.polygon(surface, color, points)
            pygame.draw.polygon(surface, (0, 0, 0), points, 2)
