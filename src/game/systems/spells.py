"""Spell system for magic users."""

import random
from typing import Optional, Dict, List, Tuple
from ..world.character_class import CharacterClass


class SpellType:
    """Spell types."""
    FIREBALL = "fireball"  # Mage - 100% damage
    ICE_BOLT = "ice_bolt"  # Mage - 70% damage, freeze effect
    ELDRITCH_BOLT = "eldritch_bolt"  # Necromancer - 100% damage
    LIFE_TAP = "life_tap"  # Necromancer - 70% damage, heals caster
    SMITE = "smite"  # Cleric - 90% damage, holy light
    HEAL = "heal"  # Cleric - 0% damage, heals self


class SpellInfo:
    """Information about a spell."""
    
    def __init__(self, spell_type: str, name: str, damage_multiplier: float = 1.0, 
                 mana_cost_multiplier: float = 1.0, color: Tuple[int, int, int] = (255, 255, 255)):
        """
        Initialize spell info.
        
        Args:
            spell_type: Spell type identifier
            name: Display name
            damage_multiplier: Damage multiplier (1.0 = 100%, 0.7 = 70%)
            mana_cost_multiplier: Mana cost multiplier
            color: RGB color for spell visual
        """
        self.spell_type = spell_type
        self.name = name
        self.damage_multiplier = damage_multiplier
        self.mana_cost_multiplier = mana_cost_multiplier
        self.color = color


class SpellSystem:
    """Handles spell casting."""
    
    # Spell definitions
    SPELLS = {
        SpellType.FIREBALL: SpellInfo(SpellType.FIREBALL, "Fireball", 1.0, 1.0, (255, 0, 0)),
        SpellType.ICE_BOLT: SpellInfo(SpellType.ICE_BOLT, "Ice Bolt", 0.7, 1.0, (173, 216, 230)),
        SpellType.ELDRITCH_BOLT: SpellInfo(SpellType.ELDRITCH_BOLT, "Eldritch Bolt", 1.0, 1.0, (0, 0, 0)),
        SpellType.LIFE_TAP: SpellInfo(SpellType.LIFE_TAP, "Life Tap", 0.7, 1.0, (139, 0, 139)),
        SpellType.SMITE: SpellInfo(SpellType.SMITE, "Smite", 0.9, 1.0, (255, 255, 200)),
        SpellType.HEAL: SpellInfo(SpellType.HEAL, "Heal", 0.0, 1.5, (0, 255, 0)),
    }

    # Available spells per class
    CLASS_SPELLS = {
        CharacterClass.MAGE: [SpellType.FIREBALL, SpellType.ICE_BOLT],
        CharacterClass.NECROMANCER: [SpellType.ELDRITCH_BOLT, SpellType.LIFE_TAP],
        CharacterClass.CLERIC: [SpellType.SMITE, SpellType.HEAL],
    }

    @staticmethod
    def can_cast_spell(player) -> bool:
        """Check if player can cast spells."""
        return player.char_class in SpellSystem.CLASS_SPELLS
    
    @staticmethod
    def get_available_spells(player) -> List[str]:
        """Get list of available spell types for player class."""
        return SpellSystem.CLASS_SPELLS.get(player.char_class, [])
    
    @staticmethod
    def get_spell_info(spell_type: str) -> Optional[SpellInfo]:
        """Get spell information."""
        return SpellSystem.SPELLS.get(spell_type)
    
    @staticmethod
    def get_base_spell_damage(player) -> int:
        """Get base spell damage (D4 + level + intelligence bonus)."""
        # D4 roll (1-4)
        d4_roll = random.randint(1, 4)
        # Add level
        level_bonus = player.level
        # Add intelligence bonus (1 damage per 4 intelligence)
        int_bonus = player.stats.intelligence // 4
        return d4_roll + level_bonus + int_bonus
    
    @staticmethod
    def get_spell_damage(player, spell_type: str) -> int:
        """Get spell damage with multiplier applied."""
        base_damage = SpellSystem.get_base_spell_damage(player)
        spell_info = SpellSystem.get_spell_info(spell_type)
        if spell_info:
            return int(base_damage * spell_info.damage_multiplier)
        return base_damage
    
    @staticmethod
    def get_spell_cost(player, spell_type: str) -> int:
        """Get mana cost for spell."""
        base_cost = player.level
        spell_info = SpellSystem.get_spell_info(spell_type)
        if spell_info:
            return int(base_cost * spell_info.mana_cost_multiplier)
        return base_cost
    
    @staticmethod
    def has_enough_mana(player, spell_type: str) -> bool:
        """Check if player has enough mana to cast spell."""
        return player.stats.mana >= SpellSystem.get_spell_cost(player, spell_type)

