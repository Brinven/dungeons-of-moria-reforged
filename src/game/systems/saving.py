"""Save system for game state."""

import json
import os
import re
from typing import Optional, Dict
from ..config import SAVES_DIR
from ..world.entities import Player


class SaveSystem:
    """Handles saving game state."""
    
    def __init__(self):
        """Initialize save system."""
        self.saves_dir = SAVES_DIR
        self._ensure_saves_dir()
        
    def _ensure_saves_dir(self):
        """Ensure saves directory exists."""
        if not os.path.exists(self.saves_dir):
            os.makedirs(self.saves_dir)
            
    def save_game(self, player: Player, current_scene: str = "town", 
                  save_name: str = "save1", bank_gold: int = 0, 
                  bank_inventory: list = None) -> bool:
        """
        Save game state.
        
        Args:
            player: Player entity
            current_scene: Current scene name
            save_name: Name of save file (without extension)
            
        Returns:
            True if save successful
        """
        # Validate save_name to prevent path traversal attacks
        if not save_name or not isinstance(save_name, str):
            print(f"Invalid save_name: {save_name}")
            return False
        
        # Only allow alphanumeric characters, underscore, and hyphen
        if not re.match(r'^[a-zA-Z0-9_-]+$', save_name):
            print(f"Invalid save_name format: {save_name}. Only alphanumeric characters, underscore, and hyphen allowed.")
            return False
        
        try:
            save_data = {
                'version': '0.1.0',
                'current_scene': current_scene,
                'player': {
                    'x': player.x,
                    'y': player.y,
                    'char_class': player.char_class.value if hasattr(player, 'char_class') else 'fighter',
                    'death_mode': player.death_mode.value if hasattr(player, 'death_mode') and player.death_mode else 'permadeath',
                    'name': player.name if hasattr(player, 'name') else 'Adventurer',
                    'stats': player.base_stats.get_dict(),
                    'gold': player.gold,
                    'level': player.level,
                    'experience': player.experience,
                    'experience_to_next': player.experience_to_next,
                    'inventory': [],  # Items serialized separately
                    'equipment': {
                        'weapon': None,
                        'armor': None,
                        'ring': None
                    }
                },
                'bank': {
                    'gold': bank_gold,
                    'inventory': []
                }
            }
            
            # Serialize bank inventory items
            if bank_inventory:
                for item in bank_inventory:
                    save_data['bank']['inventory'].append(item.get_dict())
            
            # Serialize inventory items
            for item in player.inventory.items:
                save_data['player']['inventory'].append(item.get_dict())
                
            # Serialize equipment
            if player.equipment.weapon:
                save_data['player']['equipment']['weapon'] = player.equipment.weapon.get_dict()
            if player.equipment.armor:
                save_data['player']['equipment']['armor'] = player.equipment.armor.get_dict()
            if player.equipment.ring:
                save_data['player']['equipment']['ring'] = player.equipment.ring.get_dict()
            
            # Write to file
            save_path = os.path.join(self.saves_dir, f"{save_name}.json")
            with open(save_path, 'w') as f:
                json.dump(save_data, f, indent=2)
                
            return True
        except Exception as e:
            print(f"Error saving game: {e}")
            return False
            
    def get_save_files(self) -> list:
        """Get list of available save files."""
        if not os.path.exists(self.saves_dir):
            return []
            
        saves = []
        for filename in os.listdir(self.saves_dir):
            if filename.endswith('.json'):
                saves.append(filename[:-5])  # Remove .json extension
        return sorted(saves)

