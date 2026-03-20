"""Item restrictions by character class."""

from typing import List
from ..world.character_class import CharacterClass
from .base_items import ItemType


class ItemRestrictions:
    """Handles item restrictions based on character class."""
    
    # Allowed weapon types by class
    ALLOWED_WEAPONS = {
        CharacterClass.FIGHTER: ['sword', 'axe', 'dagger', 'bow'],
        CharacterClass.MAGE: ['dagger', 'staff'],
        CharacterClass.NECROMANCER: ['dagger', 'staff'],
        CharacterClass.MONK: ['dagger'],
        CharacterClass.CLERIC: ['sword', 'axe', 'dagger'],
    }
    
    # Allowed armor types by class (armor tier: cloth < leather < chainmail < plate)
    ALLOWED_ARMOR = {
        CharacterClass.FIGHTER: ['cloth', 'leather', 'chainmail', 'plate'],
        CharacterClass.MAGE: ['cloth'],  # Cloth only
        CharacterClass.NECROMANCER: ['cloth'],  # Cloth only
        CharacterClass.MONK: ['cloth', 'leather'],
        CharacterClass.CLERIC: ['cloth', 'leather', 'chainmail', 'plate'],
    }
    
    @classmethod
    def can_equip_weapon(cls, char_class: CharacterClass, item_id: str) -> bool:
        """Check if character class can equip a weapon."""
        allowed = cls.ALLOWED_WEAPONS.get(char_class, [])
        item_id_lower = item_id.lower()
        return any(weapon_type in item_id_lower for weapon_type in allowed)
    
    @classmethod
    def can_equip_armor(cls, char_class: CharacterClass, item_id: str) -> bool:
        """Check if character class can equip armor."""
        allowed = cls.ALLOWED_ARMOR.get(char_class, [])
        item_id_lower = item_id.lower()
        # Check if item matches any allowed armor type
        for armor_type in allowed:
            if armor_type in item_id_lower:
                return True
        return False
    
    @classmethod
    def can_equip_item(cls, char_class: CharacterClass, item_id: str, item_type: ItemType) -> bool:
        """Check if character class can equip an item."""
        if item_type == ItemType.WEAPON:
            return cls.can_equip_weapon(char_class, item_id)
        elif item_type == ItemType.ARMOR:
            return cls.can_equip_armor(char_class, item_id)
        elif item_type == ItemType.RING:
            return True  # All classes can wear rings
        return False

