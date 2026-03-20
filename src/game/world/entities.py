"""Entity classes for player, monsters, and NPCs."""

from typing import Optional, Tuple
from .stats import Stats
from .character_class import CharacterClass, ClassStats
from .death_mode import DeathMode
from ..config import COLOR_PLAYER, COLOR_MONSTER
from ..items.inventory import Inventory
from ..items.equipment import Equipment


class Entity:
    """Base entity class."""
    
    def __init__(self, x: int, y: int, char: str = '@', color: Tuple[int, int, int] = (255, 255, 255)):
        """
        Initialize an entity.
        
        Args:
            x: X position in tiles
            y: Y position in tiles
            char: Character representation
            color: RGB color tuple
        """
        self.x = x
        self.y = y
        self.char = char
        self.color = color
        self.stats: Optional[Stats] = None
        
    def move(self, dx: int, dy: int):
        """Move entity by delta."""
        self.x += dx
        self.y += dy
        
    def get_position(self) -> Tuple[int, int]:
        """Get current position."""
        return (self.x, self.y)
        
    def set_position(self, x: int, y: int):
        """Set position."""
        self.x = x
        self.y = y


class Player(Entity):
    """Player entity."""
    
    def __init__(self, x: int, y: int, char_class: CharacterClass = CharacterClass.FIGHTER,
                 death_mode: DeathMode = DeathMode.PERMADEATH, name: str = "Adventurer"):
        """
        Initialize player with starting stats.

        Args:
            x: X position
            y: Y position
            char_class: Character class
            death_mode: Death mode (permadeath or corpse run)
            name: Character name
        """
        super().__init__(x, y, '@', COLOR_PLAYER)
        self.char_class = char_class
        self.death_mode = death_mode
        # Base stats (before equipment modifiers) - from class
        self.base_stats = ClassStats.get_starting_stats(char_class)
        # Current stats (base + equipment) - start with copy of base
        self.stats = Stats(
            hp=self.base_stats.hp,
            max_hp=self.base_stats.max_hp,
            strength=self.base_stats.strength,
            constitution=self.base_stats.constitution,
            dexterity=self.base_stats.dexterity,
            intelligence=self.base_stats.intelligence,
            mana=self.base_stats.mana,
            max_mana=self.base_stats.max_mana
        )
        self.mana_regen_counter = 0  # Counter for mana regeneration
        self.inventory = Inventory()
        self.equipment = Equipment()
        self.gold = 50  # Starting gold
        self.level = 1
        self.experience = 0
        self.experience_to_next = 100
        self.name = name
        
    def update_stats_from_equipment(self):
        """Recalculate stats including equipment modifiers."""
        # Start with base stats
        self.stats.hp = min(self.stats.hp, self.base_stats.max_hp)  # Preserve current HP
        self.stats.max_hp = self.base_stats.max_hp
        self.stats.strength = self.base_stats.strength
        self.stats.constitution = self.base_stats.constitution
        self.stats.dexterity = self.base_stats.dexterity
        self.stats.intelligence = self.base_stats.intelligence
        # Preserve mana
        current_mana = self.stats.mana
        self.stats.max_mana = self.base_stats.max_mana
        self.stats.mana = min(current_mana, self.stats.max_mana)
        
        # Apply equipment modifiers
        modifiers = self.equipment.get_all_stat_modifiers()
        for stat, value in modifiers.items():
            if stat == 'max_hp':
                self.stats.max_hp += value
                # Adjust current HP proportionally if max HP changed
                if self.stats.max_hp > 0:
                    hp_ratio = self.stats.hp / max(1, self.base_stats.max_hp)
                    self.stats.hp = int(self.stats.max_hp * hp_ratio)
            elif stat == 'strength':
                self.stats.strength += value
            elif stat == 'constitution':
                self.stats.constitution += value
            elif stat == 'dexterity':
                self.stats.dexterity += value
            elif stat == 'intelligence':
                self.stats.intelligence += value
                
        # Ensure HP doesn't exceed max
        self.stats.hp = min(self.stats.hp, self.stats.max_hp)


class Monster(Entity):
    """Monster entity."""
    
    def __init__(self, x: int, y: int, name: str = "Goblin", 
                 hp: int = 20, damage: int = 5, xp: int = 10, level: int = 1):
        """
        Initialize a monster.
        
        Args:
            x: X position
            y: Y position
            name: Monster name
            hp: Hit points
            damage: Base damage
            xp: Experience value
            level: Monster level
        """
        # Determine monster character based on name
        monster_char = Monster._get_char_from_name(name)
        super().__init__(x, y, monster_char, COLOR_MONSTER)
        self.name = name
        self.damage = damage
        self.xp_value = xp
        self.level = level
        self.is_boss = False  # Can be set to True for boss monsters
        self.stats = Stats(
            hp=hp,
            max_hp=hp,
            strength=damage,
            constitution=5,
            dexterity=8,
            intelligence=3
        )
        # Status effects
        self.frozen_turns = 0  # Freeze effect: can only move every other turn
        self.freeze_skip_move = False  # Track if this turn should skip move due to freeze
    
    @staticmethod
    def _get_char_from_name(name: str) -> str:
        """Get character representation from monster name."""
        name_lower = name.lower()
        
        # Single letter for most monsters
        if name_lower.startswith('troll'):
            return 'T'
        elif name_lower.startswith('skeleton'):
            return 'S'
        elif name_lower.startswith('spider'):
            return 'P'  # Use P for spider to distinguish
        elif name_lower.startswith('goblin'):
            return 'G'
        elif name_lower.startswith('orc'):
            return 'O'
        elif name_lower.startswith('dragon'):
            return 'D'
        elif name_lower.startswith('demon'):
            return 'E'
        elif name_lower.startswith('zombie'):
            return 'Z'
        elif name_lower.startswith('ghost'):
            return 'H'
        elif name_lower.startswith('vampire'):
            return 'V'
        else:
            # Default: use first letter of name
            return name[0].upper() if name else 'M'
        
    def get_color_for_player_level(self, player_level: int) -> tuple:
        """
        Get monster color based on level difference from player.
        
        Color scheme:
        - Grey: 5+ levels below (trivial)
        - Green: 3-4 levels below (easy)
        - Blue: 1-2 levels below (weak)
        - White: Same level (normal)
        - Yellow: 1-2 levels above (tough)
        - Red: 3-4 levels above (dangerous)
        - Purple: 5+ levels above (deadly)
        - Black: Boss (any level)
        """
        if self.is_boss:
            return (0, 0, 0)  # Black for bosses
            
        level_diff = self.level - player_level
        
        if level_diff <= -5:
            return (128, 128, 128)  # Grey - trivial
        elif level_diff <= -3:
            return (0, 255, 0)  # Green - easy
        elif level_diff <= -1:
            return (0, 0, 255)  # Blue - weak
        elif level_diff == 0:
            return (255, 255, 255)  # White - same level
        elif level_diff <= 2:
            return (255, 255, 0)  # Yellow - tough
        elif level_diff <= 4:
            return (255, 0, 0)  # Red - dangerous
        else:
            return (128, 0, 128)  # Purple - deadly
        
    def get_ai_move(self, player_x: int, player_y: int, dungeon) -> Optional[Tuple[int, int]]:
        """
        Improved AI: move toward player if in range, attack if adjacent.
        
        Args:
            player_x: Player X position
            player_y: Player Y position
            dungeon: Dungeon instance for pathfinding
            
        Returns:
            (dx, dy) tuple for movement, or None to skip turn (will attack if adjacent)
        """
        # Calculate distance and direction
        dx = player_x - self.x
        dy = player_y - self.y
        distance = abs(dx) + abs(dy)  # Manhattan distance
        
        # Only move if player is within 8 tiles
        if distance > 8:
            return None
        
        # If adjacent (distance 1), return None to allow attack
        if distance == 1:
            return None  # Monster will attack instead of moving
            
        # Improved pathfinding: try primary direction first, then alternative
        move_x = 0
        move_y = 0
        
        # Determine primary direction
        if abs(dx) > abs(dy):
            # Move horizontally first
            move_x = 1 if dx > 0 else -1
        else:
            # Move vertically first
            move_y = 1 if dy > 0 else -1
        
        # Check if primary move is valid
        new_x = self.x + move_x
        new_y = self.y + move_y
        
        if dungeon.is_walkable(new_x, new_y):
            return (move_x, move_y)
        
        # Primary move blocked, try alternative direction
        alt_x = 0
        alt_y = 0
        if move_x != 0:
            # Was trying horizontal, try vertical
            alt_y = 1 if dy > 0 else -1
        else:
            # Was trying vertical, try horizontal
            alt_x = 1 if dx > 0 else -1
        
        new_x = self.x + alt_x
        new_y = self.y + alt_y
        
        if dungeon.is_walkable(new_x, new_y):
            return (alt_x, alt_y)
        
        # Both primary and alternative blocked, try diagonal moves
        # Try moving in both directions simultaneously
        for diag_x in [-1, 0, 1]:
            for diag_y in [-1, 0, 1]:
                if diag_x == 0 and diag_y == 0:
                    continue
                if (diag_x != 0 and move_x != 0 and diag_x != move_x) or (diag_y != 0 and move_y != 0 and diag_y != move_y):
                    continue  # Skip if conflicts with primary direction
                test_x = self.x + diag_x
                test_y = self.y + diag_y
                if dungeon.is_walkable(test_x, test_y):
                    # Check if this gets us closer
                    new_dist = abs(player_x - test_x) + abs(player_y - test_y)
                    if new_dist < distance:
                        return (diag_x, diag_y)
        
        # All moves blocked
        return None


class NPC(Entity):
    """Non-player character (shopkeeper, etc.)."""
    
    def __init__(self, x: int, y: int, name: str = "NPC", npc_type: str = "shopkeeper"):
        """
        Initialize an NPC.
        
        Args:
            x: X position
            y: Y position
            name: NPC name
            npc_type: Type of NPC
        """
        super().__init__(x, y, 'N', (0, 255, 0))
        self.name = name
        self.npc_type = npc_type

