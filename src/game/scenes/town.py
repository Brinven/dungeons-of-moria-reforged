"""Town scene with shops."""

import pygame
import json
import os
from typing import List, Optional
from .base_scene import BaseScene
from ..config import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE, COLOR_BLACK,
    COLOR_WHITE, DATA_DIR
)
from ..world.entities import Player, NPC
from ..core.input import is_action_key, is_movement_key, get_movement_direction
from ..core.rendering import TileRenderer, EntityRenderer
from ..systems.shops import Shop
from ..systems.saving import SaveSystem
from ..systems.inventory_ui import use_potion, equip_item, render_inventory, format_stat_modifiers
from ..items.affixes import AffixSystem, Affix
from ..items.base_items import BaseItem, ItemType
from ..items.equipment import Equipment
from ..items.item_restrictions import ItemRestrictions


class TownScene(BaseScene):
    """Town hub scene with shops."""
    
    def __init__(self, engine, player: Optional[Player] = None):
        """Initialize town scene."""
        super().__init__(engine)
        self.player = player
        self.npcs: List[NPC] = []
        self.shop: Optional[Shop] = None
        self.show_shop = False
        sprite_mgr = getattr(engine, 'sprite_manager', None)
        self.tile_renderer = TileRenderer(sprite_mgr, style='town')
        self.entity_renderer = EntityRenderer(sprite_mgr)
        self.font = None
        self.shop_font = None
        self.selected_shop_item = 0
        self.shop_mode = "buy"  # "buy" or "sell"
        self.shop_scroll_offset = 0  # For scrolling shop inventory
        self.save_system = SaveSystem()
        self.show_inventory = False
        self.inventory_font = None
        self.notifications: List[tuple] = []  # List of (message, color, time_left) tuples
        self.show_bank = False
        # Use engine's persistent bank storage - always initialize if not present
        if not hasattr(engine, 'bank_gold'):
            engine.bank_gold = 0
            engine.bank_inventory = []
        # Always sync from engine (engine is source of truth)
        self.bank_gold = engine.bank_gold
        self.bank_inventory = list(engine.bank_inventory) if engine.bank_inventory else []
        self.stored_dungeon = None  # Store the current dungeon state
        self.show_dungeon_picker = False  # Show dungeon picker menu
        self.selected_dungeon_option = 0  # Selected option in picker
        self.show_healer = False  # Show healer UI
        self._initialized = False

    def initialize(self):
        """Initialize the town scene."""
        if self._initialized:
            return

        self._initialized = True

        # Create town layout (simple grid)
        self.town_tiles = self._generate_town_layout()
        
        # Create player if not provided (start outside shop)
        if not self.player:
            self.player = Player(15, 10)
        else:
            # Clamp player position to valid town coordinates
            map_width = len(self.town_tiles[0]) if self.town_tiles else 30
            map_height = len(self.town_tiles) if self.town_tiles else 20
            self.player.x = max(1, min(self.player.x, map_width - 2))
            self.player.y = max(1, min(self.player.y, map_height - 2))
            
            # Ensure player is on a walkable tile
            if (self.player.y >= len(self.town_tiles) or 
                self.player.x >= len(self.town_tiles[0]) or
                (self.player.y < len(self.town_tiles) and 
                 self.player.x < len(self.town_tiles[0]) and
                 self.town_tiles[self.player.y][self.player.x] == 'wall')):
                # Reset to safe position
                self.player.x = 15
                self.player.y = 10
        
        # Create shopkeeper NPC (inside shop, orange color)
        shopkeeper = NPC(8, 7, "Merchant", "shopkeeper")
        shopkeeper.color = (255, 165, 0)  # Orange
        self.npcs = [shopkeeper]
        
        # Create dungeon portal NPC (green diamond) - moved down to avoid bank wall
        portal_npc = NPC(20, 13, "Dungeon Portal", "portal")
        portal_npc.color = (0, 255, 0)  # Green
        self.npcs.append(portal_npc)
        
        # Create healer NPC (white diamond) - moved down 2 squares to avoid bank wall
        healer_npc = NPC(12, 12, "Healer", "healer")
        healer_npc.color = (255, 255, 255)  # White
        self.npcs.append(healer_npc)
        
        # Create banker NPC (inside bank building, blue diamond)
        banker_npc = NPC(22, 7, "Banker", "banker")
        banker_npc.color = (0, 0, 255)  # Blue
        self.npcs.append(banker_npc)
        
        # Initialize dungeon picker state
        self.show_dungeon_picker = False
        self.selected_dungeon_option = 0
        
        # Create shop
        self.shop = Shop("General Store")
        self._load_shop_items()
        
        # Initialize fonts
        self.font = pygame.font.Font(None, 24)
        self.shop_font = pygame.font.Font(None, 20)
        self.inventory_font = pygame.font.Font(None, 20)
        
    def _generate_town_layout(self) -> List[List[str]]:
        """Generate a simple town layout with a shop building."""
        width = 30
        height = 20
        tiles = [['floor' for _ in range(width)] for _ in range(height)]
        
        # Add walls around edges (proper boundaries)
        for y in range(height):
            tiles[y][0] = 'wall'
            tiles[y][width - 1] = 'wall'
        for x in range(width):
            tiles[0][x] = 'wall'
            tiles[height - 1][x] = 'wall'
        
        # Create shop building (4 walls with a door)
        shop_x = 5
        shop_y = 5
        shop_width = 8
        shop_height = 6
        
        # Shop walls
        for y in range(shop_y, shop_y + shop_height):
            tiles[y][shop_x] = 'wall'  # Left wall
            tiles[y][shop_x + shop_width - 1] = 'wall'  # Right wall
        for x in range(shop_x, shop_x + shop_width):
            tiles[shop_y][x] = 'wall'  # Top wall
            tiles[shop_y + shop_height - 1][x] = 'wall'  # Bottom wall
        
        # Shop door (opening in bottom wall)
        tiles[shop_y + shop_height - 1][shop_x + shop_width // 2] = 'door'
        
        # Create bank building (similar to shop)
        bank_x = 19
        bank_y = 5
        bank_width = 8
        bank_height = 6
        
        # Bank walls
        for y in range(bank_y, bank_y + bank_height):
            tiles[y][bank_x] = 'wall'  # Left wall
            tiles[y][bank_x + bank_width - 1] = 'wall'  # Right wall
        for x in range(bank_x, bank_x + bank_width):
            tiles[bank_y][x] = 'wall'  # Top wall
            tiles[bank_y + bank_height - 1][x] = 'wall'  # Bottom wall
        
        # Bank door (opening in bottom wall)
        tiles[bank_y + bank_height - 1][bank_x + bank_width // 2] = 'door'
        
        # Create dungeon portal area (green diamond NPC location)
        portal_x = 20
        portal_y = 10
        
        return tiles
        
    def _load_shop_items(self):
        """Load items for the shop."""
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
            
            # Create affix system and set up shop
            affix_system = AffixSystem(prefixes, suffixes)
            self.shop.set_item_source(base_items, affix_system)
            self.shop.generate_inventory(12)
        except Exception as e:
            print(f"Error loading shop items: {e}")
            
    def cleanup(self):
        """Cleanup when leaving the scene."""
        pass
        
    def handle_events(self, events: List[pygame.event.Event]):
        """Handle input events."""
        # Disable key repeat in town to prevent interference with menus
        pygame.key.set_repeat(0)
        
        for event in events:
            if event.type == pygame.KEYDOWN:
                if self.show_dungeon_picker:
                    # Dungeon picker controls
                    if event.key == pygame.K_UP:
                        self.selected_dungeon_option = (self.selected_dungeon_option - 1) % 2
                    elif event.key == pygame.K_DOWN:
                        self.selected_dungeon_option = (self.selected_dungeon_option + 1) % 2
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        if self.selected_dungeon_option == 0:
                            # Return to existing dungeon
                            self._enter_existing_dungeon()
                        else:
                            # New dungeon (discard old one)
                            self.stored_dungeon = None
                            self._enter_new_dungeon()
                    elif event.key == pygame.K_ESCAPE:
                        self.show_dungeon_picker = False
                elif self.show_healer:
                    # Healer controls
                    if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        self._use_healer()
                    elif event.key == pygame.K_ESCAPE:
                        self.show_healer = False
                elif self.show_shop or self.show_bank:
                    # Shop/Bank UI controls
                    if event.key == pygame.K_UP:
                        if self.show_shop:
                            if self.shop_mode == "buy":
                                self.selected_shop_item = max(0, self.selected_shop_item - 1)
                                if self.selected_shop_item < self.shop_scroll_offset:
                                    self.shop_scroll_offset = self.selected_shop_item
                            else:
                                self.selected_shop_item = max(0, self.selected_shop_item - 1)
                        elif self.show_bank:
                            self.selected_shop_item = max(0, self.selected_shop_item - 1)
                    elif event.key == pygame.K_DOWN:
                        if self.show_shop:
                            if self.shop_mode == "buy":
                                max_items = len(self.shop.inventory)
                                self.selected_shop_item = min(max_items - 1, self.selected_shop_item + 1)
                                # Adjust scroll if needed
                                visible_items = 10
                                if self.selected_shop_item >= self.shop_scroll_offset + visible_items:
                                    self.shop_scroll_offset = self.selected_shop_item - visible_items + 1
                            else:
                                max_items = len(self.player.inventory.items)
                                self.selected_shop_item = min(max_items - 1, self.selected_shop_item + 1)
                        elif self.show_bank:
                            if self.shop_mode == "deposit":
                                # Allow selecting one past inventory for gold deposit option
                                max_items = len(self.player.inventory.items) + (1 if self.player.gold > 0 else 0)
                                self.selected_shop_item = min(max_items - 1, self.selected_shop_item + 1)
                            else:
                                # Allow selecting one past bank inventory for gold withdraw option
                                max_items = len(self.bank_inventory) + (1 if self.bank_gold > 0 else 0)
                                self.selected_shop_item = min(max_items - 1, self.selected_shop_item + 1)
                    elif event.key == pygame.K_TAB:
                        # Switch between modes
                        if self.show_shop:
                            self.shop_mode = "sell" if self.shop_mode == "buy" else "buy"
                            self.shop_scroll_offset = 0
                        elif self.show_bank:
                            self.shop_mode = "withdraw" if self.shop_mode == "deposit" else "deposit"
                        self.selected_shop_item = 0
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        # Buy, sell, deposit, or withdraw
                        if self.show_shop:
                            if self.shop_mode == "buy":
                                self._buy_item()
                            else:
                                self._sell_item()
                        elif self.show_bank:
                            if self.shop_mode == "deposit":
                                # Deposit selected item (item-by-item selection)
                                if self.selected_shop_item < len(self.player.inventory.items):
                                    item = self.player.inventory.get_item(self.selected_shop_item)
                                    if item:
                                        self.bank_inventory.append(item)
                                        # Update engine's persistent storage (engine is source of truth)
                                        self.engine.bank_inventory = list(self.bank_inventory)
                                        self.player.inventory.remove_item(item)
                                        self.notifications.append((f"Deposited: {item.get_name()}", (0, 255, 0), 120))
                                        # Adjust selection if needed
                                        if self.selected_shop_item >= len(self.player.inventory.items):
                                            self.selected_shop_item = max(0, len(self.player.inventory.items) - 1)
                                # Gold deposit (all or nothing) - only if no item selected or at end of list
                                elif self.selected_shop_item == len(self.player.inventory.items) and self.player.gold > 0:
                                    self.bank_gold += self.player.gold
                                    # Update engine's persistent storage (engine is source of truth)
                                    self.engine.bank_gold = self.bank_gold
                                    self.notifications.append((f"Deposited {self.player.gold} gold", (255, 215, 0), 120))
                                    self.player.gold = 0
                            else:
                                self._withdraw_item()
                    elif event.key == pygame.K_ESCAPE or is_action_key(event.key, "escape"):
                        if self.show_shop:
                            self.show_shop = False
                        elif self.show_bank:
                            self.show_bank = False
                else:
                    # Town controls
                    if is_movement_key(event.key):
                        # Handle player movement in town
                        dx, dy = get_movement_direction(event.key)
                        self._try_move_player(dx, dy)
                        
                        # Check for collisions with NPCs after movement
                        for npc in self.npcs:
                            if self.player.x == npc.x and self.player.y == npc.y:
                                if npc.npc_type == "shopkeeper":
                                    # Open shop when colliding with shopkeeper
                                    self.show_shop = True
                                    self.selected_shop_item = 0
                                    self.shop_mode = "buy"
                                elif npc.npc_type == "portal":
                                    # Check if we have an existing dungeon with monsters or items
                                    has_existing_dungeon = (self.stored_dungeon is not None and 
                                                           ((hasattr(self.stored_dungeon, 'monsters') and len(self.stored_dungeon.monsters) > 0) or
                                                            (hasattr(self.stored_dungeon, 'items_on_ground') and len(self.stored_dungeon.items_on_ground) > 0)))
                                    
                                    if has_existing_dungeon:
                                        # Show dungeon picker
                                        self.show_dungeon_picker = True
                                        self.selected_dungeon_option = 0
                                    else:
                                        # No existing dungeon or it's empty - go straight to new dungeon
                                        self._enter_new_dungeon()
                                    return  # Exit early since we're changing scenes
                                elif npc.npc_type == "banker":
                                    # Open bank when colliding with banker
                                    self.show_bank = True
                                    self.selected_shop_item = 0
                                    self.shop_mode = "deposit"  # deposit or withdraw
                                elif npc.npc_type == "healer":
                                    # Open healer when colliding with healer
                                    self.show_healer = True
                    elif is_action_key(event.key, "inventory"):
                        # Toggle inventory
                        self.show_inventory = not self.show_inventory
                    elif is_action_key(event.key, "escape"):
                        if self.show_inventory:
                            self.show_inventory = False
                        elif self.show_bank:
                            self.show_bank = False
                        else:
                            # Open pause menu (pass bank data)
                            from ..scenes.pause_menu import PauseMenuScene
                            pause = PauseMenuScene(self.engine, self, self.player, 
                                                  self.bank_gold, self.bank_inventory)
                            self.engine.set_scene(pause)
                    elif self.show_inventory and event.key >= pygame.K_1 and event.key <= pygame.K_9:
                        # Handle inventory key presses
                        index = event.key - pygame.K_1
                        # Try to use potion first, then equip if not a potion
                        if not self._use_potion_from_inventory(index):
                            self._equip_item_from_inventory(index)
                        
    def _buy_item(self):
        """Buy selected item from shop."""
        if self.selected_shop_item < len(self.shop.inventory):
            item = self.shop.inventory[self.selected_shop_item]
            price = self.shop.get_price(item)
            
            if self.player.gold >= price:
                if self.player.inventory.add_item(item):
                    self.player.gold -= price
                    self.shop.inventory.remove(item)
                    if self.selected_shop_item >= len(self.shop.inventory):
                        self.selected_shop_item = max(0, len(self.shop.inventory) - 1)
                        
    def _sell_item(self):
        """Sell selected item to shop."""
        if self.selected_shop_item < len(self.player.inventory.items):
            item = self.player.inventory.items[self.selected_shop_item]
            price = self.shop.get_sell_price(item)
            
            # Remove from inventory
            self.player.inventory.remove_item(item)
            self.player.gold += price
            
            # Add to shop inventory
            self.shop.inventory.append(item)
            
            # Adjust selection
            if self.selected_shop_item >= len(self.player.inventory.items):
                self.selected_shop_item = max(0, len(self.player.inventory.items) - 1)
                
    def _try_move_player(self, dx: int, dy: int):
        """Try to move the player in town."""
        new_x = self.player.x + dx
        new_y = self.player.y + dy
        
        # Check bounds (strict - can't go outside map)
        # Use actual tile array dimensions - ensure we're within valid tile indices
        map_width = len(self.town_tiles[0]) if self.town_tiles else 30
        map_height = len(self.town_tiles) if self.town_tiles else 20
        if new_x < 0 or new_x >= map_width or new_y < 0 or new_y >= map_height:
            return
            
        # Check if tile is walkable (not a wall, but door is walkable)
        tile_type = self.town_tiles[new_y][new_x]
        if tile_type == 'wall':
            return
            
        # Check for NPCs blocking (but allow collision for interaction)
        for npc in self.npcs:
            if npc.x == new_x and npc.y == new_y:
                # Allow movement onto NPC for interaction
                pass
                
        # Move player
        self.player.move(dx, dy)
        
    def _use_potion_from_inventory(self, index: int) -> bool:
        item = self.player.inventory.get_item(index)
        if item and use_potion(self.player, index):
            self.notifications.append(
                (f"Used {item.get_name()}", (0, 255, 0), 90))
            return True
        return False

    def _equip_item_from_inventory(self, index: int):
        equip_item(self.player, index, self.notifications)
            
    def _use_healer(self):
        """Use healer to restore HP for gold."""
        hp_needed = self.player.stats.max_hp - self.player.stats.hp
        if hp_needed <= 0:
            self.notifications.append(("You are already at full health!", (200, 200, 200), 120))
            return
        
        # Cost is 1 gold per HP
        cost = hp_needed
        gold_available = self.player.gold  # Only use personal gold, not banked
        
        if gold_available <= 0:
            self.notifications.append(("You don't have enough gold! (1 gold per HP)", (255, 0, 0), 120))
            return
        
        # Heal what you can afford
        hp_to_heal = min(hp_needed, gold_available)
        gold_cost = hp_to_heal
        
        self.player.gold -= gold_cost
        self.player.stats.hp += hp_to_heal
        
        if hp_to_heal < hp_needed:
            self.notifications.append((f"Healed {hp_to_heal} HP for {gold_cost} gold (couldn't afford full heal)", (255, 200, 0), 120))
        else:
            self.notifications.append((f"Fully healed for {gold_cost} gold!", (0, 255, 0), 120))
            
    def _withdraw_item(self):
        """Withdraw item or gold from bank."""
        if self.selected_shop_item < len(self.bank_inventory):
            item = self.bank_inventory[self.selected_shop_item]
            if self.player.inventory.add_item(item):
                self.bank_inventory.remove(item)
                # Update engine's persistent storage (engine is source of truth)
                self.engine.bank_inventory = list(self.bank_inventory)
                self.notifications.append((f"Withdrew: {item.get_name()}", (0, 255, 0), 120))
                # Adjust selection if needed
                if self.selected_shop_item >= len(self.bank_inventory):
                    self.selected_shop_item = max(0, len(self.bank_inventory) - 1)
        # Gold withdraw (all or nothing) - only if selected past inventory
        elif self.selected_shop_item == len(self.bank_inventory) and self.bank_gold > 0:
            self.player.gold += self.bank_gold
            self.notifications.append((f"Withdrew {self.bank_gold} gold", (255, 215, 0), 120))
            self.bank_gold = 0
            # Update engine's persistent storage (engine is source of truth)
            self.engine.bank_gold = 0
                
    def _enter_new_dungeon(self):
        """Enter a new dungeon."""
        from ..scenes.dungeon import DungeonScene
        dungeon = DungeonScene(self.engine)
        dungeon.player = self.player
        # Store reference to dungeon in town scene for persistence
        self.stored_dungeon = dungeon
        self.show_dungeon_picker = False
        self.engine.set_scene(dungeon)
        
    def _enter_existing_dungeon(self):
        """Return to existing dungeon."""
        if self.stored_dungeon:
            # Restore player to the stored dungeon
            self.stored_dungeon.player = self.player
            self.show_dungeon_picker = False
            self.engine.set_scene(self.stored_dungeon)
        else:
            # Fallback to new dungeon
            self._enter_new_dungeon()
            
    def _render_healer(self, surface: pygame.Surface):
        """Render healer UI."""
        # Semi-transparent overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))
        
        # Panel
        panel_width = 500
        panel_height = 300
        panel_x = (WINDOW_WIDTH - panel_width) // 2
        panel_y = (WINDOW_HEIGHT - panel_height) // 2
        
        # Draw panel
        pygame.draw.rect(surface, (50, 50, 50), 
                        (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(surface, (255, 255, 255), 
                        (panel_x, panel_y, panel_width, panel_height), 2)
        
        # Title
        title = self.font.render("Healer", True, (255, 255, 255))
        title_rect = title.get_rect(center=(panel_x + panel_width // 2, panel_y + 40))
        surface.blit(title, title_rect)
        
        # Player stats
        hp_text = f"HP: {self.player.stats.hp}/{self.player.stats.max_hp}"
        hp_surface = self.shop_font.render(hp_text, True, (255, 255, 255))
        surface.blit(hp_surface, (panel_x + 40, panel_y + 80))
        
        gold_text = f"Gold: {self.player.gold} (Bank: {self.bank_gold})"
        gold_surface = self.shop_font.render(gold_text, True, (255, 215, 0))
        surface.blit(gold_surface, (panel_x + 40, panel_y + 110))
        
        # Calculate healing cost
        hp_needed = self.player.stats.max_hp - self.player.stats.hp
        if hp_needed > 0:
            cost = min(hp_needed, self.player.gold)  # Cost is what you can afford
            hp_to_heal = cost
            
            heal_text = f"Heal {hp_to_heal} HP for {cost} gold"
            if cost < hp_needed:
                heal_text += f" (Need {hp_needed} gold for full heal)"
            heal_surface = self.shop_font.render(heal_text, True, (0, 255, 0))
            surface.blit(heal_surface, (panel_x + 40, panel_y + 150))
        else:
            heal_text = "You are at full health!"
            heal_surface = self.shop_font.render(heal_text, True, (200, 200, 200))
            surface.blit(heal_surface, (panel_x + 40, panel_y + 150))
        
        # Instructions
        inst_text = self.shop_font.render("ENTER: Heal, ESC: Close", True, (128, 128, 128))
        surface.blit(inst_text, (panel_x + 20, panel_y + panel_height - 40))
        
    def _render_dungeon_picker(self, surface: pygame.Surface):
        """Render dungeon picker menu."""
        # Semi-transparent overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))
        
        # Panel
        panel_width = 500
        panel_height = 300
        panel_x = (WINDOW_WIDTH - panel_width) // 2
        panel_y = (WINDOW_HEIGHT - panel_height) // 2
        
        # Draw panel
        pygame.draw.rect(surface, (50, 50, 50), 
                        (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(surface, (255, 255, 255), 
                        (panel_x, panel_y, panel_width, panel_height), 2)
        
        # Title
        title = self.font.render("Dungeon Portal", True, (255, 255, 255))
        title_rect = title.get_rect(center=(panel_x + panel_width // 2, panel_y + 40))
        surface.blit(title, title_rect)
        
        # Options
        options = [
            "Return to Existing Dungeon",
            "Enter New Dungeon (abandon current)"
        ]
        
        y_offset = panel_y + 100
        for i, option in enumerate(options):
            y = y_offset + i * 60
            color = (255, 255, 255) if i == self.selected_dungeon_option else (150, 150, 150)
            
            # Highlight selected
            if i == self.selected_dungeon_option:
                highlight_rect = pygame.Rect(panel_x + 20, y - 10, panel_width - 40, 40)
                pygame.draw.rect(surface, (80, 80, 80), highlight_rect)
                pygame.draw.rect(surface, (255, 255, 255), highlight_rect, 2)
            
            option_text = self.shop_font.render(option, True, color)
            surface.blit(option_text, (panel_x + 40, y))
        
        # Instructions
        inst_text = self.shop_font.render("UP/DOWN: Select, ENTER: Confirm, ESC: Cancel", True, (128, 128, 128))
        surface.blit(inst_text, (panel_x + 20, panel_y + panel_height - 40))
        
    def update(self):
        """Update scene state."""
        pass
        
    def render(self, surface: pygame.Surface):
        """Render the town scene."""
        surface.fill(COLOR_BLACK)
        
        # Render town tiles (simplified - just show floor)
        for y in range(len(self.town_tiles)):
            for x in range(len(self.town_tiles[y])):
                tile_type = self.town_tiles[y][x]
                screen_x = x * TILE_SIZE
                screen_y = y * TILE_SIZE
                self.tile_renderer.render_tile(surface, screen_x, screen_y, tile_type)
        
        # Render NPCs
        for npc in self.npcs:
            screen_x = npc.x * TILE_SIZE
            screen_y = npc.y * TILE_SIZE
            self.entity_renderer.render_entity(
                surface, screen_x, screen_y, 'npc', npc.color,
                sprite_key=f"npc_{npc.npc_type}"
            )

        # Render player
        screen_x = self.player.x * TILE_SIZE
        screen_y = self.player.y * TILE_SIZE
        self.entity_renderer.render_entity(
            surface, screen_x, screen_y, 'player', self.player.color,
            sprite_key=f"player_{self.player.char_class.value}"
        )
        
        # Render UI
        self._render_ui(surface)
        
        # Render shop if open
        if self.show_shop:
            self._render_shop(surface)
            
        # Render bank if open
        if self.show_bank:
            self._render_bank(surface)
            
        # Render healer if open
        if self.show_healer:
            self._render_healer(surface)
            
        # Render dungeon picker if open
        if self.show_dungeon_picker:
            self._render_dungeon_picker(surface)
            
        # Render inventory if open
        if self.show_inventory:
            self._render_inventory(surface)
            
        # Render notifications
        self._render_notifications(surface)
            
    def _render_inventory(self, surface: pygame.Surface):
        render_inventory(surface, self.player, self.font, self.inventory_font)
        
    def _render_bank(self, surface: pygame.Surface):
        """Render bank UI."""
        # Semi-transparent overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))
        
        # Bank panel
        panel_width = 600
        panel_height = 500
        panel_x = (WINDOW_WIDTH - panel_width) // 2
        panel_y = (WINDOW_HEIGHT - panel_height) // 2
        
        # Draw panel background
        pygame.draw.rect(surface, (50, 50, 50), 
                        (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(surface, (0, 0, 255), 
                        (panel_x, panel_y, panel_width, panel_height), 2)
        
        # Title
        title = self.font.render("BANK", True, (255, 255, 255))
        title_rect = title.get_rect(center=(panel_x + panel_width // 2, panel_y + 30))
        surface.blit(title, title_rect)
        
        # Gold display
        gold_text = f"Your Gold: {self.player.gold} | Bank Gold: {self.bank_gold}"
        gold_surface = self.shop_font.render(gold_text, True, (255, 215, 0))
        surface.blit(gold_surface, (panel_x + 20, panel_y + 60))
        
        # Mode toggle
        mode_text = f"Mode: {self.shop_mode.upper()} (TAB to switch)"
        mode_surface = self.shop_font.render(mode_text, True, (200, 200, 200))
        surface.blit(mode_surface, (panel_x + 20, panel_y + 85))
        
        # Items list
        y_offset = panel_y + 120
        visible_items = 10
        
        if self.shop_mode == "deposit":
            # Show player inventory
            items = self.player.inventory.items
            inv_text = self.shop_font.render("YOUR INVENTORY (Deposit):", True, (200, 200, 255))
            surface.blit(inv_text, (panel_x + 20, y_offset))
            
            # Show items
            for i, item in enumerate(items[:visible_items]):
                y = y_offset + 30 + i * 30
                # Check if item can be equipped (for color coding)
                can_equip = True
                if item.base_item.item_type != ItemType.POTION:
                    can_equip = ItemRestrictions.can_equip_item(
                        self.player.char_class, 
                        item.base_item.item_id, 
                        item.base_item.item_type
                    )
                # Base color for selection
                base_color = (255, 255, 255) if i == self.selected_shop_item else (150, 150, 150)
                # Red if cannot equip, use base color if can equip
                color = (255, 0, 0) if not can_equip else base_color
                item_name = f"{i+1}. {item.get_name()}"
                item_surface = self.shop_font.render(item_name, True, color)
                surface.blit(item_surface, (panel_x + 40, y))
            
            # Show gold deposit option if player has gold
            if self.player.gold > 0:
                gold_index = len(items)
                if gold_index < visible_items:
                    y = y_offset + 30 + gold_index * 30
                    base_color = (255, 255, 255) if gold_index == self.selected_shop_item else (150, 150, 150)
                    gold_text = f"{gold_index+1}. Deposit {self.player.gold} gold (All)"
                    gold_surface = self.shop_font.render(gold_text, True, (255, 215, 0) if gold_index == self.selected_shop_item else (200, 180, 0))
                    surface.blit(gold_surface, (panel_x + 40, y))
        else:
            # Show bank inventory
            items = self.bank_inventory
            bank_text = self.shop_font.render("BANK INVENTORY (Withdraw):", True, (200, 200, 255))
            surface.blit(bank_text, (panel_x + 20, y_offset))
            
            # Show items
            for i, item in enumerate(items[:visible_items]):
                y = y_offset + 30 + i * 30
                # Check if item can be equipped (for color coding)
                can_equip = True
                if item.base_item.item_type != ItemType.POTION:
                    can_equip = ItemRestrictions.can_equip_item(
                        self.player.char_class, 
                        item.base_item.item_id, 
                        item.base_item.item_type
                    )
                # Base color for selection
                base_color = (255, 255, 255) if i == self.selected_shop_item else (150, 150, 150)
                # Red if cannot equip, use base color if can equip
                color = (255, 0, 0) if not can_equip else base_color
                item_name = f"{i+1}. {item.get_name()}"
                item_surface = self.shop_font.render(item_name, True, color)
                surface.blit(item_surface, (panel_x + 40, y))
            
            # Show gold withdraw option if bank has gold
            if self.bank_gold > 0:
                gold_index = len(items)
                if gold_index < visible_items:
                    y = y_offset + 30 + gold_index * 30
                    base_color = (255, 255, 255) if gold_index == self.selected_shop_item else (150, 150, 150)
                    gold_text = f"{gold_index+1}. Withdraw {self.bank_gold} gold (All)"
                    gold_surface = self.shop_font.render(gold_text, True, (255, 215, 0) if gold_index == self.selected_shop_item else (200, 180, 0))
                    surface.blit(gold_surface, (panel_x + 40, y))
        
        # Instructions
        inst_text = self.shop_font.render("ENTER: Deposit/Withdraw, TAB: Switch Mode, ESC: Close", True, (128, 128, 128))
        surface.blit(inst_text, (panel_x + 20, panel_y + panel_height - 40))
        
    def _render_notifications(self, surface: pygame.Surface):
        """Render notifications."""
        y_offset = 120
        for msg, color, time_left in self.notifications:
            if time_left > 0:
                # Fade out as time decreases
                alpha = min(255, int(255 * (time_left / 60)))
                notification_surface = self.font.render(msg, True, color)
                notification_surface.set_alpha(alpha)
                surface.blit(notification_surface, (10, y_offset))
                y_offset += 30
                
    def update(self):
        """Update scene state."""
        # Update notifications
        self.notifications = [(msg, color, time - 1) for msg, color, time in self.notifications if time > 0]
            
    def _render_ui(self, surface: pygame.Surface):
        """Render UI overlay."""
        # Stats display
        hp_text = f"HP: {self.player.stats.hp}/{self.player.stats.max_hp}"
        hp_surface = self.font.render(hp_text, True, (255, 0, 0) if self.player.stats.hp < self.player.stats.max_hp * 0.3 else (255, 255, 255))
        surface.blit(hp_surface, (10, 10))
        
        if self.player.stats.max_mana > 0:
            mana_text = f"Mana: {self.player.stats.mana}/{self.player.stats.max_mana}"
            mana_surface = self.font.render(mana_text, True, (0, 100, 255))
            surface.blit(mana_surface, (10, 35))
        
        gold_text = f"Gold: {self.player.gold}"
        gold_surface = self.font.render(gold_text, True, (255, 255, 0))
        surface.blit(gold_surface, (10, 60 if self.player.stats.max_mana > 0 else 35))
        
        level_text = f"Level: {self.player.level}"
        level_surface = self.font.render(level_text, True, (255, 255, 255))
        surface.blit(level_surface, (10, 85 if self.player.stats.max_mana > 0 else 60))
        
        # Instructions
        inst_text = self.font.render("Shopkeeper (orange) | Portal (green) | Banker (blue) | Healer (white) | ESC: Pause Menu", True, (128, 128, 128))
        surface.blit(inst_text, (10, WINDOW_HEIGHT - 30))
        
    def _render_shop(self, surface: pygame.Surface):
        """Render shop UI."""
        # Semi-transparent overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))
        
        # Shop panel
        panel_width = 600
        panel_height = 450
        panel_x = (WINDOW_WIDTH - panel_width) // 2
        panel_y = (WINDOW_HEIGHT - panel_height) // 2
        
        # Draw panel
        pygame.draw.rect(surface, (50, 50, 50), 
                        (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(surface, (255, 255, 255), 
                        (panel_x, panel_y, panel_width, panel_height), 2)
        
        # Title
        title = self.font.render(f"{self.shop.shop_name} - {self.shop_mode.upper()}", True, (255, 255, 255))
        title_rect = title.get_rect(center=(panel_x + panel_width // 2, panel_y + 30))
        surface.blit(title, title_rect)
        
        # Gold display
        gold_text = f"Gold: {self.player.gold}"
        gold_surface = self.shop_font.render(gold_text, True, (255, 255, 0))
        surface.blit(gold_surface, (panel_x + 20, panel_y + 60))
        
        # Mode indicator
        mode_text = self.shop_font.render("TAB to switch mode", True, (200, 200, 200))
        surface.blit(mode_text, (panel_x + 20, panel_y + 85))
        
        # Items list
        y_offset = panel_y + 100
        visible_items = 10
        
        if self.shop_mode == "buy":
            # Use scroll offset to show correct items
            start_idx = self.shop_scroll_offset
            end_idx = min(start_idx + visible_items, len(self.shop.inventory))
            items = self.shop.inventory[start_idx:end_idx]
            
            for i, item in enumerate(items):
                actual_index = start_idx + i
                y = y_offset + i * 30
                # Check if item can be equipped (for color coding)
                can_equip = True
                if item.base_item.item_type != ItemType.POTION:
                    can_equip = ItemRestrictions.can_equip_item(
                        self.player.char_class, 
                        item.base_item.item_id, 
                        item.base_item.item_type
                    )
                # Base color for selection
                base_color = (255, 255, 255) if actual_index == self.selected_shop_item else (150, 150, 150)
                # Red if cannot equip, use base color if can equip
                color = (255, 0, 0) if not can_equip else base_color
                price = self.shop.get_price(item)
                item_text = f"{item.get_name()} - {price} gold"
                item_surface = self.shop_font.render(item_text, True, color)
                surface.blit(item_surface, (panel_x + 40, y))
                
                # Show item stats (like inventory)
                modifiers = item.get_stat_modifiers()
                if modifiers:
                    stat_parts = []
                    for stat, value in modifiers.items():
                        if stat == 'strength':
                            stat_parts.append(f"+{value} STR")
                        elif stat == 'constitution':
                            stat_parts.append(f"+{value} CON")
                        elif stat == 'dexterity':
                            stat_parts.append(f"+{value} DEX")
                        elif stat == 'intelligence':
                            stat_parts.append(f"+{value} INT")
                        elif stat == 'max_hp':
                            stat_parts.append(f"+{value} HP")
                    
                    if stat_parts:
                        stats_text = " ".join(stat_parts)
                        stats_color = (200, 0, 0) if not can_equip else (200, 200, 255)
                        stats_surface = self.shop_font.render(stats_text, True, stats_color)
                        surface.blit(stats_surface, (panel_x + 40, y + 18))
                
                # Selection indicator
                if actual_index == self.selected_shop_item:
                    pygame.draw.polygon(surface, (255, 255, 255), [
                        (panel_x + 20, y + 10),
                        (panel_x + 30, y + 5),
                        (panel_x + 30, y + 15)
                    ])
            
            # Show scroll indicator if there are more items
            if len(self.shop.inventory) > visible_items:
                scroll_text = f"({self.shop_scroll_offset + 1}-{end_idx} of {len(self.shop.inventory)})"
                scroll_surface = self.shop_font.render(scroll_text, True, (150, 150, 150))
                surface.blit(scroll_surface, (panel_x + 20, panel_y + panel_height - 60))
        else:
            # Sell mode - show player inventory
            visible_items = 10
            items = self.player.inventory.items[:visible_items]
            for i, item in enumerate(items):
                y = y_offset + i * 30
                # Check if item can be equipped (for color coding)
                can_equip = True
                if item.base_item.item_type != ItemType.POTION:
                    can_equip = ItemRestrictions.can_equip_item(
                        self.player.char_class, 
                        item.base_item.item_id, 
                        item.base_item.item_type
                    )
                # Base color for selection
                base_color = (255, 255, 255) if i == self.selected_shop_item else (150, 150, 150)
                # Red if cannot equip, use base color if can equip
                color = (255, 0, 0) if not can_equip else base_color
                price = self.shop.get_sell_price(item)
                item_text = f"{item.get_name()} - {price} gold"
                item_surface = self.shop_font.render(item_text, True, color)
                surface.blit(item_surface, (panel_x + 40, y))
                
                # Show item stats (like inventory)
                modifiers = item.get_stat_modifiers()
                if modifiers:
                    stat_parts = []
                    for stat, value in modifiers.items():
                        if stat == 'strength':
                            stat_parts.append(f"+{value} STR")
                        elif stat == 'constitution':
                            stat_parts.append(f"+{value} CON")
                        elif stat == 'dexterity':
                            stat_parts.append(f"+{value} DEX")
                        elif stat == 'intelligence':
                            stat_parts.append(f"+{value} INT")
                        elif stat == 'max_hp':
                            stat_parts.append(f"+{value} HP")
                    
                    if stat_parts:
                        stats_text = " ".join(stat_parts)
                        stats_color = (200, 0, 0) if not can_equip else (200, 200, 255)
                        stats_surface = self.shop_font.render(stats_text, True, stats_color)
                        surface.blit(stats_surface, (panel_x + 40, y + 18))
                
                # Selection indicator
                if i == self.selected_shop_item:
                    pygame.draw.polygon(surface, (255, 255, 255), [
                        (panel_x + 20, y + 10),
                        (panel_x + 30, y + 5),
                        (panel_x + 30, y + 15)
                    ])
        
        # Instructions
        inst_text = self.shop_font.render("ENTER: Buy/Sell, ESC: Close", True, (128, 128, 128))
        surface.blit(inst_text, (panel_x + 20, panel_y + panel_height - 40))

