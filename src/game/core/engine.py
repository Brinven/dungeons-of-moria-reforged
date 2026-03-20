"""Game engine with scene management."""

import pygame
from typing import Optional
from ..config import WINDOW_WIDTH, WINDOW_HEIGHT, FPS, ASSETS_DIR
from ..scenes.base_scene import BaseScene
from .sprites import SpriteManager


class Engine:
    """Main game engine managing the game loop and scene transitions."""

    def __init__(self):
        """Initialize the game engine."""
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Dungeons of Moria: Reforged")
        self.clock = pygame.time.Clock()
        self.running = True
        self.current_scene: Optional[BaseScene] = None
        # Persistent game state (survives scene transitions)
        self.bank_gold: int = 0
        self.bank_inventory: list = []
        # Sprite system
        self.sprite_manager = SpriteManager(ASSETS_DIR)
        
    def set_scene(self, scene: BaseScene):
        """Switch to a new scene."""
        if self.current_scene:
            self.current_scene.cleanup()
        self.current_scene = scene
        if self.current_scene:
            self.current_scene.initialize()
            
    def run(self):
        """Run the main game loop."""
        # Don't enable key repeat globally - scenes will handle it themselves
        # This prevents interference with menus
        
        while self.running:
            # Handle events
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False
                    
            # Update current scene
            if self.current_scene:
                self.current_scene.handle_events(events)
                self.current_scene.update()
                self.current_scene.render(self.screen)
            else:
                self.running = False
                
            pygame.display.flip()
            self.clock.tick(FPS)
            
        pygame.quit()
        
    def quit(self):
        """Quit the game."""
        self.running = False

