"""Prefix and suffix system for items."""

import random
from typing import Dict, List, Optional, Tuple
from .base_items import BaseItem, ItemType


class Affix:
    """Represents a prefix or suffix."""
    
    def __init__(self, affix_id: str, name: str, stat_modifiers: Dict[str, int]):
        """
        Initialize an affix.
        
        Args:
            affix_id: Unique identifier
            name: Display name (e.g., "Mighty", "of the Whale")
            stat_modifiers: Dictionary of stat name -> modifier value
        """
        self.affix_id = affix_id
        self.name = name
        self.stat_modifiers = stat_modifiers
        
    def get_dict(self) -> Dict:
        """Get affix as dictionary."""
        return {
            'affix_id': self.affix_id,
            'name': self.name,
            'stat_modifiers': self.stat_modifiers
        }
        
    @classmethod
    def from_dict(cls, data: Dict) -> 'Affix':
        """Create Affix from dictionary."""
        try:
            if not isinstance(data, dict):
                raise ValueError("Data must be a dictionary")
            
            affix_id = data.get('affix_id')
            name = data.get('name')
            stat_modifiers = data.get('stat_modifiers')
            
            if not affix_id or not name:
                raise ValueError("Missing required fields: affix_id or name")
            
            if not isinstance(stat_modifiers, dict):
                stat_modifiers = {}
            
            return cls(
                affix_id=affix_id,
                name=name,
                stat_modifiers=stat_modifiers
            )
        except (KeyError, ValueError, TypeError) as e:
            raise ValueError(f"Invalid affix data: {e}") from e


class Item:
    """An item with optional prefix and suffix."""
    
    def __init__(self, base_item: BaseItem, 
                 prefix: Optional[Affix] = None,
                 suffix: Optional[Affix] = None):
        """
        Initialize an item with affixes.
        
        Args:
            base_item: Base item definition
            prefix: Optional prefix affix
            suffix: Optional suffix affix
        """
        self.base_item = base_item
        self.prefix = prefix
        self.suffix = suffix
        
    def get_name(self) -> str:
        """Get the full item name with affixes."""
        parts = []
        if self.prefix:
            parts.append(self.prefix.name)
        parts.append(self.base_item.name)
        if self.suffix:
            parts.append(self.suffix.name)
        return " ".join(parts)
        
    def get_stat_modifiers(self) -> Dict[str, int]:
        """Get all stat modifiers from affixes."""
        modifiers = {}
        if self.prefix:
            modifiers.update(self.prefix.stat_modifiers)
        if self.suffix:
            for stat, value in self.suffix.stat_modifiers.items():
                modifiers[stat] = modifiers.get(stat, 0) + value
        return modifiers
        
    def get_value(self) -> int:
        """Calculate item value based on base value and affixes."""
        value = self.base_item.base_value
        # Affixes increase value
        if self.prefix:
            value = int(value * 1.5)
        if self.suffix:
            value = int(value * 1.5)
        return value
        
    def get_dict(self) -> Dict:
        """Get item as dictionary for serialization."""
        return {
            'base_item': self.base_item.get_dict(),
            'prefix': self.prefix.get_dict() if self.prefix else None,
            'suffix': self.suffix.get_dict() if self.suffix else None
        }
        
    @classmethod
    def from_dict(cls, data: Dict, base_items: Dict[str, BaseItem],
                  prefixes: Dict[str, Affix], suffixes: Dict[str, Affix]) -> 'Item':
        """Create Item from dictionary."""
        try:
            if not isinstance(data, dict):
                raise ValueError("Data must be a dictionary")
            
            # Validate base_item structure
            base_item_data = data.get('base_item')
            if not base_item_data or not isinstance(base_item_data, dict):
                raise ValueError("Missing or invalid base_item data")
            
            item_id = base_item_data.get('item_id')
            if not item_id:
                raise ValueError("Missing item_id in base_item")
            
            base_item = base_items.get(item_id)
            if not base_item:
                raise ValueError(f"Base item '{item_id}' not found")
            
            # Handle prefix
            prefix = None
            prefix_data = data.get('prefix')
            if prefix_data:
                if isinstance(prefix_data, dict):
                    prefix_id = prefix_data.get('affix_id')
                    if prefix_id:
                        prefix = prefixes.get(prefix_id)
                # If prefix_data is not a dict or missing affix_id, prefix remains None
            
            # Handle suffix
            suffix = None
            suffix_data = data.get('suffix')
            if suffix_data:
                if isinstance(suffix_data, dict):
                    suffix_id = suffix_data.get('affix_id')
                    if suffix_id:
                        suffix = suffixes.get(suffix_id)
                # If suffix_data is not a dict or missing affix_id, suffix remains None
            
            return cls(base_item, prefix, suffix)
        except (KeyError, ValueError, TypeError) as e:
            raise ValueError(f"Invalid item data: {e}") from e


class AffixSystem:
    """Manages prefixes and suffixes."""
    
    def __init__(self, prefixes: List[Affix], suffixes: List[Affix]):
        """
        Initialize the affix system.
        
        Args:
            prefixes: List of available prefixes
            suffixes: List of available suffixes
        """
        self.prefixes = {p.affix_id: p for p in prefixes}
        self.suffixes = {s.affix_id: s for s in suffixes}
        
    def generate_item(self, base_item: BaseItem, 
                     prefix_chance: float = 0.3,
                     suffix_chance: float = 0.3) -> Item:
        """
        Generate an item with random affixes.
        
        Args:
            base_item: Base item to generate
            prefix_chance: Chance of having a prefix (0.0 to 1.0)
            suffix_chance: Chance of having a suffix (0.0 to 1.0)
            
        Returns:
            Item with random affixes
        """
        prefix = None
        suffix = None
        
        if random.random() < prefix_chance and self.prefixes:
            prefix = random.choice(list(self.prefixes.values()))
            
        if random.random() < suffix_chance and self.suffixes:
            suffix = random.choice(list(self.suffixes.values()))
            
        return Item(base_item, prefix, suffix)
        
    def load_from_json(self, prefixes_file: str, suffixes_file: str):
        """Load affixes from JSON files."""
        import json
        import os
        
        # Load prefixes
        if os.path.exists(prefixes_file):
            with open(prefixes_file, 'r') as f:
                data = json.load(f)
                self.prefixes = {a['affix_id']: Affix.from_dict(a) for a in data}
        else:
            self.prefixes = {}
            
        # Load suffixes
        if os.path.exists(suffixes_file):
            with open(suffixes_file, 'r') as f:
                data = json.load(f)
                self.suffixes = {a['affix_id']: Affix.from_dict(a) for a in data}
        else:
            self.suffixes = {}

