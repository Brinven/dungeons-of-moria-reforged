"""Character class system."""

from enum import Enum
from typing import Dict
from .stats import Stats


class CharacterClass(Enum):
    """Character class enumeration."""
    FIGHTER = "fighter"
    MAGE = "mage"
    NECROMANCER = "necromancer"
    MONK = "monk"
    CLERIC = "cleric"


class ClassStats:
    """Starting stats and bonuses for each class."""
    
    CLASS_STATS: Dict[CharacterClass, Dict] = {
        CharacterClass.FIGHTER: {
            'hp': 120,
            'max_hp': 120,
            'strength': 15,
            'constitution': 12,
            'dexterity': 8,
            'intelligence': 6,
            'mana': 0,
            'max_mana': 0,
            'description': 'High HP and strength, low magic'
        },
        CharacterClass.MAGE: {
            'hp': 70,
            'max_hp': 70,
            'strength': 6,
            'constitution': 7,
            'dexterity': 10,
            'intelligence': 15,
            'mana': 20,
            'max_mana': 20,
            'description': 'High intelligence, low HP'
        },
        CharacterClass.NECROMANCER: {
            'hp': 80,
            'max_hp': 80,
            'strength': 7,
            'constitution': 8,
            'dexterity': 9,
            'intelligence': 14,
            'mana': 18,
            'max_mana': 18,
            'description': 'Dark magic user, balanced stats'
        },
        CharacterClass.MONK: {
            'hp': 90,
            'max_hp': 90,
            'strength': 10,
            'constitution': 10,
            'dexterity': 14,
            'intelligence': 8,
            'mana': 0,
            'max_mana': 0,
            'description': 'Unarmed mastery, evasion, counter-attacks'
        },
        CharacterClass.CLERIC: {
            'hp': 100,
            'max_hp': 100,
            'strength': 9,
            'constitution': 11,
            'dexterity': 9,
            'intelligence': 12,
            'mana': 15,
            'max_mana': 15,
            'description': 'Healing and support, balanced'
        }
    }
    
    @classmethod
    def get_starting_stats(cls, char_class: CharacterClass) -> Stats:
        """Get starting stats for a character class."""
        stats_data = cls.CLASS_STATS[char_class]
        return Stats(
            hp=stats_data['hp'],
            max_hp=stats_data['max_hp'],
            strength=stats_data['strength'],
            constitution=stats_data['constitution'],
            dexterity=stats_data['dexterity'],
            intelligence=stats_data['intelligence'],
            mana=stats_data.get('mana', 0),
            max_mana=stats_data.get('max_mana', 0)
        )
        
    @classmethod
    def get_description(cls, char_class: CharacterClass) -> str:
        """Get class description."""
        return cls.CLASS_STATS[char_class]['description']

