"""Sprite loading and management for DawnLike tileset."""

import os
import pygame
from typing import Optional, Dict

NATIVE_SIZE = 16   # DawnLike native tile size
DISPLAY_SIZE = 32  # 2x scale for display


class SpriteManager:
    """Loads and caches sprites from the DawnLike tileset."""

    def __init__(self, assets_dir: str):
        self._sheets: Dict[str, Optional[pygame.Surface]] = {}
        self._sprites: Dict[str, pygame.Surface] = {}
        self._dawn_dir = os.path.join(assets_dir, 'DawnLike')
        self._available = os.path.isdir(self._dawn_dir)
        if self._available:
            self._load_all()

    @property
    def available(self) -> bool:
        return self._available and len(self._sprites) > 0

    def get(self, key: str) -> Optional[pygame.Surface]:
        """Get a cached sprite by key. Returns None if not found."""
        return self._sprites.get(key)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _load_sheet(self, relative_path: str) -> Optional[pygame.Surface]:
        full_path = os.path.join(self._dawn_dir, relative_path)
        if not os.path.exists(full_path):
            return None
        try:
            return pygame.image.load(full_path).convert_alpha()
        except pygame.error:
            return None

    def _sheet(self, path: str) -> Optional[pygame.Surface]:
        """Get or load a sprite sheet (cached)."""
        if path not in self._sheets:
            self._sheets[path] = self._load_sheet(path)
        return self._sheets[path]

    def _extract(self, sheet: pygame.Surface, col: int, row: int) -> pygame.Surface:
        """Extract a 16x16 tile and scale to display size."""
        sprite = pygame.Surface((NATIVE_SIZE, NATIVE_SIZE), pygame.SRCALPHA)
        sprite.blit(sheet, (0, 0),
                    (col * NATIVE_SIZE, row * NATIVE_SIZE, NATIVE_SIZE, NATIVE_SIZE))
        return pygame.transform.scale(sprite, (DISPLAY_SIZE, DISPLAY_SIZE))

    def _reg(self, key: str, sheet_path: str, col: int, row: int):
        """Register a sprite: load from sheet at grid (col, row) and cache."""
        sheet = self._sheet(sheet_path)
        if sheet:
            self._sprites[key] = self._extract(sheet, col, row)

    # ------------------------------------------------------------------
    # Sprite definitions — coordinates are (col, row) in the 16×16 grid
    # ------------------------------------------------------------------

    def _load_all(self):
        self._load_tiles()
        self._load_players()
        self._load_monsters()
        self._load_items()
        self._load_npcs()

    def _load_tiles(self):
        # --- Dungeon ---
        # Wall.png: first theme (blue-gray stone), solid center tile
        self._reg('dungeon_wall',   'Objects/Wall.png',  1, 4)
        # Floor.png: gray stone, center variant
        self._reg('dungeon_floor',  'Objects/Floor.png', 1, 3)
        self._reg('dungeon_door',   'Objects/Door0.png', 0, 0)
        self._reg('dungeon_stairs', 'Objects/Tile.png',  6, 2)

        # --- Town ---
        # Wall.png: second theme (brown/orange stone)
        self._reg('town_wall',   'Objects/Wall.png',  5, 4)
        # Floor.png: green/grass style
        self._reg('town_floor',  'Objects/Floor.png', 4, 3)
        self._reg('town_door',   'Objects/Door0.png', 2, 0)
        self._reg('town_stairs', 'Objects/Tile.png',  6, 2)

    def _load_players(self):
        p = 'Characters/Player0.png'
        # Rows 2,6,9,10 are empty separators — use populated rows only
        self._reg('player_fighter',     p, 0, 0)   # armored warrior
        self._reg('player_mage',        p, 0, 5)   # robed figure
        self._reg('player_necromancer', p, 0, 7)   # dark character
        self._reg('player_monk',        p, 0, 3)   # light armor
        self._reg('player_cleric',      p, 0, 8)   # heavy/priestly

    def _load_monsters(self):
        h = 'Characters/Humanoid0.png'
        self._reg('monster_goblin',   h, 0, 0)
        self._reg('monster_orc',      h, 0, 5)
        self._reg('monster_troll',    h, 0, 12)
        self._reg('monster_skeleton', 'Characters/Undead0.png', 0, 0)
        self._reg('monster_spider',   'Characters/Pest0.png',   0, 5)

    def _load_items(self):
        # Weapons
        self._reg('item_sword_basic',  'Items/MedWep.png',   0, 0)
        self._reg('item_axe_basic',    'Items/LongWep.png',  0, 0)
        self._reg('item_dagger_basic', 'Items/ShortWep.png', 0, 0)
        self._reg('item_bow_basic',    'Items/LongWep.png',  3, 0)
        self._reg('item_staff_basic',  'Items/LongWep.png',  5, 0)
        # Armor
        self._reg('item_cloth_armor',   'Items/Armor.png', 0, 0)
        self._reg('item_leather_armor', 'Items/Armor.png', 0, 2)
        self._reg('item_chainmail',     'Items/Armor.png', 0, 4)
        self._reg('item_plate_armor',   'Items/Armor.png', 0, 6)
        # Ring
        self._reg('item_ring_basic', 'Items/Ring.png', 0, 0)
        # Health potions (red tones, row 0)
        self._reg('item_minor_health_potion',    'Items/Potion.png', 0, 0)
        self._reg('item_health_potion',          'Items/Potion.png', 1, 0)
        self._reg('item_superior_health_potion', 'Items/Potion.png', 2, 0)
        self._reg('item_complete_heal_potion',   'Items/Potion.png', 3, 0)
        # Mana potions (blue tones, row 2)
        self._reg('item_minor_mana_potion',      'Items/Potion.png', 0, 2)
        self._reg('item_mana_potion',            'Items/Potion.png', 1, 2)
        self._reg('item_superior_mana_potion',   'Items/Potion.png', 2, 2)
        self._reg('item_complete_mana_potion',   'Items/Potion.png', 3, 2)

    def _load_npcs(self):
        self._reg('npc_shopkeeper', 'Characters/Humanoid0.png', 2, 0)
        self._reg('npc_banker',     'Characters/Humanoid0.png', 4, 0)
        self._reg('npc_healer',     'Characters/Player0.png',   2, 8)
        self._reg('npc_portal',     'Objects/Tile.png',         3, 0)
