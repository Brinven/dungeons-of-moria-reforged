"""Tests for item and affix system."""

import unittest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from game.items.affixes import Affix, Item, AffixSystem
from game.items.base_items import BaseItem, ItemType
from game.items.inventory import Inventory
from game.items.equipment import Equipment


class TestItemSystem(unittest.TestCase):
    """Test item system."""
    
    def test_affix_creation(self):
        """Test affix creation."""
        affix = Affix("test", "Mighty", {"strength": 5})
        self.assertEqual(affix.name, "Mighty")
        self.assertEqual(affix.stat_modifiers["strength"], 5)
        
    def test_item_name_generation(self):
        """Test item name generation with affixes."""
        base = BaseItem("sword", "Sword", ItemType.WEAPON)
        prefix = Affix("mighty", "Mighty", {"strength": 5})
        suffix = Affix("whale", "of the Whale", {"max_hp": 30})
        
        item = Item(base, prefix, suffix)
        name = item.get_name()
        self.assertIn("Mighty", name)
        self.assertIn("Sword", name)
        self.assertIn("Whale", name)
        
    def test_stat_modifiers(self):
        """Test stat modifier calculation."""
        base = BaseItem("sword", "Sword", ItemType.WEAPON)
        prefix = Affix("mighty", "Mighty", {"strength": 5})
        suffix = Affix("whale", "of the Whale", {"max_hp": 30})
        
        item = Item(base, prefix, suffix)
        modifiers = item.get_stat_modifiers()
        
        self.assertEqual(modifiers["strength"], 5)
        self.assertEqual(modifiers["max_hp"], 30)
        
    def test_inventory(self):
        """Test inventory system."""
        inv = Inventory(max_size=5)
        base = BaseItem("sword", "Sword", ItemType.WEAPON)
        item = Item(base)
        
        self.assertTrue(inv.add_item(item))
        self.assertEqual(len(inv.items), 1)
        self.assertFalse(inv.is_full())
        
        # Fill inventory
        for _ in range(4):
            inv.add_item(Item(base))
        self.assertTrue(inv.is_full())
        self.assertFalse(inv.add_item(Item(base)))
        
    def test_equipment(self):
        """Test equipment system."""
        equip = Equipment()
        weapon = Item(BaseItem("sword", "Sword", ItemType.WEAPON))
        armor = Item(BaseItem("armor", "Armor", ItemType.ARMOR))
        
        old = equip.equip(weapon)
        self.assertIsNone(old)
        self.assertEqual(equip.weapon, weapon)
        
        old = equip.equip(armor)
        self.assertIsNone(old)
        self.assertEqual(equip.armor, armor)
        
        # Equip new weapon
        new_weapon = Item(BaseItem("axe", "Axe", ItemType.WEAPON))
        old = equip.equip(new_weapon)
        self.assertEqual(old, weapon)
        self.assertEqual(equip.weapon, new_weapon)


if __name__ == '__main__':
    unittest.main()


