"""Stat system for entities."""

from typing import Dict


class Stats:
    """Base stats class for entities."""
    
    def __init__(self, hp: int = 100, max_hp: int = 100, 
                 strength: int = 10, constitution: int = 10,
                 dexterity: int = 10, intelligence: int = 10,
                 mana: int = 0, max_mana: int = 0):
        """
        Initialize stats.
        
        Args:
            hp: Current hit points
            max_hp: Maximum hit points
            strength: Strength stat (affects physical damage)
            constitution: Constitution stat (affects max HP)
            dexterity: Dexterity stat (affects accuracy/dodge)
            intelligence: Intelligence stat (affects magic damage)
        """
        self.hp = hp
        self.max_hp = max_hp
        self.strength = strength
        self.constitution = constitution
        self.dexterity = dexterity
        self.intelligence = intelligence
        self.mana = mana
        self.max_mana = max_mana
        
    def take_damage(self, amount: int) -> bool:
        """
        Apply damage to the entity.
        
        Args:
            amount: Damage amount
            
        Returns:
            True if entity is still alive, False if dead
        """
        self.hp = max(0, self.hp - amount)
        return self.hp > 0
        
    def heal(self, amount: int):
        """Heal the entity."""
        self.hp = min(self.max_hp, self.hp + amount)
        
    def is_alive(self) -> bool:
        """Check if entity is alive."""
        return self.hp > 0
        
    def get_dict(self) -> Dict:
        """Get stats as dictionary for serialization."""
        return {
            'hp': self.hp,
            'max_hp': self.max_hp,
            'strength': self.strength,
            'constitution': self.constitution,
            'dexterity': self.dexterity,
            'intelligence': self.intelligence,
            'mana': self.mana,
            'max_mana': self.max_mana
        }
        
    @classmethod
    def from_dict(cls, data: Dict) -> 'Stats':
        """Create Stats from dictionary."""
        return cls(
            hp=data.get('hp', 100),
            max_hp=data.get('max_hp', 100),
            strength=data.get('strength', 10),
            constitution=data.get('constitution', 10),
            dexterity=data.get('dexterity', 10),
            intelligence=data.get('intelligence', 10),
            mana=data.get('mana', 0),
            max_mana=data.get('max_mana', 0)
        )

