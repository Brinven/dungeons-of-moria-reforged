"""Base item definitions."""

from typing import Dict, Optional
from enum import Enum


class ItemType(Enum):
    """Item type enumeration."""
    WEAPON = "weapon"
    ARMOR = "armor"
    RING = "ring"
    POTION = "potion"
    MISC = "misc"


class BaseItem:
    """Base item class."""
    
    def __init__(self, item_id: str, name: str, item_type: ItemType, 
                 base_value: int = 0, description: str = ""):
        """
        Initialize a base item.
        
        Args:
            item_id: Unique identifier
            name: Item name
            item_type: Type of item
            base_value: Base gold value
            description: Item description
        """
        self.item_id = item_id
        self.name = name
        self.item_type = item_type
        self.base_value = base_value
        self.description = description
        
    def get_dict(self) -> Dict:
        """Get item as dictionary for serialization."""
        return {
            'item_id': self.item_id,
            'name': self.name,
            'item_type': self.item_type.value,
            'base_value': self.base_value,
            'description': self.description
        }
        
    @classmethod
    def from_dict(cls, data: Dict) -> 'BaseItem':
        """Create BaseItem from dictionary."""
        try:
            if not isinstance(data, dict):
                raise ValueError("Data must be a dictionary")
            
            item_id = data.get('item_id')
            name = data.get('name')
            item_type_str = data.get('item_type')
            
            if not item_id or not name or not item_type_str:
                raise ValueError("Missing required fields: item_id, name, or item_type")
            
            try:
                item_type = ItemType(item_type_str)
            except ValueError:
                raise ValueError(f"Invalid item_type: {item_type_str}")
            
            return cls(
                item_id=item_id,
                name=name,
                item_type=item_type,
                base_value=data.get('base_value', 0),
                description=data.get('description', '')
            )
        except (KeyError, ValueError, TypeError) as e:
            raise ValueError(f"Invalid base item data: {e}") from e

