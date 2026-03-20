"""Shop system for buying and selling items."""

import random
from typing import List, Optional
from ..items.affixes import Item
from ..items.base_items import BaseItem, ItemType
from ..items.affixes import AffixSystem


class Shop:
    """Represents a shop with inventory."""
    
    def __init__(self, shop_name: str = "General Store"):
        """
        Initialize a shop.
        
        Args:
            shop_name: Name of the shop
        """
        self.shop_name = shop_name
        self.inventory: List[Item] = []
        self.base_items: List[BaseItem] = []
        self.affix_system: Optional[AffixSystem] = None
        
    def set_item_source(self, base_items: List[BaseItem], affix_system: AffixSystem):
        """Set the source for generating shop items."""
        self.base_items = base_items
        self.affix_system = affix_system
        
    def generate_inventory(self, num_items: int = 10):
        """Generate shop inventory."""
        if not self.affix_system or not self.base_items:
            return
            
        self.inventory = []
        for _ in range(num_items):
            # Pick random base item
            base_item = random.choice(self.base_items)
            # Generate with higher chance of affixes for shop items
            item = self.affix_system.generate_item(base_item, prefix_chance=0.5, suffix_chance=0.5)
            self.inventory.append(item)
            
    def get_price(self, item: Item) -> int:
        """Calculate buy price for an item."""
        return item.get_value()
        
    def get_sell_price(self, item: Item) -> int:
        """Calculate sell price (usually half of buy price)."""
        return max(1, item.get_value() // 2)
        
    def buy_item(self, item: Item, player_gold: int) -> bool:
        """
        Attempt to buy an item.
        
        Args:
            item: Item to buy
            player_gold: Player's current gold
            
        Returns:
            True if purchase successful
        """
        price = self.get_price(item)
        if player_gold >= price and item in self.inventory:
            return True
        return False
        
    def sell_item(self, item: Item) -> int:
        """
        Sell an item to the shop.
        
        Args:
            item: Item to sell
            
        Returns:
            Gold received
        """
        return self.get_sell_price(item)

