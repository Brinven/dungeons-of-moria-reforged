"""Dungeon gameplay scene."""

import pygame
import random
import json
import os
from typing import List, Optional
from .base_scene import BaseScene
from ..config import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE, COLOR_BLACK,
    MAP_WIDTH, MAP_HEIGHT, DATA_DIR
)
from ..world.dungeon_gen import Dungeon
from ..world.entities import Player, Monster
from ..core.input import is_movement_key, get_movement_direction, is_action_key
from ..core.rendering import TileRenderer, EntityRenderer
from ..systems.combat import CombatSystem
from ..systems.line_of_sight import LineOfSight
from ..systems.spells import SpellSystem, SpellType
from ..items.item_restrictions import ItemRestrictions
from ..items.affixes import AffixSystem, Item, Affix
from ..items.base_items import BaseItem, ItemType
from ..items.loot_tables import LootTable
from ..scenes.game_over import GameOverScene
from ..systems.inventory_ui import use_potion, equip_item, render_inventory


class DungeonScene(BaseScene):
    """Main dungeon gameplay scene."""
    
    def __init__(self, engine):
        """Initialize the dungeon scene."""
        super().__init__(engine)
        self.dungeon: Optional[Dungeon] = None
        self.player: Optional[Player] = None
        self.monsters: List[Monster] = []
        sprite_mgr = getattr(engine, 'sprite_manager', None)
        self.tile_renderer = TileRenderer(sprite_mgr, style='dungeon')
        self.entity_renderer = EntityRenderer(sprite_mgr)
        self.camera_x = 0
        self.camera_y = 0
        self.turn_count = 0
        self.font = None
        self.items_on_ground: List[tuple] = []  # List of (x, y, item) tuples
        self.affix_system: Optional[AffixSystem] = None
        self.loot_table: Optional[LootTable] = None
        self.show_inventory = False
        self.inventory_font = None
        self.inventory_scroll_offset = 0  # For scrolling inventory
        self.notifications: List[tuple] = []  # List of (message, color, time_left) tuples
        self.visited_tiles: set = set()  # For minimap fog of war
        self.arrows: List[tuple] = []  # List of (x, y, dx, dy, frames_left, color) for arrow/spell visuals
        self._initial_monster_count = 0
        self._low_monster_notified = False
        self.death_loot_location: Optional[tuple] = None  # (x, y) location of death-dropped loot
        # Spell slots (9 slots, None means empty)
        self.spell_slots: List[Optional[str]] = [None] * 9  # Index 0-8, mapped to keys 1-9
        self._initialized = False

    def initialize(self):
        """Initialize the dungeon scene."""
        pygame.key.set_repeat(200, 100)

        if self._initialized:
            # Re-entering existing dungeon — reposition player at stairs
            if self.player and self.dungeon and self.dungeon.stairs_up:
                self.player.x, self.player.y = self.dungeon.stairs_up
            self._update_camera()
            return

        self._initialized = True

        # Create dungeon
        self.dungeon = Dungeon()
        self.dungeon.generate()
        
        # Create player at stairs up position (preserve existing player if provided)
        if not self.player:
            if self.dungeon.stairs_up:
                start_x, start_y = self.dungeon.stairs_up
                # Use default Fighter class if no player provided
                self.player = Player(start_x, start_y)
            else:
                # Fallback: find any floor tile
                pos = self.dungeon.get_random_floor_position()
                if pos:
                    self.player = Player(pos[0], pos[1])
                else:
                    self.player = Player(MAP_WIDTH // 2, MAP_HEIGHT // 2)
        else:
            # Player already exists (from town), just position them at stairs
            if self.dungeon.stairs_up:
                start_x, start_y = self.dungeon.stairs_up
                self.player.x = start_x
                self.player.y = start_y
            else:
                pos = self.dungeon.get_random_floor_position()
                if pos:
                    self.player.x = pos[0]
                    self.player.y = pos[1]
        
        # Spawn monsters from JSON data
        self.monsters = []
        self.combat_system = CombatSystem()
        self._spawn_monsters()
        
        # Initialize camera
        self._update_camera()
        
        # Initialize fonts
        self.font = pygame.font.Font(None, 24)
        self.inventory_font = pygame.font.Font(None, 20)
        self.small_font = pygame.font.Font(None, 16)
        
        # Load items and affixes
        self._load_item_system()
        
        # Initialize spell slots for spell-casting classes
        self._initialize_spell_slots()
        
        self.turn_count = 0
        
    def cleanup(self):
        """Cleanup when leaving the scene."""
        pass
        
    def handle_events(self, events: List[pygame.event.Event]):
        """Handle input events."""
        # Disable key repeat when in inventory/menus to prevent interference
        if self.show_inventory:
            pygame.key.set_repeat(0)  # Disable key repeat
        else:
            pygame.key.set_repeat(200, 100)  # Enable key repeat for movement
        
        # Check for held keys (for continuous movement)
        keys = pygame.key.get_pressed()
        shift_held = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
        
        for event in events:
            if event.type == pygame.KEYDOWN:
                if self.show_inventory:
                    # --- Inventory mode: only inventory keys ---
                    if is_action_key(event.key, "inventory") or is_action_key(event.key, "escape"):
                        self.show_inventory = False
                    elif event.key == pygame.K_UP:
                        self.inventory_scroll_offset = max(0, self.inventory_scroll_offset - 1)
                    elif event.key == pygame.K_DOWN:
                        max_scroll = max(0, len(self.player.inventory.items) - 9)
                        self.inventory_scroll_offset = min(max_scroll, self.inventory_scroll_offset + 1)
                    else:
                        # Map both row keys (1-9) and numpad keys (KP1-KP9) to item index
                        item_index = self._get_number_key(event.key)
                        if item_index is not None:
                            index = item_index + self.inventory_scroll_offset
                            if not self._use_potion_from_inventory(index):
                                self._equip_item_from_inventory(index)
                else:
                    # --- Normal gameplay mode ---
                    if is_movement_key(event.key):
                        shift_held = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
                        dx, dy = get_movement_direction(event.key)
                        self._try_move_player(dx, dy, shift_held=shift_held)
                    elif is_action_key(event.key, "inventory"):
                        self.show_inventory = True
                        self.inventory_scroll_offset = 0
                    elif event.key == pygame.K_t:
                        from ..scenes.town import TownScene
                        town = TownScene(self.engine, self.player)
                        town.stored_dungeon = self
                        self.engine.set_scene(town)
                    elif is_action_key(event.key, "escape"):
                        from ..scenes.pause_menu import PauseMenuScene
                        pause = PauseMenuScene(self.engine, self, self.player)
                        self.engine.set_scene(pause)
                    elif event.key >= pygame.K_1 and event.key <= pygame.K_9:
                        slot_index = event.key - pygame.K_1
                        if SpellSystem.can_cast_spell(self.player):
                            self._cast_spell_from_slot(slot_index)
                    
    def _try_move_player(self, dx: int, dy: int, shift_held: bool = False):
        """Try to move the player."""
        new_x = self.player.x + dx
        new_y = self.player.y + dy
        
        # Check for ranged attack first (if player has bow or can cast spells)
        # If shift is held, always try to attack without moving
        has_bow = self.combat_system.is_ranged_weapon(self.player)
        can_cast = SpellSystem.can_cast_spell(self.player)
        
        if (has_bow or can_cast) and (shift_held or dx == 0 and dy == 0):
            # Check for monsters in ranged attack range (1-5 tiles)
            # Prioritize monsters in the direction player is moving
            target_monster = None
            best_distance = 999
            
            for monster in self.monsters:
                if self.combat_system.can_attack(self.player, monster, ranged=True):
                    # Check line of sight
                    if not LineOfSight.has_line_of_sight(self.dungeon, self.player.x, self.player.y, monster.x, monster.y):
                        continue  # Can't see through walls
                    
                    # Check if monster is in movement direction
                    monster_dx = monster.x - self.player.x
                    monster_dy = monster.y - self.player.y
                    
                    # If moving toward monster (same direction), prefer closer ones
                    in_direction = False
                    if dx != 0 and monster_dx != 0 and (monster_dx * dx > 0):
                        in_direction = True
                    if dy != 0 and monster_dy != 0 and (monster_dy * dy > 0):
                        in_direction = True
                    if dx == 0 and dy == 0:
                        in_direction = True  # Standing still, any in range
                    
                    # If shift is held or standing still, any monster in range/direction works
                    if shift_held or dx == 0 and dy == 0:
                        in_direction = True  # Allow any direction when shift is held
                    
                    if in_direction:
                        distance = abs(monster_dx) + abs(monster_dy)
                        if distance < best_distance:
                            target_monster = monster
                            best_distance = distance
            
            if target_monster:
                # Ranged attack or spell - don't move, just attack
                if has_bow:
                    self._attack_monster(target_monster, ranged=True)
                    self.turn_count += 1
                    self._update_monsters()
                    return
                elif can_cast:
                    # Use first available spell for backward compatibility with shift+move
                    available_spells = SpellSystem.get_available_spells(self.player)
                    if available_spells:
                        spell_type = available_spells[0]
                        if SpellSystem.has_enough_mana(self.player, spell_type):
                            self._cast_spell(target_monster, spell_type)
                            self.turn_count += 1
                            self._update_monsters()
                            return
                    else:
                        self.notifications.append(("Not enough mana!", (255, 0, 0), 90))
                        return  # Don't move if trying to cast but no mana
        
        # Check if position is walkable
        if not self.dungeon.is_walkable(new_x, new_y):
            return
            
        # Check for monster at target position (melee)
        monster_at_pos = None
        for monster in self.monsters:
            if monster.x == new_x and monster.y == new_y:
                monster_at_pos = monster
                break
                
        # Check for item at target position OR adjacent (within 1 tile range)
        item_data_found = None
        for item_data in self.items_on_ground:
            item_x, item_y = item_data[0], item_data[1]
            # Check if item is at target position OR adjacent (within 1 tile)
            distance = abs(item_x - new_x) + abs(item_y - new_y)
            if distance <= 1:  # Adjacent or on the tile
                item_data_found = item_data  # Store the entire tuple
                break
                
        if monster_at_pos:
            # Attack monster (melee)
            self._attack_monster(monster_at_pos, ranged=False)
        elif item_data_found:
            # Pick up item
            item = item_data_found[2]  # Get item from tuple
            item_name = item.get_name()
            
            # Check if item can be auto-equipped (weapon, armor, or ring)
            auto_equipped = False
            if item.base_item.item_type != ItemType.POTION and item.base_item.item_type != ItemType.MISC:
                # Check if player can equip this item
                can_equip = ItemRestrictions.can_equip_item(
                    self.player.char_class,
                    item.base_item.item_id,
                    item.base_item.item_type
                )
                
                if can_equip:
                    # Try to auto-equip if slot is empty
                    if item.base_item.item_type == ItemType.WEAPON and not self.player.equipment.weapon:
                        self.player.equipment.weapon = item
                        auto_equipped = True
                        self.player.update_stats_from_equipment()
                    elif item.base_item.item_type == ItemType.ARMOR and not self.player.equipment.armor:
                        self.player.equipment.armor = item
                        auto_equipped = True
                        self.player.update_stats_from_equipment()
                    elif item.base_item.item_type == ItemType.RING and not self.player.equipment.ring:
                        self.player.equipment.ring = item
                        auto_equipped = True
                        self.player.update_stats_from_equipment()
            
            if auto_equipped:
                # Item was auto-equipped
                self.notifications.append((f"Picked up and equipped: {item_name}", (0, 255, 0), 120))
            else:
                # Add to inventory
                if self.player.inventory.add_item(item):
                    self.notifications.append((f"Picked up: {item_name}", (0, 255, 0), 120))
                else:
                    # Inventory full, can't pick up
                    self.notifications.append((f"Inventory full! Cannot pick up: {item_name}", (255, 0, 0), 120))
                    return  # Don't move if can't pick up
            
            # Remove item from ground (use the actual item_data tuple we found)
            self.items_on_ground.remove(item_data_found)
            self.player.move(dx, dy)
            self._update_camera()
            # Mark tile as visited for minimap
            self.visited_tiles.add((new_x, new_y))
        else:
            # Move player
            self.player.move(dx, dy)
            self._update_camera()
            # Mark tile as visited for minimap
            self.visited_tiles.add((self.player.x, self.player.y))
            
        # Advance turn
        self.turn_count += 1
        
        # Regenerate HP (1 point every 15 turns)
        self.player.hp_regen_counter = getattr(self.player, 'hp_regen_counter', 0) + 1
        if self.player.hp_regen_counter >= 15:
            if self.player.stats.hp < self.player.stats.max_hp:
                self.player.stats.hp += 1
            self.player.hp_regen_counter = 0

        # Regenerate mana (1 point every 3 turns)
        if hasattr(self.player, 'mana_regen_counter'):
            self.player.mana_regen_counter += 1
            if self.player.mana_regen_counter >= 3:
                if self.player.stats.mana < self.player.stats.max_mana:
                    self.player.stats.mana += 1
                self.player.mana_regen_counter = 0
        
        # Let monsters act
        self._update_monsters()
        
        # Update arrows
        self._update_arrows()
        
        # Check for low monster count
        self._check_low_monster_count()
        
    def _spawn_monsters(self):
        """Spawn monsters from JSON data."""
        monsters_file = os.path.join(DATA_DIR, "monsters.json")
        try:
            with open(monsters_file, 'r') as f:
                monster_data = json.load(f)
                
            # Spawn 10-15 monsters
            num_monsters = random.randint(10, 15)
            player_level = self.player.level
            
            for _ in range(num_monsters):
                pos = self.dungeon.get_random_floor_position()
                if pos and pos != (self.player.x, self.player.y):
                    # Pick random monster type
                    monster_type = random.choice(monster_data)
                    # Scale monster level based on player level
                    # Base level from JSON, then add random variation
                    base_level = monster_type.get('level', 1)
                    # Scale: player_level - 2 to player_level + 2, but at least base_level
                    min_level = max(base_level, player_level - 2)
                    max_level = player_level + 2
                    monster_level = random.randint(min_level, max_level)
                    
                    # Scale HP and damage with level (25% compound growth per level)
                    level_multiplier = 1.25 ** (monster_level - 1)
                    scaled_hp = int(monster_type['hp'] * level_multiplier)
                    scaled_damage = int(monster_type['damage'] * level_multiplier)
                    scaled_xp = int(monster_type['xp'] * level_multiplier)
                    
                    monster = Monster(
                        pos[0], pos[1],
                        name=monster_type['name'],
                        hp=scaled_hp,
                        damage=scaled_damage,
                        xp=scaled_xp,
                        level=monster_level
                    )
                    # Color will be set dynamically based on player level
                    self.monsters.append(monster)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            # Fallback to default monster if file not found
            print(f"Error loading monsters: {e}")
            for _ in range(10):
                pos = self.dungeon.get_random_floor_position()
                if pos and pos != (self.player.x, self.player.y):
                    monster = Monster(pos[0], pos[1], "Goblin", hp=20, damage=5, xp=10, level=1)
                    self.monsters.append(monster)
                    
    def _attack_monster(self, monster: Monster, ranged: bool = False):
        """Player attacks a monster using combat system."""
        result = self.combat_system.attack(self.player, monster)
        
        # Add damage notification
        if result.hit:
            attack_type = "shoots" if ranged else "slashes"
            if result.is_critical:
                self.notifications.append(
                    (f"CRITICAL HIT! You {attack_type} {monster.name} for {result.damage} pts of damage!", (255, 255, 0), 150)
                )
            else:
                self.notifications.append(
                    (f"You {attack_type} {monster.name} for {result.damage} pts of damage", (255, 200, 0), 120)
                )
        else:
            self.notifications.append(
                (f"You miss {monster.name}!", (150, 150, 150), 90)
            )
        
        if result.killed:
            # Monster dies - give XP
            self.player.experience += monster.xp_value
            # Check for level up
            if self.player.experience >= self.player.experience_to_next:
                self._level_up()
            # Drop gold (30% chance, 5-20 gold)
            if random.random() < 0.3:
                gold_amount = random.randint(5, 20)
                self.player.gold += gold_amount
                self.notifications.append((f"+{gold_amount} gold", (255, 215, 0), 90))  # Gold color
            # Drop item
            if self.loot_table:
                dropped_item = self.loot_table.generate_drop(drop_chance=0.4)
                if dropped_item:
                    # Ensure item drops on walkable tile - use same robust logic as death drops
                    drop_x, drop_y = None, None
                    # First try monster's position if walkable
                    if self.dungeon.is_walkable(monster.x, monster.y):
                        drop_x, drop_y = monster.x, monster.y
                    else:
                        # Find nearest walkable tile
                        walkable_pos = self._find_nearest_walkable_tile(monster.x, monster.y, max_radius=10)
                        if walkable_pos:
                            drop_x, drop_y = walkable_pos
                        else:
                            # Last resort: random floor position
                            fallback_pos = self.dungeon.get_random_floor_position()
                            if fallback_pos:
                                drop_x, drop_y = fallback_pos
                    # Final verification
                    if drop_x is not None and not self.dungeon.is_walkable(drop_x, drop_y):
                        fallback_pos = self.dungeon.get_random_floor_position()
                        if fallback_pos:
                            drop_x, drop_y = fallback_pos
                    if drop_x is not None:
                        self.items_on_ground.append((drop_x, drop_y, dropped_item))
            # Remove monster
            self.monsters.remove(monster)
            
            # Check if this was the last monster
            if len(self.monsters) == 0:
                self.notifications.append(("All monsters defeated! Return to town to enter a new dungeon.", (0, 255, 0), 300))
            
        # Add arrow visual for ranged attacks
        if ranged:
            # Calculate direction to monster
            dx_dir = 0 if monster.x == self.player.x else (1 if monster.x > self.player.x else -1)
            dy_dir = 0 if monster.y == self.player.y else (1 if monster.y > self.player.y else -1)
            # Add arrow animation (10 frames, white for arrows)
            self.arrows.append((self.player.x, self.player.y, dx_dir, dy_dir, 10))
            
    def _initialize_spell_slots(self):
        """Initialize spell slots with available spells for player class."""
        if not SpellSystem.can_cast_spell(self.player):
            return
        
        available_spells = SpellSystem.get_available_spells(self.player)
        # Fill first slots with available spells
        for i, spell_type in enumerate(available_spells):
            if i < 9:
                self.spell_slots[i] = spell_type
    
    def _cast_spell_from_slot(self, slot_index: int):
        """Cast spell from a spell slot (0-8, mapped to keys 1-9)."""
        if slot_index < 0 or slot_index >= 9:
            return

        spell_type = self.spell_slots[slot_index]
        if not spell_type:
            return

        # Heal is a self-targeting spell — no monster needed
        if spell_type == SpellType.HEAL:
            self._cast_heal_spell()
            self.turn_count += 1
            self._update_monsters()
            return

        # Find nearest monster in range for offensive spells
        target_monster = None
        best_distance = 999

        for monster in self.monsters:
            if self.combat_system.can_attack(self.player, monster, ranged=True):
                if not LineOfSight.has_line_of_sight(self.dungeon, self.player.x, self.player.y, monster.x, monster.y):
                    continue
                distance = abs(monster.x - self.player.x) + abs(monster.y - self.player.y)
                if distance < best_distance:
                    target_monster = monster
                    best_distance = distance

        if target_monster:
            self._cast_spell(target_monster, spell_type)
            self.turn_count += 1
            self._update_monsters()
    
    def _cast_spell(self, monster: Monster, spell_type: Optional[str] = None):
        """Player casts a spell at a monster."""
        # Use default spell if none specified (backward compatibility)
        if spell_type is None:
            available_spells = SpellSystem.get_available_spells(self.player)
            spell_type = available_spells[0] if available_spells else None
        
        if not spell_type:
            return
        
        spell_info = SpellSystem.get_spell_info(spell_type)
        if not spell_info:
            return
        
        spell_cost = SpellSystem.get_spell_cost(self.player, spell_type)
        
        if self.player.stats.mana < spell_cost:
            self.notifications.append(("Not enough mana!", (255, 0, 0), 90))
            return
        
        # Calculate spell damage
        spell_damage = SpellSystem.get_spell_damage(self.player, spell_type)
        
        # Apply damage
        if monster.stats:
            alive = monster.stats.take_damage(spell_damage)
            killed = not alive
        else:
            killed = False
        
        # Consume mana
        self.player.stats.mana -= spell_cost
        
        # Handle spell-specific effects
        heal_amount = 0
        if spell_type == SpellType.LIFE_TAP:
            # Life Tap: heal for half damage dealt
            heal_amount = spell_damage // 2
            self.player.stats.heal(heal_amount)
        
        if spell_type == SpellType.ICE_BOLT:
            # Ice Bolt: apply freeze effect (2-16 turns)
            freeze_turns = random.randint(2, 16)
            monster.frozen_turns = freeze_turns
            monster.freeze_skip_move = False  # Reset skip flag
        
        # Add notification
        spell_name = spell_info.name
        if killed:
            kill_msg = f"You cast {spell_name} on {monster.name} for {spell_damage} pts - KILLED!"
            if heal_amount > 0:
                kill_msg += f" (+{heal_amount} HP)"
            self.notifications.append((kill_msg, (255, 200, 0), 120))
            # Monster dies - give XP
            self.player.experience += monster.xp_value
            # Check for level up
            if self.player.experience >= self.player.experience_to_next:
                self._level_up()
            # Drop gold (30% chance, 5-20 gold)
            if random.random() < 0.3:
                gold_amount = random.randint(5, 20)
                self.player.gold += gold_amount
                self.notifications.append((f"+{gold_amount} gold", (255, 215, 0), 90))
            # Drop item
            if self.loot_table:
                dropped_item = self.loot_table.generate_drop(drop_chance=0.4)
                if dropped_item:
                    # Ensure item drops on walkable tile - use same robust logic as death drops
                    drop_x, drop_y = None, None
                    # First try monster's position if walkable
                    if self.dungeon.is_walkable(monster.x, monster.y):
                        drop_x, drop_y = monster.x, monster.y
                    else:
                        # Find nearest walkable tile
                        walkable_pos = self._find_nearest_walkable_tile(monster.x, monster.y, max_radius=10)
                        if walkable_pos:
                            drop_x, drop_y = walkable_pos
                        else:
                            # Last resort: random floor position
                            fallback_pos = self.dungeon.get_random_floor_position()
                            if fallback_pos:
                                drop_x, drop_y = fallback_pos
                    # Final verification
                    if drop_x is not None and not self.dungeon.is_walkable(drop_x, drop_y):
                        fallback_pos = self.dungeon.get_random_floor_position()
                        if fallback_pos:
                            drop_x, drop_y = fallback_pos
                    if drop_x is not None:
                        self.items_on_ground.append((drop_x, drop_y, dropped_item))
            # Remove monster
            self.monsters.remove(monster)
            
            # Check if this was the last monster
            if len(self.monsters) == 0:
                self.notifications.append(("All monsters defeated! Return to town to enter a new dungeon.", (0, 255, 0), 300))
        else:
            damage_msg = f"You cast {spell_name} on {monster.name} for {spell_damage} pts of damage"
            if heal_amount > 0:
                damage_msg += f" (+{heal_amount} HP)"
            if spell_type == SpellType.ICE_BOLT:
                damage_msg += f" (Frozen {monster.frozen_turns} turns)"
            self.notifications.append((damage_msg, (255, 200, 0), 120))
        
        # Add spell visual (colored based on spell type)
        dx_dir = 0 if monster.x == self.player.x else (1 if monster.x > self.player.x else -1)
        dy_dir = 0 if monster.y == self.player.y else (1 if monster.y > self.player.y else -1)
        spell_color = spell_info.color
        # Store color with arrow
        self.arrows.append((self.player.x, self.player.y, dx_dir, dy_dir, 10, spell_color))
            
    def _cast_heal_spell(self):
        """Cast the Heal spell (self-targeting)."""
        spell_info = SpellSystem.get_spell_info(SpellType.HEAL)
        spell_cost = SpellSystem.get_spell_cost(self.player, SpellType.HEAL)

        if self.player.stats.mana < spell_cost:
            self.notifications.append(("Not enough mana!", (255, 0, 0), 90))
            return

        # Heal amount scales with intelligence + level
        heal_amount = SpellSystem.get_base_spell_damage(self.player)
        self.player.stats.mana -= spell_cost
        self.player.stats.heal(heal_amount)
        self.notifications.append(
            (f"You cast Heal for +{heal_amount} HP (cost {spell_cost} MP)", (0, 255, 0), 120)
        )

    def _update_monsters(self):
        """Update monster AI and actions."""
        for monster in self.monsters[:]:  # Copy list to avoid modification during iteration
            if not monster.stats.is_alive():
                self.monsters.remove(monster)
                # Check if this was the last monster
                if len(self.monsters) == 0:
                    self.notifications.append(("All monsters defeated! Return to town to enter a new dungeon.", (0, 255, 0), 300))
                continue
            
            # Update freeze effect
            if monster.frozen_turns > 0:
                # Freeze effect: can only move every other turn
                if monster.freeze_skip_move:
                    # This turn is skipped, next turn they can move
                    monster.freeze_skip_move = False
                    monster.frozen_turns -= 1
                    # Skip this turn due to freeze (don't move or attack)
                    continue
                else:
                    # This turn they can act, next turn will be skipped
                    monster.freeze_skip_move = True
                    monster.frozen_turns -= 1
                
            # Check if monster is adjacent to player - attack if so
            distance = abs(monster.x - self.player.x) + abs(monster.y - self.player.y)
            if distance == 1:
                # Adjacent - attack player
                self._monster_attack_player(monster)
            else:
                # Not adjacent - try to move toward player
                move = monster.get_ai_move(self.player.x, self.player.y, self.dungeon)
                if move:
                    dx, dy = move
                    new_x = monster.x + dx
                    new_y = monster.y + dy
                    
                    # Check if player is at target position (shouldn't happen if distance > 1, but safety check)
                    if new_x == self.player.x and new_y == self.player.y:
                        # Monster attacks player
                        self._monster_attack_player(monster)
                    elif self.dungeon.is_walkable(new_x, new_y):
                        # Check if another monster is there
                        monster_blocking = any(m.x == new_x and m.y == new_y 
                                             for m in self.monsters if m != monster)
                        if not monster_blocking:
                            monster.move(dx, dy)
                        
    def _monster_attack_player(self, monster: Monster):
        """Monster attacks player using combat system."""
        result = self.combat_system.attack(monster, self.player)

        if result.hit:
            if result.is_critical:
                self.notifications.append(
                    (f"CRITICAL HIT! {monster.name} slashes YOU for {result.damage} pts!", (255, 100, 0), 150)
                )
            else:
                self.notifications.append(
                    (f"{monster.name} hits YOU for {result.damage} pts", (255, 0, 0), 120)
                )
        elif result.dodged:
            # Monk dodge — show special message and try counter-attack
            self.notifications.append(
                (f"You dodge {monster.name}'s attack!", (0, 200, 255), 100)
            )
            # 50% chance to counter-attack on dodge
            if random.random() < 0.50 and monster.stats.is_alive():
                counter = self.combat_system.attack(self.player, monster)
                if counter.hit:
                    msg = f"COUNTER! You strike {monster.name} for {counter.damage} pts!"
                    self.notifications.append((msg, (0, 255, 200), 120))
                    if counter.killed:
                        self.player.experience += monster.xp_value
                        if self.player.experience >= self.player.experience_to_next:
                            self._level_up()
                        if self.loot_table:
                            dropped_item = self.loot_table.generate_drop(drop_chance=0.4)
                            if dropped_item:
                                drop_pos = self._find_drop_position_near(monster.x, monster.y)
                                if drop_pos:
                                    self.items_on_ground.append((*drop_pos, dropped_item))
                        self.monsters.remove(monster)
                        if len(self.monsters) == 0:
                            self.notifications.append(
                                ("All monsters defeated! Return to town.", (0, 255, 0), 300))
        else:
            self.notifications.append(
                (f"{monster.name} misses YOU!", (150, 150, 150), 90)
            )

        if not self.player.stats.is_alive():
            self._handle_player_death()

    def _find_drop_position_near(self, x: int, y: int) -> Optional[tuple]:
        """Find a walkable drop position near given coords."""
        if self.dungeon.is_walkable(x, y):
            return (x, y)
        pos = self._find_nearest_walkable_tile(x, y, max_radius=5)
        if pos:
            return pos
        return self.dungeon.get_random_floor_position()
            
    def _load_item_system(self):
        """Load items, prefixes, and suffixes from JSON files."""
        try:
            # Load base items
            items_file = os.path.join(DATA_DIR, "items.json")
            base_items = []
            if os.path.exists(items_file):
                with open(items_file, 'r') as f:
                    items_data = json.load(f)
                    for item_data in items_data:
                        base_item = BaseItem(
                            item_id=item_data['item_id'],
                            name=item_data['name'],
                            item_type=ItemType(item_data['item_type']),
                            base_value=item_data.get('base_value', 0),
                            description=item_data.get('description', '')
                        )
                        base_items.append(base_item)
            
            # Load prefixes and suffixes
            prefixes_file = os.path.join(DATA_DIR, "prefixes.json")
            suffixes_file = os.path.join(DATA_DIR, "suffixes.json")
            
            prefixes = []
            if os.path.exists(prefixes_file):
                with open(prefixes_file, 'r') as f:
                    prefixes_data = json.load(f)
                    prefixes = [Affix.from_dict(p) for p in prefixes_data]
                    
            suffixes = []
            if os.path.exists(suffixes_file):
                with open(suffixes_file, 'r') as f:
                    suffixes_data = json.load(f)
                    suffixes = [Affix.from_dict(s) for s in suffixes_data]
            
            # Create affix system and loot table
            self.affix_system = AffixSystem(prefixes, suffixes)
            self.loot_table = LootTable(self.affix_system, base_items)
        except Exception as e:
            print(f"Error loading item system: {e}")
            # Create empty system as fallback
            self.affix_system = AffixSystem([], [])
            self.loot_table = None
            
    @staticmethod
    def _get_number_key(key: int) -> Optional[int]:
        """Map a key press to item index 0-8. Supports both row and numpad keys."""
        if pygame.K_1 <= key <= pygame.K_9:
            return key - pygame.K_1
        if pygame.K_KP1 <= key <= pygame.K_KP9:
            return key - pygame.K_KP1
        return None

    def _use_potion_from_inventory(self, index: int) -> bool:
        item = self.player.inventory.get_item(index)
        if not item:
            return False
        if item.base_item.item_type != ItemType.POTION:
            return False
        if use_potion(self.player, index):
            self.notifications.append(
                (f"Used {item.get_name()}", (0, 255, 0), 90))
            return True
        # Potion exists but can't be used (e.g. mana potion on non-mana class)
        self.notifications.append(
            (f"Can't use {item.get_name()}!", (255, 165, 0), 90))
        return True  # consumed the key press even though potion wasn't used

    def _equip_item_from_inventory(self, index: int):
        equip_item(self.player, index, self.notifications)
            
    def _level_up(self):
        """Handle player level up."""
        self.player.level += 1
        self.player.experience -= self.player.experience_to_next
        self.player.experience_to_next = int(self.player.experience_to_next * 1.5)
        
        # Increase base stats
        self.player.base_stats.max_hp += 10
        self.player.base_stats.hp = self.player.base_stats.max_hp  # Full heal on level up
        self.player.base_stats.strength += 2
        self.player.base_stats.constitution += 1
        self.player.base_stats.dexterity += 1
        # Increase mana for magic users
        if self.player.base_stats.max_mana > 0:
            self.player.base_stats.max_mana += 2
            self.player.base_stats.mana = self.player.base_stats.max_mana  # Full mana on level up
        
        # Update stats with equipment
        self.player.update_stats_from_equipment()
            
    def _update_camera(self):
        """Update camera position to center on player."""
        # Center camera on player
        self.camera_x = self.player.x - (WINDOW_WIDTH // TILE_SIZE) // 2
        self.camera_y = self.player.y - (WINDOW_HEIGHT // TILE_SIZE) // 2
        
        # Clamp camera to dungeon bounds
        self.camera_x = max(0, min(self.camera_x, MAP_WIDTH - WINDOW_WIDTH // TILE_SIZE))
        self.camera_y = max(0, min(self.camera_y, MAP_HEIGHT - WINDOW_HEIGHT // TILE_SIZE))
        
    def update(self):
        """Update scene state."""
        # Update notifications (decrease time_left)
        self.notifications = [(msg, color, time - 1) for msg, color, time in self.notifications if time > 0]
        
        # Update arrows
        self._update_arrows()
        
        # Check for low monster count
        self._check_low_monster_count()
        
        # Check if player is still alive
        if not self.player.stats.is_alive():
            self._handle_player_death()
            
    def _find_nearest_walkable_tile(self, x: int, y: int, max_radius: int = 5) -> Optional[tuple]:
        """
        Find the nearest walkable tile to the given coordinates.
        
        Args:
            x: X coordinate
            y: Y coordinate
            max_radius: Maximum search radius
            
        Returns:
            Tuple of (x, y) if found, None otherwise
        """
        # Check the starting position first
        if self.dungeon.is_walkable(x, y):
            return (x, y)
        
        # Search in expanding radius
        for radius in range(1, max_radius + 1):
            for dx in range(-radius, radius + 1):
                for dy in range(-radius, radius + 1):
                    # Only check tiles at this exact distance (manhattan distance)
                    if abs(dx) + abs(dy) == radius:
                        check_x = x + dx
                        check_y = y + dy
                        if self.dungeon.is_walkable(check_x, check_y):
                            return (check_x, check_y)
        
        return None
        
    def _update_arrows(self):
        """Update arrow/spell animations."""
        new_arrows = []
        for arrow_data in self.arrows:
            if len(arrow_data) == 6:
                x, y, dx, dy, frames, color = arrow_data
                if frames > 0:
                    new_arrows.append((x + dx, y + dy, dx, dy, frames - 1, color))
            else:
                x, y, dx, dy, frames = arrow_data
                if frames > 0:
                    new_arrows.append((x + dx, y + dy, dx, dy, frames - 1))
        self.arrows = new_arrows
        
    def _check_low_monster_count(self):
        """Check if monster count is low and show notification."""
        if not hasattr(self, '_initial_monster_count'):
            self._initial_monster_count = len(self.monsters)
            
        current_count = len(self.monsters)
        threshold = max(3, int(self._initial_monster_count * 0.1))
        
        if current_count <= threshold and current_count > 0:
            # Check if we already showed this notification
            if not hasattr(self, '_low_monster_notified') or not self._low_monster_notified:
                self.notifications.append((f"Warning: Only {current_count} monsters remaining!", (255, 165, 0), 180))
                self._low_monster_notified = True
                
    def _handle_player_death(self):
        """Handle player death based on death mode."""
        from ..world.death_mode import DeathMode

        death_mode = getattr(self.player, 'death_mode', DeathMode.PERMADEATH)
        if not isinstance(death_mode, DeathMode):
            try:
                death_mode = DeathMode(str(death_mode))
            except ValueError:
                death_mode = DeathMode.PERMADEATH

        if death_mode == DeathMode.PERMADEATH:
            game_over = GameOverScene(self.engine, self.turn_count)
            self.engine.set_scene(game_over)
            return

        # Corpse run — drop all items near stairs up
        drop_x, drop_y = self._find_drop_position()

        # Drop all equipped items
        for slot in ('weapon', 'armor', 'ring'):
            item = getattr(self.player.equipment, slot)
            if item:
                self.items_on_ground.append((drop_x, drop_y, item))
                setattr(self.player.equipment, slot, None)

        # Drop all inventory items
        for item in self.player.inventory.items[:]:
            self.items_on_ground.append((drop_x, drop_y, item))
            self.player.inventory.remove_item(item)

        # Store death loot location for minimap marker
        self.death_loot_location = (drop_x, drop_y)

        # Lose all gold and 10% XP
        self.player.gold = 0
        xp_loss = int(self.player.experience * 0.1)
        self.player.experience = max(0, self.player.experience - xp_loss)

        # Respawn in town at full HP
        from ..scenes.town import TownScene
        self.player.update_stats_from_equipment()
        self.player.stats.hp = self.player.stats.max_hp
        self.player.x = 15
        self.player.y = 10

        town = TownScene(self.engine, self.player)
        town.stored_dungeon = self
        town.notifications = [(f"You died! Respawned in town. Lost {xp_loss} XP and all items/gold.", (255, 0, 0), 300)]
        self.engine.set_scene(town)

    def _find_drop_position(self) -> tuple:
        """Find a walkable position to drop items, preferring stairs up."""
        if self.dungeon.stairs_up:
            sx, sy = self.dungeon.stairs_up
            if self.dungeon.is_walkable(sx, sy):
                return (sx, sy)
            pos = self._find_nearest_walkable_tile(sx, sy, max_radius=10)
            if pos:
                return pos

        pos = self.dungeon.get_random_floor_position()
        if pos:
            return pos

        # Last resort
        fallback = self._find_nearest_walkable_tile(self.player.x, self.player.y, max_radius=10)
        return fallback or (self.player.x, self.player.y)
            
    def render(self, surface: pygame.Surface):
        """Render the dungeon scene."""
        surface.fill(COLOR_BLACK)
        
        # Calculate visible tile range
        tiles_x = WINDOW_WIDTH // TILE_SIZE
        tiles_y = WINDOW_HEIGHT // TILE_SIZE
        
        # Render tiles
        for y in range(tiles_y):
            for x in range(tiles_x):
                world_x = self.camera_x + x
                world_y = self.camera_y + y
                
                tile_type = self.dungeon.get_tile(world_x, world_y)
                screen_x = x * TILE_SIZE
                screen_y = y * TILE_SIZE
                self.tile_renderer.render_tile(surface, screen_x, screen_y, tile_type)
        
        # Render entities
        for y in range(tiles_y):
            for x in range(tiles_x):
                world_x = self.camera_x + x
                world_y = self.camera_y + y
                screen_x = x * TILE_SIZE
                screen_y = y * TILE_SIZE
                
                # Render monsters
                for monster in self.monsters:
                    if monster.x == world_x and monster.y == world_y:
                        monster_color = monster.get_color_for_player_level(self.player.level)
                        self.entity_renderer.render_entity(
                            surface, screen_x, screen_y, 'monster', monster_color,
                            char=monster.char,
                            sprite_key=f"monster_{monster.name.lower()}"
                        )

                # Render items on ground
                for item_x, item_y, item in self.items_on_ground:
                    if item_x == world_x and item_y == world_y:
                        self.entity_renderer.render_entity(
                            surface, screen_x, screen_y, 'item', (255, 255, 0),
                            sprite_key=f"item_{item.base_item.item_id}"
                        )

                # Render player
                if self.player.x == world_x and self.player.y == world_y:
                    self.entity_renderer.render_entity(
                        surface, screen_x, screen_y, 'player', self.player.color,
                        sprite_key=f"player_{self.player.char_class.value}"
                    )
        
        # Render arrows/spells
        for arrow_data in self.arrows:
            if len(arrow_data) == 6:
                arrow_x, arrow_y, dx, dy, frames, color = arrow_data
            else:
                arrow_x, arrow_y, dx, dy, frames = arrow_data
                color = (255, 255, 255)  # Default white for arrows
            world_arrow_x = arrow_x - self.camera_x
            world_arrow_y = arrow_y - self.camera_y
            if 0 <= world_arrow_x < tiles_x and 0 <= world_arrow_y < tiles_y:
                screen_arrow_x = world_arrow_x * TILE_SIZE + TILE_SIZE // 2
                screen_arrow_y = world_arrow_y * TILE_SIZE + TILE_SIZE // 2
                # Draw arrow/spell sprite with appropriate color
                # For spells, draw a small filled circle, for arrows a smaller one
                if color == (0, 0, 0):  # Black eldritch bolt
                    pygame.draw.circle(surface, color, (screen_arrow_x, screen_arrow_y), 4)
                    pygame.draw.circle(surface, (100, 0, 100), (screen_arrow_x, screen_arrow_y), 2)  # Purple glow
                elif color == (255, 0, 0):  # Red fireball
                    pygame.draw.circle(surface, color, (screen_arrow_x, screen_arrow_y), 4)
                    pygame.draw.circle(surface, (255, 150, 0), (screen_arrow_x, screen_arrow_y), 2)  # Orange center
                else:  # White arrow
                    pygame.draw.circle(surface, color, (screen_arrow_x, screen_arrow_y), 3)
        
        # Render UI (stats, etc.)
        self._render_ui(surface)
        
        # Render minimap
        self._render_minimap(surface)
        
        # Render inventory if open
        if self.show_inventory:
            self._render_inventory(surface)

        # Render notifications (on top of everything)
        self._render_notifications(surface)
        
    def _blit_with_bg(self, surface: pygame.Surface, text_surface: pygame.Surface,
                      x: int, y: int, pad: int = 4):
        """Blit text with a dark semi-transparent background for readability."""
        w = text_surface.get_width() + pad * 2
        h = text_surface.get_height() + pad
        bg = pygame.Surface((w, h), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 160))
        surface.blit(bg, (x - pad, y - pad // 2))
        surface.blit(text_surface, (x, y))

    def _render_ui(self, surface: pygame.Surface):
        """Render UI overlay with dark backgrounds for readability."""
        # Player stats
        hp_text = f"HP: {self.player.stats.hp}/{self.player.stats.max_hp}"
        mana_text = f"Mana: {self.player.stats.mana}/{self.player.stats.max_mana}" if self.player.stats.max_mana > 0 else ""
        gold_text = f"Gold: {self.player.gold}"
        level_text = f"Level: {self.player.level}"
        xp_text = f"XP: {self.player.experience}/{self.player.experience_to_next}"

        # Draw stats background panel
        y_offset = 10
        lines = [hp_text]
        if mana_text:
            lines.append(mana_text)
        lines.extend([gold_text, level_text, xp_text])

        # Monster count
        current_monsters = len(self.monsters)
        monster_text = ""
        monster_color = (200, 200, 200)
        if self._initial_monster_count > 0:
            threshold = max(3, int(self._initial_monster_count * 0.1))
            if current_monsters <= threshold and current_monsters > 0:
                monster_text = f"Monsters: {current_monsters} (LOW!)"
                monster_color = (255, 100, 0) if current_monsters <= 3 else (255, 165, 0)
            else:
                monster_text = f"Monsters: {current_monsters}"
            lines.append(monster_text)

        # Draw background panel for all stats
        panel_h = len(lines) * 25 + 10
        stats_bg = pygame.Surface((220, panel_h), pygame.SRCALPHA)
        stats_bg.fill((0, 0, 0, 160))
        surface.blit(stats_bg, (5, 5))

        # Render each stat line
        y_offset = 10
        hp_color = (255, 100, 100) if self.player.stats.hp < self.player.stats.max_hp * 0.3 else (255, 255, 255)
        surface.blit(self.font.render(hp_text, True, hp_color), (10, y_offset))
        y_offset += 25
        if mana_text:
            surface.blit(self.font.render(mana_text, True, (100, 150, 255)), (10, y_offset))
            y_offset += 25
        surface.blit(self.font.render(gold_text, True, (255, 255, 0)), (10, y_offset))
        y_offset += 25
        surface.blit(self.font.render(level_text, True, (255, 255, 255)), (10, y_offset))
        y_offset += 25
        surface.blit(self.font.render(xp_text, True, (200, 200, 255)), (10, y_offset))
        y_offset += 25
        if monster_text:
            surface.blit(self.font.render(monster_text, True, monster_color), (10, y_offset))

        # Spell toolbar
        if SpellSystem.can_cast_spell(self.player):
            self._render_spell_toolbar(surface)

        # Instructions bar at bottom
        if not self.show_inventory:
            inst_text = self.font.render("I: Inventory, T: Town, ESC: Menu", True, (200, 200, 200))
            inst_bg = pygame.Surface((WINDOW_WIDTH, 28), pygame.SRCALPHA)
            inst_bg.fill((0, 0, 0, 160))
            surface.blit(inst_bg, (0, WINDOW_HEIGHT - 30))
            surface.blit(inst_text, (10, WINDOW_HEIGHT - 28))

        # Flashing "all monsters defeated" banner
        if len(self.monsters) == 0 and self._initial_monster_count > 0:
            self._render_victory_banner(surface)

    def _render_victory_banner(self, surface: pygame.Surface):
        """Render a flashing centered banner when all monsters are defeated."""
        # Flash: visible 70% of the time (based on turn count for steady flash)
        import time
        pulse = int(time.time() * 3) % 2  # toggles every ~0.33s
        if pulse == 0:
            alpha = 220
        else:
            alpha = 160

        banner_font = pygame.font.Font(None, 40)
        text = banner_font.render("ALL MONSTERS DEFEATED — Press T for Town", True, (0, 255, 0))
        text_rect = text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 40))

        # Background
        bg_w = text_rect.width + 40
        bg_h = text_rect.height + 20
        bg = pygame.Surface((bg_w, bg_h), pygame.SRCALPHA)
        bg.fill((0, 0, 0, alpha))
        bg_rect = bg.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 40))
        surface.blit(bg, bg_rect)
        surface.blit(text, text_rect)
    
    def _render_spell_toolbar(self, surface: pygame.Surface):
        """Render spell toolbar at the bottom of the screen."""
        toolbar_height = 50
        toolbar_y = WINDOW_HEIGHT - toolbar_height - 30  # Above instructions
        
        # Draw toolbar background
        toolbar_rect = pygame.Rect(0, toolbar_y, WINDOW_WIDTH, toolbar_height)
        pygame.draw.rect(surface, (40, 40, 40), toolbar_rect)
        pygame.draw.rect(surface, (100, 100, 100), toolbar_rect, 2)
        
        # Calculate slot width
        slot_width = WINDOW_WIDTH // 9
        slot_padding = 5
        
        # Render each spell slot
        for i in range(9):
            slot_x = i * slot_width + slot_padding
            slot_rect = pygame.Rect(slot_x, toolbar_y + slot_padding, slot_width - slot_padding * 2, toolbar_height - slot_padding * 2)
            
            spell_type = self.spell_slots[i]
            
            # Slot background color (darker if empty)
            if spell_type:
                spell_info = SpellSystem.get_spell_info(spell_type)
                if spell_info:
                    # Check if player has enough mana
                    has_mana = SpellSystem.has_enough_mana(self.player, spell_type)
                    bg_color = (60, 60, 60) if has_mana else (40, 20, 20)
                else:
                    bg_color = (50, 50, 50)
            else:
                bg_color = (30, 30, 30)
            
            pygame.draw.rect(surface, bg_color, slot_rect)
            pygame.draw.rect(surface, (150, 150, 150), slot_rect, 1)
            
            # Render slot number (1-9)
            num_text = self.font.render(str(i + 1), True, (200, 200, 200))
            num_rect = num_text.get_rect(center=(slot_rect.centerx, slot_rect.y + 8))
            surface.blit(num_text, num_rect)
            
            # Render spell name if slot has spell
            if spell_type:
                spell_info = SpellSystem.get_spell_info(spell_type)
                if spell_info:
                    # Truncate name if too long
                    name = spell_info.name
                    if len(name) > 8:
                        name = name[:6] + ".."
                    
                    # Use smaller font for spell name
                    small_font = self.small_font
                    spell_text = small_font.render(name, True, spell_info.color)
                    spell_rect = spell_text.get_rect(center=(slot_rect.centerx, slot_rect.y + 25))
                    surface.blit(spell_text, spell_rect)
                    
                    # Show mana cost
                    cost = SpellSystem.get_spell_cost(self.player, spell_type)
                    cost_text = small_font.render(f"{cost} MP", True, (150, 150, 255))
                    cost_rect = cost_text.get_rect(center=(slot_rect.centerx, slot_rect.y + 40))
                    surface.blit(cost_text, cost_rect)
            
    def _render_inventory(self, surface: pygame.Surface):
        render_inventory(surface, self.player, self.font, self.inventory_font,
                         self.inventory_scroll_offset)
        
    def _render_minimap(self, surface: pygame.Surface):
        """Render minimap with fog of war."""
        from ..config import MINIMAP_SIZE, MINIMAP_TILE_SIZE
        
        minimap_x = WINDOW_WIDTH - MINIMAP_SIZE - 10
        minimap_y = 10
        minimap_width = MINIMAP_SIZE
        minimap_height = MINIMAP_SIZE
        
        # Draw minimap background
        pygame.draw.rect(surface, (20, 20, 20), 
                        (minimap_x, minimap_y, minimap_width, minimap_height))
        pygame.draw.rect(surface, (255, 255, 255), 
                        (minimap_x, minimap_y, minimap_width, minimap_height), 2)
        
        # Calculate scale
        scale_x = minimap_width / self.dungeon.width
        scale_y = minimap_height / self.dungeon.height
        
        # Draw visited tiles
        for x, y in self.visited_tiles:
            if 0 <= x < self.dungeon.width and 0 <= y < self.dungeon.height:
                tile_type = self.dungeon.get_tile(x, y)
                if tile_type == 'wall':
                    color = (100, 100, 100)  # Dark gray for walls
                else:
                    color = (60, 60, 60)  # Darker gray for floors
                    
                screen_x = minimap_x + int(x * scale_x)
                screen_y = minimap_y + int(y * scale_y)
                pygame.draw.rect(surface, color, 
                               (screen_x, screen_y, max(1, int(scale_x)), max(1, int(scale_y))))
        
        # Draw player position
        player_minimap_x = minimap_x + int(self.player.x * scale_x)
        player_minimap_y = minimap_y + int(self.player.y * scale_y)
        pygame.draw.circle(surface, (0, 0, 255), (player_minimap_x, player_minimap_y), 2)
        
        # Draw monsters (only if tile is visited)
        for monster in self.monsters:
            if (monster.x, monster.y) in self.visited_tiles:
                monster_minimap_x = minimap_x + int(monster.x * scale_x)
                monster_minimap_y = minimap_y + int(monster.y * scale_y)
                monster_color = monster.get_color_for_player_level(self.player.level)
                pygame.draw.circle(surface, monster_color, (monster_minimap_x, monster_minimap_y), 1)
        
        # Draw death loot marker (red X or cross)
        if self.death_loot_location:
            loot_x, loot_y = self.death_loot_location
            if (loot_x, loot_y) in self.visited_tiles:
                loot_minimap_x = minimap_x + int(loot_x * scale_x)
                loot_minimap_y = minimap_y + int(loot_y * scale_y)
                # Draw a red X marker
                marker_size = 3
                pygame.draw.line(surface, (255, 0, 0), 
                                (loot_minimap_x - marker_size, loot_minimap_y - marker_size),
                                (loot_minimap_x + marker_size, loot_minimap_y + marker_size), 2)
                pygame.draw.line(surface, (255, 0, 0),
                                (loot_minimap_x - marker_size, loot_minimap_y + marker_size),
                                (loot_minimap_x + marker_size, loot_minimap_y - marker_size), 2)
                
    def _render_notifications(self, surface: pygame.Surface):
        """Render pickup and other notifications with dark backgrounds."""
        y_offset = 120
        for msg, color, time_left in self.notifications:
            if time_left > 0:
                alpha = min(255, int(255 * (time_left / 60)))
                text_surface = self.font.render(msg, True, color)
                # Dark background behind notification
                bg_w = text_surface.get_width() + 12
                bg_h = text_surface.get_height() + 4
                bg = pygame.Surface((bg_w, bg_h), pygame.SRCALPHA)
                bg.fill((0, 0, 0, min(180, alpha)))
                surface.blit(bg, (6, y_offset - 2))
                text_surface.set_alpha(alpha)
                surface.blit(text_surface, (10, y_offset))
                y_offset += 30

