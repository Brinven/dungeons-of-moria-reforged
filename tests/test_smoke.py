"""Smoke tests for basic game functionality."""

import unittest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from game.world.entities import Player
from game.world.dungeon_gen import Dungeon
from game.items.inventory import Inventory
from game.items.equipment import Equipment
from game.systems.combat import CombatSystem


class TestSmoke(unittest.TestCase):
    """Smoke tests for core functionality."""
    
    def test_player_creation(self):
        """Test player can be created."""
        player = Player(10, 10)
        self.assertIsNotNone(player.stats)
        self.assertGreater(player.stats.hp, 0)
        self.assertIsNotNone(player.inventory)
        self.assertIsNotNone(player.equipment)
        
    def test_dungeon_generation(self):
        """Test dungeon can be generated."""
        dungeon = Dungeon()
        dungeon.generate()
        self.assertGreater(len(dungeon.rooms), 0)
        
    def test_inventory_operations(self):
        """Test basic inventory operations."""
        inv = Inventory()
        from game.items.affixes import Item
        from game.items.base_items import BaseItem, ItemType
        
        item = Item(BaseItem("test", "Test", ItemType.MISC))
        self.assertTrue(inv.add_item(item))
        self.assertEqual(len(inv.items), 1)
        self.assertTrue(inv.remove_item(item))
        self.assertEqual(len(inv.items), 0)
        
    def test_equipment_operations(self):
        """Test basic equipment operations."""
        equip = Equipment()
        from game.items.affixes import Item
        from game.items.base_items import BaseItem, ItemType
        
        weapon = Item(BaseItem("sword", "Sword", ItemType.WEAPON))
        equip.equip(weapon)
        self.assertEqual(equip.weapon, weapon)
        
        old = equip.unequip("weapon")
        self.assertEqual(old, weapon)
        self.assertIsNone(equip.weapon)
        
    def test_combat_system_exists(self):
        """Test combat system can be instantiated."""
        system = CombatSystem()
        self.assertIsNotNone(system)


if __name__ == '__main__':
    unittest.main()


