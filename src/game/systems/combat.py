"""Combat system for turn-based combat."""

import random
from typing import Tuple, Optional
from ..world.entities import Entity
from ..world.stats import Stats
from ..world.character_class import CharacterClass


class CombatResult:
    """Result of a combat action."""
    
    def __init__(self, hit: bool, damage: int, killed: bool = False,
                 is_critical: bool = False, dodged: bool = False):
        self.hit = hit
        self.damage = damage
        self.killed = killed
        self.is_critical = is_critical
        self.dodged = dodged  # Monk evasion — attack was dodged entirely


class CombatSystem:
    """Handles combat calculations."""
    
    @staticmethod
    def calculate_hit_chance(attacker: Entity, defender: Entity) -> float:
        """
        Calculate hit chance based on attacker and defender stats.
        
        Args:
            attacker: Attacking entity
            defender: Defending entity
            
        Returns:
            Hit chance as a float between 0.0 and 1.0
        """
        if not attacker.stats or not defender.stats:
            return 0.5  # Default 50% if no stats
            
        # Base hit chance
        base_chance = 0.75
        
        # Dexterity affects hit chance
        attacker_dex = attacker.stats.dexterity
        defender_dex = defender.stats.dexterity
        
        # Hit chance = base + (attacker_dex - defender_dex) * 0.02
        hit_chance = base_chance + (attacker_dex - defender_dex) * 0.02
        
        # Clamp between 0.1 and 0.95
        return max(0.1, min(0.95, hit_chance))
        
    @staticmethod
    def calculate_damage(attacker: Entity, defender: Entity) -> int:
        """
        Calculate damage dealt by attacker to defender.

        Damage = (attacker strength + weapon bonus + d4) - armor reduction
        Armor reduction = base armor value + constitution bonus + armor affix bonuses
        """
        if not attacker.stats:
            return 1

        # Base damage from strength
        base_damage = attacker.stats.strength

        # Check for Monk unarmed bonus
        is_monk = (hasattr(attacker, 'char_class') and
                   attacker.char_class == CharacterClass.MONK)
        has_weapon = (hasattr(attacker, 'equipment') and attacker.equipment and
                      hasattr(attacker.equipment, 'weapon') and
                      attacker.equipment.weapon)

        weapon_damage = 0
        if has_weapon:
            weapon = attacker.equipment.weapon
            weapon_id = weapon.base_item.item_id.lower()
            if 'axe' in weapon_id:
                weapon_damage = 2
            else:
                weapon_damage = 1

            weapon_mods = weapon.get_stat_modifiers()
            weapon_damage += weapon_mods.get('strength', 0)

            if weapon.prefix or weapon.suffix:
                weapon_damage += 1
            if weapon.prefix and weapon.suffix:
                weapon_damage += 1
        elif is_monk:
            # Monk unarmed mastery: level + DEX bonus instead of weapon damage
            level = getattr(attacker, 'level', 1)
            weapon_damage = level + attacker.stats.dexterity // 4

        # Raw damage = base + weapon/unarmed + random variation (d4)
        raw_damage = base_damage + weapon_damage + random.randint(1, 4)

        # Armor reduction from defender
        armor_reduction = CombatSystem._calculate_armor_reduction(defender)

        return max(1, raw_damage - armor_reduction)

    @staticmethod
    def _calculate_armor_reduction(defender: Entity) -> int:
        """
        Calculate damage reduction from defender's armor and constitution.

        Armor values: cloth=1, leather=3, chainmail=5, plate=8
        Constitution bonus: 1 point per 5 constitution
        Armor affix bonuses (constitution from affixes) added on top.
        """
        reduction = 0

        # Constitution bonus (all entities get this)
        if defender.stats:
            reduction += defender.stats.constitution // 5

        # Equipped armor bonus (players only)
        if hasattr(defender, 'equipment') and defender.equipment and hasattr(defender.equipment, 'armor') and defender.equipment.armor:
            armor = defender.equipment.armor
            armor_id = armor.base_item.item_id.lower()

            if 'plate' in armor_id:
                reduction += 8
            elif 'chainmail' in armor_id or 'chain' in armor_id:
                reduction += 5
            elif 'leather' in armor_id:
                reduction += 3
            elif 'cloth' in armor_id:
                reduction += 1

            # Add armor affix bonuses (constitution from affixes)
            armor_mods = armor.get_stat_modifiers()
            reduction += armor_mods.get('constitution', 0)

            # Quality scaling for affixes
            if armor.prefix or armor.suffix:
                reduction += 1
            if armor.prefix and armor.suffix:
                reduction += 1

        return reduction
        
    @staticmethod
    def attack(attacker: Entity, defender: Entity) -> CombatResult:
        """
        Perform an attack from attacker to defender.
        
        Args:
            attacker: Attacking entity
            defender: Defending entity
            
        Returns:
            CombatResult with hit status, damage, and kill status
        """
        # Calculate hit chance
        hit_chance = CombatSystem.calculate_hit_chance(attacker, defender)
        hit = random.random() < hit_chance

        if not hit:
            return CombatResult(hit=False, damage=0, killed=False)

        # Monk evasion: chance to dodge even if the attack "hits"
        dodge_chance = CombatSystem._get_dodge_chance(defender)
        if dodge_chance > 0 and random.random() < dodge_chance:
            return CombatResult(hit=False, damage=0, killed=False, dodged=True)

        # Calculate damage
        damage = CombatSystem.calculate_damage(attacker, defender)

        # Check for critical hit (5% chance)
        is_critical = random.random() < 0.05
        if is_critical:
            damage = damage * 2

        # Apply damage
        if defender.stats:
            alive = defender.stats.take_damage(damage)
            killed = not alive
        else:
            killed = False

        return CombatResult(hit=True, damage=damage, killed=killed, is_critical=is_critical)
        
    @staticmethod
    def _get_dodge_chance(defender: Entity) -> float:
        """
        Get dodge chance for the defender.

        Monks get: 10% base + 1% per DEX above 10 + 1% per level, capped at 40%.
        Other classes: 0%.
        """
        if not (hasattr(defender, 'char_class') and
                defender.char_class == CharacterClass.MONK):
            return 0.0
        level = getattr(defender, 'level', 1)
        dex = defender.stats.dexterity if defender.stats else 10
        chance = 0.10 + max(0, dex - 10) * 0.01 + level * 0.01
        return min(0.40, chance)

    @staticmethod
    def can_attack(attacker: Entity, defender: Entity, ranged: bool = False) -> bool:
        """
        Check if attacker can attack defender.
        
        Args:
            attacker: Attacking entity
            defender: Defending entity
            ranged: If True, check for ranged attack range (5 tiles), else melee (adjacent)
            
        Returns:
            True if entities are in attack range
        """
        dx = abs(attacker.x - defender.x)
        dy = abs(attacker.y - defender.y)
        distance = dx + dy  # Manhattan distance
        
        if ranged:
            return distance <= 5 and distance > 0  # Ranged: 1-5 tiles
        else:
            return dx <= 1 and dy <= 1 and (dx + dy) > 0  # Melee: adjacent only
            
    @staticmethod
    def is_ranged_weapon(attacker: Entity) -> bool:
        """Check if attacker has a ranged weapon equipped."""
        if hasattr(attacker, 'equipment') and attacker.equipment and hasattr(attacker.equipment, 'weapon') and attacker.equipment.weapon:
            weapon = attacker.equipment.weapon
            return 'bow' in weapon.base_item.item_id.lower()
        return False

