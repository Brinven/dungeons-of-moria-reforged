"""Tests for combat system."""

import unittest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from game.systems.combat import CombatSystem, CombatResult
from game.world.entities import Player, Monster
from game.world.stats import Stats


class TestCombatSystem(unittest.TestCase):
    """Test combat system."""
    
    def test_hit_chance_calculation(self):
        """Test hit chance calculation."""
        player = Player(0, 0)
        monster = Monster(0, 0, "Goblin", hp=20, damage=5, xp=10)
        
        hit_chance = CombatSystem.calculate_hit_chance(player, monster)
        self.assertGreaterEqual(hit_chance, 0.1)
        self.assertLessEqual(hit_chance, 0.95)
        
    def test_damage_calculation(self):
        """Test damage calculation."""
        player = Player(0, 0)
        monster = Monster(0, 0, "Goblin", hp=20, damage=5, xp=10)
        
        damage = CombatSystem.calculate_damage(player, monster)
        self.assertGreater(damage, 0)
        
    def test_combat_attack(self):
        """Test combat attack."""
        player = Player(0, 0)
        monster = Monster(0, 0, "Goblin", hp=20, damage=5, xp=10)
        
        initial_hp = monster.stats.hp
        result = CombatSystem.attack(player, monster)
        
        # Either hit or miss
        self.assertIsInstance(result, CombatResult)
        if result.hit:
            self.assertLess(monster.stats.hp, initial_hp)
        else:
            self.assertEqual(monster.stats.hp, initial_hp)
            
    def test_combat_kill(self):
        """Test combat can kill monsters."""
        player = Player(0, 0)
        # Create very weak monster
        monster = Monster(0, 0, "Weak", hp=1, damage=1, xp=1)
        
        # Attack until dead (may take multiple attempts due to hit chance)
        for _ in range(10):
            result = CombatSystem.attack(player, monster)
            if result.killed:
                break
                
        # Should eventually die
        self.assertFalse(monster.stats.is_alive())


if __name__ == '__main__':
    unittest.main()


