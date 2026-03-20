"""Equipment system for managing equipped items."""

from typing import Optional, Dict
from .affixes import Item
from .base_items import ItemType


class Equipment:
    """Player equipment slots."""
    
    def __init__(self):
        """Initialize equipment slots."""
        self.weapon: Optional[Item] = None
        self.armor: Optional[Item] = None
        self.ring: Optional[Item] = None
        
    def equip(self, item: Item) -> Optional[Item]:
        """
        Equip an item.
        
        Args:
            item: Item to equip
            
        Returns:
            Previously equipped item in that slot (if any)
        """
        old_item = None
        
        if item.base_item.item_type == ItemType.WEAPON:
            old_item = self.weapon
            self.weapon = item
        elif item.base_item.item_type == ItemType.ARMOR:
            old_item = self.armor
            self.armor = item
        elif item.base_item.item_type == ItemType.RING:
            old_item = self.ring
            self.ring = item
            
        return old_item
        
    def unequip(self, slot: str) -> Optional[Item]:
        """
        Unequip an item from a slot.
        
        Args:
            slot: Slot name ('weapon', 'armor', 'ring')
            
        Returns:
            Unequipped item (if any)
        """
        item = None
        if slot == 'weapon':
            item = self.weapon
            self.weapon = None
        elif slot == 'armor':
            item = self.armor
            self.armor = None
        elif slot == 'ring':
            item = self.ring
            self.ring = None
        return item
        
    def get_all_stat_modifiers(self) -> Dict[str, int]:
        """Get all stat modifiers from equipped items."""
        modifiers = {}
        
        for item in [self.weapon, self.armor, self.ring]:
            if item:
                item_mods = item.get_stat_modifiers()
                for stat, value in item_mods.items():
                    modifiers[stat] = modifiers.get(stat, 0) + value
                    
        return modifiers
        
    def get_dict(self) -> dict:
        """Get equipment as dictionary for serialization."""
        return {
            'weapon': None,  # Items serialized separately
            'armor': None,
            'ring': None
        }


