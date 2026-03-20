"""Character class selection scene."""

import pygame
from typing import List
from .base_scene import BaseScene
from ..config import WINDOW_WIDTH, WINDOW_HEIGHT, COLOR_WHITE, COLOR_BLACK
from ..world.character_class import CharacterClass, ClassStats
from ..world.death_mode import DeathMode
from ..scenes.town import TownScene


class ClassSelectionScene(BaseScene):
    """Character class selection screen."""
    
    def __init__(self, engine):
        """Initialize class selection."""
        super().__init__(engine)
        self.font = None
        self.title_font = None
        self.desc_font = None
        self.selected_class = 0
        self.classes = list(CharacterClass)
        self.show_death_mode_selection = False
        self.selected_death_mode = 0
        self.death_modes = list(DeathMode)
        self.selected_char_class = None
        self.show_name_input = False
        self.player_name = ""
        self.name_input_active = False
        
    def initialize(self):
        """Initialize the class selection."""
        self.font = pygame.font.Font(None, 36)
        self.title_font = pygame.font.Font(None, 64)
        self.desc_font = pygame.font.Font(None, 24)
        self.selected_class = 0
        self.show_death_mode_selection = False
        self.selected_death_mode = 0
        self.selected_char_class = None
        self.show_name_input = False
        self.player_name = ""
        self.name_input_active = False
        
    def cleanup(self):
        """Cleanup when leaving the scene."""
        pass
        
    def handle_events(self, events: List[pygame.event.Event]):
        """Handle menu input."""
        # Disable key repeat in menus
        pygame.key.set_repeat(0)
        
        for event in events:
            if event.type == pygame.KEYDOWN:
                if self.show_name_input:
                    # Name input
                    if event.key == pygame.K_BACKSPACE:
                        self.player_name = self.player_name[:-1]
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        if self.player_name.strip():
                            self._select_death_mode()
                        else:
                            # Default name if empty
                            self.player_name = "Adventurer"
                            self._select_death_mode()
                    elif event.key == pygame.K_ESCAPE:
                        self.show_name_input = False
                        self.show_death_mode_selection = True
                    elif event.unicode and event.unicode.isprintable() and len(self.player_name) < 20:
                        self.player_name += event.unicode
                elif self.show_death_mode_selection:
                    # Death mode selection
                    if event.key == pygame.K_UP:
                        self.selected_death_mode = (self.selected_death_mode - 1) % len(self.death_modes)
                    elif event.key == pygame.K_DOWN:
                        self.selected_death_mode = (self.selected_death_mode + 1) % len(self.death_modes)
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        # Move to name input
                        self.show_death_mode_selection = False
                        self.show_name_input = True
                        self.name_input_active = True
                    elif event.key == pygame.K_ESCAPE:
                        self.show_death_mode_selection = False
                else:
                    # Class selection
                    if event.key == pygame.K_UP:
                        self.selected_class = (self.selected_class - 1) % len(self.classes)
                    elif event.key == pygame.K_DOWN:
                        self.selected_class = (self.selected_class + 1) % len(self.classes)
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        self._select_class()
                    
    def _select_class(self):
        """Select class and show death mode selection."""
        self.selected_char_class = self.classes[self.selected_class]
        self.show_death_mode_selection = True
        self.selected_death_mode = 0
        self.show_name_input = False
        
    def _select_death_mode(self):
        """Start game with selected class, death mode, and name."""
        char_class = self.selected_char_class
        death_mode = self.death_modes[self.selected_death_mode]
        player_name = self.player_name.strip() if self.player_name.strip() else "Adventurer"

        from ..world.entities import Player
        player = Player(15, 10, char_class, death_mode, player_name)

        town = TownScene(self.engine, player)
        self.engine.set_scene(town)
        
    def update(self):
        """Update scene state."""
        pass
        
    def render(self, surface: pygame.Surface):
        """Render the class selection screen."""
        surface.fill(COLOR_BLACK)
        
        if self.show_name_input:
            # Name input screen
            title_text = self.title_font.render("Enter Character Name", True, COLOR_WHITE)
            title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, 150))
            surface.blit(title_text, title_rect)
            
            # Name input box
            input_box_width = 400
            input_box_height = 50
            input_box_x = (WINDOW_WIDTH - input_box_width) // 2
            input_box_y = WINDOW_HEIGHT // 2 - 25
            
            pygame.draw.rect(surface, (50, 50, 50), 
                           (input_box_x, input_box_y, input_box_width, input_box_height))
            pygame.draw.rect(surface, COLOR_WHITE, 
                           (input_box_x, input_box_y, input_box_width, input_box_height), 2)
            
            # Display name with cursor
            display_name = self.player_name + ("_" if self.name_input_active else "")
            name_text = self.font.render(display_name, True, COLOR_WHITE)
            name_rect = name_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            surface.blit(name_text, name_rect)
            
            # Instructions
            inst_text = self.desc_font.render("Type your name, then press ENTER", True, (200, 200, 200))
            inst_rect = inst_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 80))
            surface.blit(inst_text, inst_rect)
            
        elif self.show_death_mode_selection:
            # Death mode selection screen
            title_text = self.title_font.render("Select Death Mode", True, COLOR_WHITE)
            title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, 80))
            surface.blit(title_text, title_rect)
            
            # Death mode list
            y_offset = 200
            for i, death_mode in enumerate(self.death_modes):
                y = y_offset + i * 100
                # Highlight selected mode more clearly
                if i == self.selected_death_mode:
                    color = COLOR_WHITE
                    # Draw background highlight
                    highlight_rect = pygame.Rect(WINDOW_WIDTH // 2 - 200, y - 30, 400, 60)
                    pygame.draw.rect(surface, (50, 50, 50), highlight_rect)
                    pygame.draw.rect(surface, COLOR_WHITE, highlight_rect, 2)
                else:
                    color = (128, 128, 128)
                
                # Mode name
                mode_name = death_mode.value.replace('_', ' ').title()
                mode_text = self.font.render(mode_name, True, color)
                mode_rect = mode_text.get_rect(center=(WINDOW_WIDTH // 2, y))
                surface.blit(mode_text, mode_rect)
                
                # Mode description
                if i == self.selected_death_mode:
                    if death_mode == DeathMode.PERMADEATH:
                        desc = "Game over when you die. No second chances."
                    else:  # CORPSE_RUN
                        desc = "Respawn in town naked. Lose 10% XP. Gear stays in dungeon."
                    desc_text = self.desc_font.render(desc, True, (200, 200, 200))
                    desc_rect = desc_text.get_rect(center=(WINDOW_WIDTH // 2, y + 40))
                    surface.blit(desc_text, desc_rect)
                
                # Selection indicator
                if i == self.selected_death_mode:
                    pygame.draw.polygon(surface, COLOR_WHITE, [
                        (mode_rect.left - 30, mode_rect.centery),
                        (mode_rect.left - 15, mode_rect.centery - 8),
                        (mode_rect.left - 15, mode_rect.centery + 8)
                    ])
            
            # Instructions
            inst_text = self.font.render("ENTER: Select, ESC: Back", True, (128, 128, 128))
            inst_rect = inst_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 50))
            surface.blit(inst_text, inst_rect)
        else:
            # Class selection screen
            title_text = self.title_font.render("Select Your Class", True, COLOR_WHITE)
            title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, 80))
            surface.blit(title_text, title_rect)
            
            # Class list
            y_offset = 150
            for i, char_class in enumerate(self.classes):
                y = y_offset + i * 80
                color = COLOR_WHITE if i == self.selected_class else (128, 128, 128)
                
                # Class name
                class_name = char_class.value.capitalize()
                class_text = self.font.render(class_name, True, color)
                class_rect = class_text.get_rect(center=(WINDOW_WIDTH // 2, y))
                surface.blit(class_text, class_rect)
                
                # Class description
                if i == self.selected_class:
                    desc = ClassStats.get_description(char_class)
                    desc_text = self.desc_font.render(desc, True, (200, 200, 200))
                    desc_rect = desc_text.get_rect(center=(WINDOW_WIDTH // 2, y + 30))
                    surface.blit(desc_text, desc_rect)
                    
                    # Show starting stats
                    stats = ClassStats.get_starting_stats(char_class)
                    stats_text = f"HP: {stats.max_hp} | STR: {stats.strength} | CON: {stats.constitution} | DEX: {stats.dexterity} | INT: {stats.intelligence}"
                    stats_surface = self.desc_font.render(stats_text, True, (150, 150, 255))
                    stats_rect = stats_surface.get_rect(center=(WINDOW_WIDTH // 2, y + 50))
                    surface.blit(stats_surface, stats_rect)
                
                # Selection indicator
                if i == self.selected_class:
                    pygame.draw.polygon(surface, COLOR_WHITE, [
                        (class_rect.left - 30, class_rect.centery),
                        (class_rect.left - 15, class_rect.centery - 8),
                        (class_rect.left - 15, class_rect.centery + 8)
                    ])
            
            # Instructions
            inst_text = self.font.render("ENTER: Select Class", True, (128, 128, 128))
            inst_rect = inst_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 50))
            surface.blit(inst_text, inst_rect)

