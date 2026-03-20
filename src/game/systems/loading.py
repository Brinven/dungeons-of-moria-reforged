"""Load system for game state."""

import json
import os
import re
from typing import Optional, Dict
from ..config import SAVES_DIR, DATA_DIR
from ..world.entities import Player
from ..items.affixes import Item, AffixSystem, Affix
from ..items.base_items import BaseItem, ItemType
from ..items.inventory import Inventory
from ..items.equipment import Equipment


class LoadSystem:
    """Handles loading game state."""
    
    def __init__(self):
        """Initialize load system."""
        self.saves_dir = SAVES_DIR
        self.data_dir = DATA_DIR
        
    def load_game(self, save_name: str) -> Optional[Dict]:
        """
        Load game state.
        
        Args:
            save_name: Name of save file (without extension)
            
        Returns:
            Dictionary with player and scene info, or None if load failed
        """
        # Validate save_name to prevent path traversal attacks
        if not save_name or not isinstance(save_name, str):
            print(f"Invalid save_name: {save_name}")
            return None
        
        # Only allow alphanumeric characters, underscore, and hyphen
        if not re.match(r'^[a-zA-Z0-9_-]+$', save_name):
            print(f"Invalid save_name format: {save_name}. Only alphanumeric characters, underscore, and hyphen allowed.")
            return None
        
        try:
            save_path = os.path.join(self.saves_dir, f"{save_name}.json")
            if not os.path.exists(save_path):
                return None
                
            with open(save_path, 'r') as f:
                save_data = json.load(f)
                
            # Load item system
            base_items, affix_system = self._load_item_system()
            if not base_items or not affix_system:
                return None
                
            # Reconstruct player
            player_data = save_data['player']
            # Restore character class if saved, otherwise default to Fighter
            from ..world.character_class import CharacterClass
            from ..world.death_mode import DeathMode
            char_class = CharacterClass(player_data.get('char_class', 'fighter'))
            death_mode = DeathMode(player_data.get('death_mode', 'permadeath'))
            player_name = player_data.get('name', 'Adventurer')
            player = Player(player_data['x'], player_data['y'], char_class, death_mode, player_name)
            
            # Restore stats
            from ..world.stats import Stats
            player.base_stats = Stats.from_dict(player_data['stats'])
            player.gold = player_data.get('gold', 50)
            player.level = player_data.get('level', 1)
            player.experience = player_data.get('experience', 0)
            player.experience_to_next = player_data.get('experience_to_next', 100)
            
            # Restore inventory
            player.inventory = Inventory()
            for item_data in player_data.get('inventory', []):
                item = self._reconstruct_item(item_data, base_items, affix_system)
                if item:
                    player.inventory.add_item(item)
                    
            # Restore equipment
            equip_data = player_data.get('equipment', {})
            if equip_data.get('weapon'):
                item = self._reconstruct_item(equip_data['weapon'], base_items, affix_system)
                if item:
                    player.equipment.weapon = item
            if equip_data.get('armor'):
                item = self._reconstruct_item(equip_data['armor'], base_items, affix_system)
                if item:
                    player.equipment.armor = item
            if equip_data.get('ring'):
                item = self._reconstruct_item(equip_data['ring'], base_items, affix_system)
                if item:
                    player.equipment.ring = item
                    
            # Update stats with equipment
            player.update_stats_from_equipment()
            
            # Load bank data
            bank_data = save_data.get('bank', {})
            bank_gold = bank_data.get('gold', 0)
            bank_inventory = []
            for item_data in bank_data.get('inventory', []):
                item = self._reconstruct_item(item_data, base_items, affix_system)
                if item:
                    bank_inventory.append(item)
            
            return {
                'player': player,
                'current_scene': save_data.get('current_scene', 'town'),
                'bank_gold': bank_gold,
                'bank_inventory': bank_inventory
            }
        except Exception as e:
            print(f"Error loading game: {e}")
            return None
            
    def _load_item_system(self):
        """Load item system data."""
        try:
            # Load base items
            items_file = os.path.join(self.data_dir, "items.json")
            base_items = {}
            if os.path.exists(items_file):
                with open(items_file, 'r') as f:
                    items_data = json.load(f)
                    for item_data in items_data:
                        base_item = BaseItem(
                            item_id=item_data['item_id'],
                            name=item_data['name'],
                            item_type=ItemType(item_data['item_type']),
                            base_value=item_data.get('base_value', 0),
                            description=item_data.get('description', '')
                        )
                        base_items[base_item.item_id] = base_item
            else:
                return None, None
                
            # Load affixes
            prefixes_file = os.path.join(self.data_dir, "prefixes.json")
            suffixes_file = os.path.join(self.data_dir, "suffixes.json")
            
            prefixes = {}
            if os.path.exists(prefixes_file):
                with open(prefixes_file, 'r') as f:
                    prefixes_data = json.load(f)
                    for p_data in prefixes_data:
                        affix = Affix.from_dict(p_data)
                        prefixes[affix.affix_id] = affix
                        
            suffixes = {}
            if os.path.exists(suffixes_file):
                with open(suffixes_file, 'r') as f:
                    suffixes_data = json.load(f)
                    for s_data in suffixes_data:
                        affix = Affix.from_dict(s_data)
                        suffixes[affix.affix_id] = affix
                        
            affix_system = AffixSystem(list(prefixes.values()), list(suffixes.values()))
            return base_items, affix_system
        except Exception as e:
            print(f"Error loading item system: {e}")
            return None, None
            
    def _reconstruct_item(self, item_data: Dict, base_items: Dict[str, BaseItem],
                         affix_system: AffixSystem) -> Optional[Item]:
        """Reconstruct an item from saved data."""
        try:
            base_item = base_items.get(item_data['base_item']['item_id'])
            if not base_item:
                return None
                
            prefix = None
            if item_data.get('prefix'):
                prefix = affix_system.prefixes.get(item_data['prefix']['affix_id'])
                
            suffix = None
            if item_data.get('suffix'):
                suffix = affix_system.suffixes.get(item_data['suffix']['affix_id'])
                
            return Item(base_item, prefix, suffix)
        except Exception as e:
            print(f"Error reconstructing item: {e}")
            return None

