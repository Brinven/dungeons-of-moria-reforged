"""Tests for dungeon generation."""

import unittest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from game.world.dungeon_gen import Dungeon, Room


class TestDungeonGeneration(unittest.TestCase):
    """Test dungeon generation."""
    
    def test_dungeon_creation(self):
        """Test basic dungeon creation."""
        dungeon = Dungeon(50, 50)
        self.assertEqual(dungeon.width, 50)
        self.assertEqual(dungeon.height, 50)
        
    def test_dungeon_generation(self):
        """Test dungeon generation produces valid layout."""
        dungeon = Dungeon(80, 60)
        dungeon.generate()
        
        # Should have at least one room
        self.assertGreater(len(dungeon.rooms), 0)
        
        # Should have stairs
        self.assertIsNotNone(dungeon.stairs_up)
        self.assertIsNotNone(dungeon.stairs_down)
        
    def test_room_intersection(self):
        """Test room intersection detection."""
        room1 = Room(0, 0, 10, 10)
        room2 = Room(5, 5, 10, 10)
        room3 = Room(20, 20, 10, 10)
        
        self.assertTrue(room1.intersects(room2))
        self.assertFalse(room1.intersects(room3))
        
    def test_walkable_check(self):
        """Test walkable tile checking."""
        dungeon = Dungeon(20, 20)
        dungeon.generate()
        
        # Stairs should be walkable
        if dungeon.stairs_up:
            x, y = dungeon.stairs_up
            self.assertTrue(dungeon.is_walkable(x, y))
            
    def test_random_floor_position(self):
        """Test getting random floor position."""
        dungeon = Dungeon(20, 20)
        dungeon.generate()
        
        pos = dungeon.get_random_floor_position()
        if pos:
            x, y = pos
            self.assertTrue(dungeon.is_walkable(x, y))


if __name__ == '__main__':
    unittest.main()


