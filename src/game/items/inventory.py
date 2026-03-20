"""Inventory system for managing player items."""

from typing import List, Optional
from .affixes import Item


class Inventory:
    """Player inventory."""
    
    def __init__(self, max_size: int = 20):
        """
        Initialize inventory.
        
        Args:
            max_size: Maximum number of items
        """
        self.items: List[Item] = []
        self.max_size = max_size
        
    def add_item(self, item: Item) -> bool:
        """
        Add an item to inventory.
        
        Args:
            item: Item to add
            
        Returns:
            True if added, False if inventory full
        """
        if len(self.items) >= self.max_size:
            return False
        self.items.append(item)
        return True
        
    def remove_item(self, item: Item) -> bool:
        """
        Remove an item from inventory.
        
        Args:
            item: Item to remove
            
        Returns:
            True if removed, False if not found
        """
        if item in self.items:
            self.items.remove(item)
            return True
        return False
        
    def get_item(self, index: int) -> Optional[Item]:
        """Get item at index."""
        if 0 <= index < len(self.items):
            return self.items[index]
        return None
        
    def is_full(self) -> bool:
        """Check if inventory is full."""
        return len(self.items) >= self.max_size
        
    def get_dict(self) -> dict:
        """Get inventory as dictionary for serialization."""
        # Note: Items need to be serialized separately with affix system
        return {
            'max_size': self.max_size,
            'item_count': len(self.items)
        }


