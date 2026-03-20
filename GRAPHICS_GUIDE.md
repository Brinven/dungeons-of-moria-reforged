# Adding Sprite Graphics to Dungeons of Moria: Reforged

This guide explains how to replace the current shape-based rendering with actual sprite images.

## Current Rendering System

Currently, the game uses `pygame.draw` to render entities as simple shapes:
- **Monsters**: Colored circles with letters
- **Player**: Blue circle
- **Items**: Small colored squares
- **NPCs**: Diamond shapes
- **Tiles**: Colored rectangles

## Sprite Image Requirements

### Recommended Image Specifications

1. **Tile Size**: 32x32 pixels (matches `TILE_SIZE` in config.py)
2. **Format**: PNG with transparency (alpha channel)
3. **Color Mode**: RGBA

### Suggested Sprite Organization

Create the following directory structure in `assets/sprites/`:

```
assets/sprites/
├── monsters/
│   ├── goblin.png
│   ├── orc.png
│   ├── troll.png
│   ├── skeleton.png
│   ├── spider.png
│   └── [other monsters].png
├── player/
│   ├── fighter.png
│   ├── mage.png
│   ├── necromancer.png
│   ├── monk.png
│   └── cleric.png
├── items/
│   ├── weapon_sword.png
│   ├── weapon_axe.png
│   ├── weapon_dagger.png
│   ├── weapon_bow.png
│   ├── weapon_staff.png
│   ├── armor_cloth.png
│   ├── armor_leather.png
│   ├── armor_chainmail.png
│   ├── armor_plate.png
│   ├── ring.png
│   └── potion_*.png
├── npcs/
│   ├── shopkeeper.png
│   ├── banker.png
│   ├── healer.png
│   └── portal.png
└── tiles/
    ├── wall.png
    ├── floor.png
    ├── door.png
    ├── stairs_up.png
    └── stairs_down.png
```

## Implementation Steps

### Step 1: Create a Sprite Manager

Create a new file `src/game/core/sprite_manager.py`:

```python
"""Sprite manager for loading and caching game sprites."""

import pygame
import os
from typing import Dict, Optional
from ..config import ASSETS_DIR

class SpriteManager:
    """Manages loading and caching of sprite images."""
    
    def __init__(self):
        """Initialize sprite manager."""
        self._cache: Dict[str, pygame.Surface] = {}
        self.sprites_dir = os.path.join(ASSETS_DIR, "sprites")
    
    def load_sprite(self, path: str) -> Optional[pygame.Surface]:
        """
        Load a sprite image, using cache if available.
        
        Args:
            path: Relative path from sprites directory (e.g., "monsters/goblin.png")
            
        Returns:
            Pygame surface or None if loading failed
        """
        # Check cache first
        if path in self._cache:
            return self._cache[path]
        
        # Load from file
        full_path = os.path.join(self.sprites_dir, path)
        if os.path.exists(full_path):
            try:
                sprite = pygame.image.load(full_path).convert_alpha()
                self._cache[path] = sprite
                return sprite
            except pygame.error as e:
                print(f"Error loading sprite {full_path}: {e}")
                return None
        else:
            # Return None if file doesn't exist (will fall back to shape rendering)
            return None
    
    def get_monster_sprite(self, monster_name: str) -> Optional[pygame.Surface]:
        """Get sprite for a monster by name."""
        # Normalize monster name for filename
        filename = monster_name.lower().replace(" ", "_") + ".png"
        return self.load_sprite(f"monsters/{filename}")
    
    def get_player_sprite(self, char_class: str) -> Optional[pygame.Surface]:
        """Get sprite for player class."""
        filename = char_class.lower() + ".png"
        return self.load_sprite(f"player/{filename}")
    
    def get_item_sprite(self, item_id: str, item_type: str) -> Optional[pygame.Surface]:
        """Get sprite for an item."""
        # Could use item_id or item_type to determine sprite
        if item_type == "weapon":
            filename = f"weapon_{item_id}.png"
        elif item_type == "armor":
            filename = f"armor_{item_id}.png"
        else:
            filename = f"{item_id}.png"
        return self.load_sprite(f"items/{filename}")
    
    def get_tile_sprite(self, tile_type: str) -> Optional[pygame.Surface]:
        """Get sprite for a tile type."""
        filename = tile_type + ".png"
        return self.load_sprite(f"tiles/{filename}")
```

### Step 2: Update EntityRenderer to Use Sprites

Modify `src/game/core/rendering.py` to support sprites:

```python
from .sprite_manager import SpriteManager

class EntityRenderer:
    """Handles rendering of game entities."""
    
    def __init__(self, sprite_manager: Optional[SpriteManager] = None):
        """Initialize the entity renderer."""
        self.sprite_manager = sprite_manager or SpriteManager()
    
    def render_entity(self, surface: pygame.Surface, x: int, y: int, 
                     entity_type: str, color: Tuple[int, int, int], 
                     char: str = None, sprite_key: str = None):
        """Render entity, using sprite if available, otherwise shape."""
        # Try to load sprite first
        sprite = None
        if sprite_key:
            sprite = self.sprite_manager.load_sprite(sprite_key)
        
        if sprite:
            # Scale sprite to tile size if needed
            if sprite.get_width() != TILE_SIZE or sprite.get_height() != TILE_SIZE:
                sprite = pygame.transform.scale(sprite, (TILE_SIZE, TILE_SIZE))
            surface.blit(sprite, (x, y))
        else:
            # Fall back to shape rendering (current system)
            # ... existing shape rendering code ...
```

### Step 3: Update Dungeon Scene to Use Sprites

In `src/game/scenes/dungeon.py`, update rendering calls:

```python
# In __init__:
self.sprite_manager = SpriteManager()

# When rendering monsters:
sprite_key = f"monsters/{monster.name.lower().replace(' ', '_')}.png"
self.entity_renderer.render_entity(
    surface, screen_x, screen_y, 'monster', monster_color, 
    char=monster.char, sprite_key=sprite_key
)
```

### Step 4: Update Tile Renderer

Modify `TileRenderer` to support sprite tiles:

```python
def render_tile(self, surface: pygame.Surface, x: int, y: int, tile_type: str):
    """Render tile, using sprite if available."""
    sprite = self.sprite_manager.get_tile_sprite(tile_type)
    if sprite:
        surface.blit(sprite, (x, y))
    else:
        # Fall back to colored rectangle
        # ... existing code ...
```

## Alternative: Direct Image Loading in EntityRenderer

If you prefer a simpler approach, you can directly load images in the renderer:

```python
def render_entity_with_sprite(self, surface, x, y, image_path):
    """Render entity from image file."""
    try:
        sprite = pygame.image.load(image_path).convert_alpha()
        sprite = pygame.transform.scale(sprite, (TILE_SIZE, TILE_SIZE))
        surface.blit(sprite, (x, y))
    except:
        # Fall back to shape rendering
        pass
```

## Sprite Generation Tips

### Using AI Image Generators

When generating sprites:

1. **Style Consistency**: Use the same prompt style for all sprites
   - Example: "pixel art, top-down view, 32x32, RPG game sprite, [entity description]"

2. **Color Palette**: Maintain consistent colors matching game theme
   - Dark brown floors, gray walls, etc.

3. **Transparency**: Ensure backgrounds are transparent (PNG alpha channel)

4. **Orientation**: Top-down view works best for this game style

### Using Pixel Art Tools

Tools like:
- **Aseprite** - Professional pixel art editor
- **Piskel** - Free online pixel art editor
- **GIMP/Photoshop** - Can be used with pixel grid enabled

## Testing Sprites

1. Add one sprite at a time
2. Test with fallback rendering (if sprite fails to load, should still show shape)
3. Verify transparency works correctly
4. Check that colors match game theme

## Performance Considerations

- **Caching**: The SpriteManager caches loaded sprites to avoid reloading
- **Scaling**: Sprites should ideally be 32x32 to avoid scaling overhead
- **Memory**: Monitor memory usage with many large sprites

## Migration Path

You can gradually migrate:
1. Start with just monster sprites
2. Add player sprites
3. Add item sprites
4. Finally add tile sprites

Each can be done independently without breaking existing functionality.


