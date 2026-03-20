"""Options menu scene."""

import pygame
from typing import List
from .base_scene import BaseScene
from ..config import WINDOW_WIDTH, WINDOW_HEIGHT, COLOR_WHITE, COLOR_BLACK
from ..scenes.main_menu import MainMenuScene


class OptionsScene(BaseScene):
    """Options/settings menu."""
    
    def __init__(self, engine):
        """Initialize options scene."""
        super().__init__(engine)
        self.font = None
        self.title_font = None
        self.selected_option = 0
        self.options = ["Fullscreen: OFF", "Volume: 50%", "Back"]
        self.fullscreen = False
        self.volume = 50
        
    def initialize(self):
        """Initialize the options menu."""
        self.font = pygame.font.Font(None, 36)
        self.title_font = pygame.font.Font(None, 64)
        self.selected_option = 0
        self._load_settings()
        
    def _load_settings(self):
        """Load settings from config file."""
        # TODO: Load from actual config file
        self.fullscreen = False
        self.volume = 50
        self._update_options_text()
        
    def _save_settings(self):
        """Save settings to config file."""
        # TODO: Save to actual config file
        pass
        
    def _update_options_text(self):
        """Update option text based on current settings."""
        self.options[0] = f"Fullscreen: {'ON' if self.fullscreen else 'OFF'}"
        self.options[1] = f"Volume: {self.volume}%"
        
    def cleanup(self):
        """Cleanup when leaving the scene."""
        self._save_settings()
        
    def handle_events(self, events: List[pygame.event.Event]):
        """Handle menu input."""
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.selected_option = (self.selected_option - 1) % len(self.options)
                elif event.key == pygame.K_DOWN:
                    self.selected_option = (self.selected_option + 1) % len(self.options)
                elif event.key == pygame.K_LEFT:
                    self._adjust_setting(-1)
                elif event.key == pygame.K_RIGHT:
                    self._adjust_setting(1)
                elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    if self.selected_option == len(self.options) - 1:  # Back
                        menu = MainMenuScene(self.engine)
                        self.engine.set_scene(menu)
                elif event.key == pygame.K_ESCAPE:
                    menu = MainMenuScene(self.engine)
                    self.engine.set_scene(menu)
                    
    def _adjust_setting(self, direction: int):
        """Adjust current setting."""
        if self.selected_option == 0:  # Fullscreen
            self.fullscreen = not self.fullscreen
            # TODO: Actually toggle fullscreen
        elif self.selected_option == 1:  # Volume
            self.volume = max(0, min(100, self.volume + direction * 10))
            # TODO: Actually adjust volume
        self._update_options_text()
        
    def update(self):
        """Update menu state."""
        pass
        
    def render(self, surface: pygame.Surface):
        """Render the options menu."""
        surface.fill(COLOR_BLACK)
        
        # Title
        title_text = self.title_font.render("OPTIONS", True, COLOR_WHITE)
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, 100))
        surface.blit(title_text, title_rect)
        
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
                
        # Instructions
        inst_text = self.font.render("LEFT/RIGHT: Adjust, ENTER: Select, ESC: Back", True, (128, 128, 128))
        inst_rect = inst_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 50))
        surface.blit(inst_text, inst_rect)


