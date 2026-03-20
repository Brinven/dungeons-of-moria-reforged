"""Game over scene."""

import pygame
from typing import List
from .base_scene import BaseScene
from ..config import WINDOW_WIDTH, WINDOW_HEIGHT, COLOR_WHITE, COLOR_BLACK, COLOR_RED
from ..scenes.main_menu import MainMenuScene


class GameOverScene(BaseScene):
    """Game over screen."""
    
    def __init__(self, engine, turns_survived: int = 0):
        """Initialize game over scene."""
        super().__init__(engine)
        self.turns_survived = turns_survived
        self.font = None
        self.title_font = None
        
    def initialize(self):
        """Initialize the game over screen."""
        self.font = pygame.font.Font(None, 36)
        self.title_font = pygame.font.Font(None, 72)
        
    def cleanup(self):
        """Cleanup when leaving the scene."""
        pass
        
    def handle_events(self, events: List[pygame.event.Event]):
        """Handle input events."""
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE or event.key == pygame.K_ESCAPE:
                    # Return to main menu
                    menu = MainMenuScene(self.engine)
                    self.engine.set_scene(menu)
                    
    def update(self):
        """Update scene state."""
        pass
        
    def render(self, surface: pygame.Surface):
        """Render the game over screen."""
        surface.fill(COLOR_BLACK)
        
        # Game Over title
        title_text = self.title_font.render("GAME OVER", True, COLOR_RED)
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 100))
        surface.blit(title_text, title_rect)
        
        # Stats
        turns_text = self.font.render(f"Turns Survived: {self.turns_survived}", True, COLOR_WHITE)
        turns_rect = turns_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
        surface.blit(turns_text, turns_rect)
        
        # Instructions
        instruction_text = self.font.render("Press ENTER or ESC to return to menu", True, COLOR_WHITE)
        instruction_rect = instruction_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 100))
        surface.blit(instruction_text, instruction_rect)


