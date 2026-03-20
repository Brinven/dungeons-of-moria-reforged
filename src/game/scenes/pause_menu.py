"""Pause menu scene for in-game menu."""

import pygame
from typing import List, Optional
from .base_scene import BaseScene
from ..config import WINDOW_WIDTH, WINDOW_HEIGHT, COLOR_WHITE, COLOR_BLACK
from ..world.entities import Player
from ..systems.saving import SaveSystem


class PauseMenuScene(BaseScene):
    """Pause menu that can be accessed during gameplay."""
    
    def __init__(self, engine, previous_scene, player: Player, bank_gold: int = 0, bank_inventory: list = None):
        """Initialize pause menu."""
        super().__init__(engine)
        self.previous_scene = previous_scene
        self.player = player
        self.bank_gold = bank_gold
        self.bank_inventory = bank_inventory or []
        self.font = None
        self.title_font = None
        self.selected_option = 0
        self.options = ["Resume", "Save Game", "Load Game", "Main Menu"]
        self.save_system = SaveSystem()
        self.load_system = None  # Will be imported lazily
        self.save_message = ""
        self.save_message_timer = 0
        self.show_save_slots = False
        self.show_load_slots = False
        self.selected_slot = 0
        
    def initialize(self):
        """Initialize the pause menu."""
        self.font = pygame.font.Font(None, 36)
        self.title_font = pygame.font.Font(None, 64)
        self.selected_option = 0
        self.save_message = ""
        self.save_message_timer = 0
        self.show_save_slots = False
        self.show_load_slots = False
        self.selected_slot = 0
        
    def cleanup(self):
        """Cleanup when leaving the scene."""
        pass
        
    def handle_events(self, events: List[pygame.event.Event]):
        """Handle menu input."""
        # Disable key repeat in menus
        pygame.key.set_repeat(0)
        
        if self.show_save_slots or self.show_load_slots:
            # Handle slot selection
            for event in events:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        self.selected_slot = (self.selected_slot - 1) % 9
                    elif event.key == pygame.K_DOWN:
                        self.selected_slot = (self.selected_slot + 1) % 9
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        if self.show_save_slots:
                            self._save_to_slot()
                        elif self.show_load_slots:
                            self._load_from_slot()
                    elif event.key == pygame.K_ESCAPE:
                        self.show_save_slots = False
                        self.show_load_slots = False
        else:
            # Handle main menu
            for event in events:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        self.selected_option = (self.selected_option - 1) % len(self.options)
                    elif event.key == pygame.K_DOWN:
                        self.selected_option = (self.selected_option + 1) % len(self.options)
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        self._select_option()
                    elif event.key == pygame.K_ESCAPE:
                        # ESC always resumes game
                        self.engine.set_scene(self.previous_scene)
                    
    def _select_option(self):
        """Handle option selection."""
        option = self.options[self.selected_option]
        
        if option == "Resume":
            # Return to previous scene
            self.engine.set_scene(self.previous_scene)
        elif option == "Save Game":
            # Show save slot selection
            self.show_save_slots = True
            self.selected_slot = 0
        elif option == "Load Game":
            # Show load slot selection
            from ..systems.loading import LoadSystem
            self.load_system = LoadSystem()
            self.show_load_slots = True
            self.selected_slot = 0
        elif option == "Main Menu":
            # Return to main menu
            from ..scenes.main_menu import MainMenuScene
            menu = MainMenuScene(self.engine)
            self.engine.set_scene(menu)
            
    def _save_to_slot(self):
        """Save game to selected slot."""
        slot_num = self.selected_slot + 1
        save_name = f"save{slot_num}"
        
        # Get bank data from engine if available, otherwise use passed values
        bank_gold = self.bank_gold
        bank_inventory = self.bank_inventory
        if hasattr(self.engine, 'bank_gold'):
            bank_gold = self.engine.bank_gold
            bank_inventory = list(self.engine.bank_inventory) if hasattr(self.engine, 'bank_inventory') else []
        
        # Save game
        if self.save_system.save_game(self.player, "town", save_name, 
                                     bank_gold=bank_gold, 
                                     bank_inventory=bank_inventory):
            self.save_message = f"Game saved to slot {slot_num}!"
            self.save_message_timer = 120
            self.show_save_slots = False
        else:
            self.save_message = f"Save to slot {slot_num} failed!"
            self.save_message_timer = 120
    
    def _load_from_slot(self):
        """Load game from selected slot."""
        slot_num = self.selected_slot + 1
        save_name = f"save{slot_num}"
        
        game_data = self.load_system.load_game(save_name)
        if game_data:
            # Restore bank data to engine
            self.engine.bank_gold = game_data.get('bank_gold', 0)
            self.engine.bank_inventory = game_data.get('bank_inventory', [])
            
            # Update player reference in previous scene
            self.previous_scene.player = game_data['player']
            
            # Return to previous scene
            self.engine.set_scene(self.previous_scene)
        else:
            self.save_message = f"No save in slot {slot_num}!"
            self.save_message_timer = 120
            self.show_load_slots = False
        
    def update(self):
        """Update menu state."""
        if self.save_message_timer > 0:
            self.save_message_timer -= 1
            if self.save_message_timer == 0:
                # Auto-resume after showing save message (only if not loading)
                if not self.show_load_slots:
                    self.engine.set_scene(self.previous_scene)
        
    def render(self, surface: pygame.Surface):
        """Render the pause menu."""
        # Semi-transparent overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))
        
        if self.show_save_slots:
            self._render_save_slots(surface)
        elif self.show_load_slots:
            self._render_load_slots(surface)
        else:
            # Menu panel
            panel_width = 400
            panel_height = 300
            panel_x = (WINDOW_WIDTH - panel_width) // 2
            panel_y = (WINDOW_HEIGHT - panel_height) // 2
            
            pygame.draw.rect(surface, (50, 50, 50), 
                            (panel_x, panel_y, panel_width, panel_height))
            pygame.draw.rect(surface, (255, 255, 255), 
                            (panel_x, panel_y, panel_width, panel_height), 2)
            
            # Title
            title_text = self.title_font.render("PAUSED", True, COLOR_WHITE)
            title_rect = title_text.get_rect(center=(panel_x + panel_width // 2, panel_y + 50))
            surface.blit(title_text, title_rect)
            
            # Menu options
            y_offset = panel_y + 120
            for i, option in enumerate(self.options):
                color = COLOR_WHITE if i == self.selected_option else (128, 128, 128)
                text = self.font.render(option, True, color)
                text_rect = text.get_rect(center=(panel_x + panel_width // 2, y_offset + i * 50))
                surface.blit(text, text_rect)
                
                # Draw selection indicator
                if i == self.selected_option:
                    pygame.draw.polygon(surface, COLOR_WHITE, [
                        (text_rect.left - 20, text_rect.centery),
                        (text_rect.left - 10, text_rect.centery - 5),
                        (text_rect.left - 10, text_rect.centery + 5)
                    ])
            
            # Save message
            if self.save_message:
                msg_text = self.font.render(self.save_message, True, (0, 255, 0))
                msg_rect = msg_text.get_rect(center=(panel_x + panel_width // 2, panel_y + panel_height - 50))
                surface.blit(msg_text, msg_rect)
            
            # Instructions
            inst_text = self.font.render("ESC: Resume", True, (128, 128, 128))
            inst_rect = inst_text.get_rect(center=(panel_x + panel_width // 2, panel_y + panel_height - 20))
            surface.blit(inst_text, inst_rect)
    
    def _render_save_slots(self, surface: pygame.Surface):
        """Render save slot selection menu."""
        panel_width = 400
        panel_height = 500
        panel_x = (WINDOW_WIDTH - panel_width) // 2
        panel_y = (WINDOW_HEIGHT - panel_height) // 2
        
        pygame.draw.rect(surface, (50, 50, 50), 
                        (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(surface, (255, 255, 255), 
                        (panel_x, panel_y, panel_width, panel_height), 2)
        
        # Title
        title_text = self.font.render("SELECT SAVE SLOT", True, COLOR_WHITE)
        title_rect = title_text.get_rect(center=(panel_x + panel_width // 2, panel_y + 30))
        surface.blit(title_text, title_rect)
        
        # Save slots (1-9)
        y_offset = panel_y + 80
        for slot_num in range(1, 10):
            slot_name = f"save{slot_num}"
            save_exists = slot_name in self.save_system.get_save_files()
            
            y = y_offset + (slot_num - 1) * 40
            color = COLOR_WHITE if (slot_num - 1) == self.selected_slot else (128, 128, 128)
            
            if save_exists:
                slot_text = f"Slot {slot_num} (Saved)"
            else:
                slot_text = f"Slot {slot_num} (Empty)"
            
            text = self.font.render(slot_text, True, color)
            surface.blit(text, (panel_x + 50, y))
            
            if (slot_num - 1) == self.selected_slot:
                pygame.draw.polygon(surface, COLOR_WHITE, [
                    (panel_x + 30, y + 15),
                    (panel_x + 40, y + 10),
                    (panel_x + 40, y + 20)
                ])
        
        # Instructions
        inst_text = self.font.render("ENTER: Save, ESC: Back", True, (128, 128, 128))
        inst_rect = inst_text.get_rect(center=(panel_x + panel_width // 2, panel_y + panel_height - 30))
        surface.blit(inst_text, inst_rect)
    
    def _render_load_slots(self, surface: pygame.Surface):
        """Render load slot selection menu."""
        panel_width = 400
        panel_height = 500
        panel_x = (WINDOW_WIDTH - panel_width) // 2
        panel_y = (WINDOW_HEIGHT - panel_height) // 2
        
        pygame.draw.rect(surface, (50, 50, 50), 
                        (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(surface, (255, 255, 255), 
                        (panel_x, panel_y, panel_width, panel_height), 2)
        
        # Title
        title_text = self.font.render("SELECT LOAD SLOT", True, COLOR_WHITE)
        title_rect = title_text.get_rect(center=(panel_x + panel_width // 2, panel_y + 30))
        surface.blit(title_text, title_rect)
        
        # Save slots (1-9)
        y_offset = panel_y + 80
        for slot_num in range(1, 10):
            slot_name = f"save{slot_num}"
            save_exists = slot_name in self.save_system.get_save_files()
            
            y = y_offset + (slot_num - 1) * 40
            color = COLOR_WHITE if (slot_num - 1) == self.selected_slot else (128, 128, 128)
            
            if save_exists:
                slot_text = f"Slot {slot_num} (Saved)"
            else:
                slot_text = f"Slot {slot_num} (Empty)"
            
            text = self.font.render(slot_text, True, color)
            surface.blit(text, (panel_x + 50, y))
            
            if (slot_num - 1) == self.selected_slot:
                pygame.draw.polygon(surface, COLOR_WHITE, [
                    (panel_x + 30, y + 15),
                    (panel_x + 40, y + 10),
                    (panel_x + 40, y + 20)
                ])
        
        # Instructions
        inst_text = self.font.render("ENTER: Load, ESC: Back", True, (128, 128, 128))
        inst_rect = inst_text.get_rect(center=(panel_x + panel_width // 2, panel_y + panel_height - 30))
        surface.blit(inst_text, inst_rect)

