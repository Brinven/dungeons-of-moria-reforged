"""Loot table system for item drops."""

import random
from typing import List, Optional
from .affixes import Item, AffixSystem
from .base_items import BaseItem


class LootTable:
    """Manages item drops from monsters and chests."""
    
    def __init__(self, affix_system: AffixSystem, base_items: List[BaseItem]):
        """
        Initialize loot table.
        
        Args:
            affix_system: Affix system for generating items
            base_items: List of available base items
        """
        self.affix_system = affix_system
        self.base_items = {item.item_id: item for item in base_items}
        
    def generate_drop(self, drop_chance: float = 0.3,
                      prefix_chance: float = 0.3,
                      suffix_chance: float = 0.3,
                      allow_potions: bool = True) -> Optional[Item]:
        """
        Generate a random item drop.
        
        Args:
            drop_chance: Chance of dropping an item (0.0 to 1.0)
            prefix_chance: Chance of prefix on dropped item
            suffix_chance: Chance of suffix on dropped item
            allow_potions: Whether potions can drop (default True)
            
        Returns:
            Item or None
        """
        if random.random() >= drop_chance:
            return None
            
        # Pick random base item
        available_items = [item for item in self.base_items.values()]
        
        # If potions allowed, 20% chance to drop a potion instead of equipment
        if allow_potions and random.random() < 0.2:
            potions = [item for item in available_items if item.item_type.value == 'potion']
            if potions:
                base_item = random.choice(potions)
                # Potions don't have affixes
                return Item(base_item, None, None)
        
        # Otherwise drop equipment (no potions)
        equipment = [item for item in available_items 
                    if item.item_type.value != 'potion']
        if not equipment:
            return None
            
        base_item = random.choice(equipment)
        return self.affix_system.generate_item(base_item, prefix_chance, suffix_chance)
        
    def generate_chest_loot(self, num_items: int = 1) -> List[Item]:
        """
        Generate loot for a chest.
        
        Args:
            num_items: Number of items to generate
            
        Returns:
            List of items
        """
        items = []
        for _ in range(num_items):
            item = self.generate_drop(drop_chance=1.0, prefix_chance=0.5, suffix_chance=0.5)
            if item:
                items.append(item)
        return items

