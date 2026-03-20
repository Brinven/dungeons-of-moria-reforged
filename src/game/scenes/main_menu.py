"""Main menu scene."""

import pygame
from typing import List
from .base_scene import BaseScene
from ..config import WINDOW_WIDTH, WINDOW_HEIGHT, COLOR_WHITE, COLOR_BLACK
from ..systems.saving import SaveSystem
from ..systems.loading import LoadSystem


class MainMenuScene(BaseScene):
    """Main menu scene with New Game and Options buttons."""
    
    def __init__(self, engine):
        """Initialize the main menu."""
        super().__init__(engine)
        self.font = None
        self.title_font = None
        self.selected_option = 0
        self.options = ["New Game", "Load Game", "Options", "Quit"]
        self.save_system = SaveSystem()
        self.load_system = LoadSystem()
        self.show_load_menu = False
        self.save_files = []
        self.selected_save = 0
        
    def initialize(self):
        """Initialize the menu."""
        self.font = pygame.font.Font(None, 36)
        self.title_font = pygame.font.Font(None, 64)
        self.selected_option = 0
        self.show_load_menu = False
        self.save_files = self.save_system.get_save_files()
        self.selected_save = 0
        
    def cleanup(self):
        """Cleanup when leaving the menu."""
        pass
        
    def handle_events(self, events: List[pygame.event.Event]):
        """Handle menu input."""
        # Disable key repeat in menus
        pygame.key.set_repeat(0)
        
        if self.show_load_menu:
            for event in events:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        self.selected_save = (self.selected_save - 1) % 9
                    elif event.key == pygame.K_DOWN:
                        self.selected_save = (self.selected_save + 1) % 9
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        self._load_selected_save()
                    elif event.key == pygame.K_ESCAPE:
                        self.show_load_menu = False
        else:
            for event in events:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        self.selected_option = (self.selected_option - 1) % len(self.options)
                    elif event.key == pygame.K_DOWN:
                        self.selected_option = (self.selected_option + 1) % len(self.options)
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        self._select_option()
                    
    def _select_option(self):
        """Handle option selection."""
        option = self.options[self.selected_option]
        
        if option == "New Game":
            # Show class selection (lazy import to avoid circular dependency)
            from ..scenes.class_selection import ClassSelectionScene
            class_selection = ClassSelectionScene(self.engine)
            self.engine.set_scene(class_selection)
        elif option == "Load Game":
            # Show load menu
            self.save_files = self.save_system.get_save_files()
            if self.save_files:
                self.show_load_menu = True
                self.selected_save = 0
            else:
                print("No save files found")
        elif option == "Options":
            # Open options menu (lazy import to avoid circular dependency)
            from ..scenes.options import OptionsScene
            options = OptionsScene(self.engine)
            self.engine.set_scene(options)
        elif option == "Quit":
            self.engine.quit()
            
    def update(self):
        """Update menu state."""
        pass
        
    def render(self, surface: pygame.Surface):
        """Render the main menu."""
        surface.fill(COLOR_BLACK)
        
        # Title
        title_text = self.title_font.render("Dungeons of Moria", True, COLOR_WHITE)
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, 100))
        surface.blit(title_text, title_rect)
        
        subtitle_text = self.font.render("Reforged", True, COLOR_WHITE)
        subtitle_rect = subtitle_text.get_rect(center=(WINDOW_WIDTH // 2, 160))
        surface.blit(subtitle_text, subtitle_rect)
        
        # Menu options
        y_offset = 250
        for i, option in enumerate(self.options):
            color = COLOR_WHITE if i == self.selected_option else (128, 128, 128)
            text = self.font.render(option, True, color)
            text_rect = text.get_rect(center=(WINDOW_WIDTH // 2, y_offset + i * 50))
            surface.blit(text, text_rect)
            
            # Draw selection indicator
            if i == self.selected_option:
                pygame.draw.polygon(surface, COLOR_WHITE, [
                    (text_rect.left - 20, text_rect.centery),
                    (text_rect.left - 10, text_rect.centery - 5),
                    (text_rect.left - 10, text_rect.centery + 5)
                ])
                
        # Render load menu if active
        if self.show_load_menu:
            self._render_load_menu(surface)
            
    def _load_selected_save(self):
        """Load the selected save file."""
        slot_num = self.selected_save + 1
        save_name = f"save{slot_num}"
        
        # Check if save exists
        if save_name not in self.save_files:
            print(f"No save in slot {slot_num}")
            return
        
        game_data = self.load_system.load_game(save_name)
        if game_data:
            # Lazy import to avoid circular dependency
            from ..scenes.town import TownScene
            player = game_data['player']
            scene_name = game_data.get('current_scene', 'town')
            
            if scene_name == 'town':
                # Restore bank data to engine first
                self.engine.bank_gold = game_data.get('bank_gold', 0)
                self.engine.bank_inventory = game_data.get('bank_inventory', [])
                town = TownScene(self.engine, player)
                self.engine.set_scene(town)
            else:
                # Default to town
                town = TownScene(self.engine, player)
                self.engine.set_scene(town)
        else:
            print(f"Failed to load save: {save_name}")
            self.show_load_menu = False
                
    def _render_load_menu(self, surface: pygame.Surface):
        """Render load game menu."""
        # Semi-transparent overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))
        
        # Load panel
        panel_width = 400
        panel_height = 500
        panel_x = (WINDOW_WIDTH - panel_width) // 2
        panel_y = (WINDOW_HEIGHT - panel_height) // 2
        
        pygame.draw.rect(surface, (50, 50, 50), 
                        (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(surface, (255, 255, 255), 
                        (panel_x, panel_y, panel_width, panel_height), 2)
        
        # Title
        title = self.font.render("LOAD GAME", True, (255, 255, 255))
        title_rect = title.get_rect(center=(panel_x + panel_width // 2, panel_y + 30))
        surface.blit(title, title_rect)
        
        # Show all 9 slots (even if empty)
        y_offset = panel_y + 80
        for slot_num in range(1, 10):
            slot_name = f"save{slot_num}"
            save_exists = slot_name in self.save_files
            
            y = y_offset + (slot_num - 1) * 40
            color = (255, 255, 255) if (slot_num - 1) == self.selected_save else (150, 150, 150)
            
            if save_exists:
                slot_text = f"Slot {slot_num} (Saved)"
            else:
                slot_text = f"Slot {slot_num} (Empty)"
            
            text = self.font.render(slot_text, True, color)
            surface.blit(text, (panel_x + 50, y))
            
            if (slot_num - 1) == self.selected_save:
                pygame.draw.polygon(surface, (255, 255, 255), [
                    (panel_x + 30, y + 15),
                    (panel_x + 40, y + 10),
                    (panel_x + 40, y + 20)
                ])
        
        # Instructions
        inst_text = self.font.render("ENTER: Load, ESC: Back", True, (128, 128, 128))
        inst_rect = inst_text.get_rect(center=(panel_x + panel_width // 2, panel_y + panel_height - 40))
        surface.blit(inst_text, inst_rect)

