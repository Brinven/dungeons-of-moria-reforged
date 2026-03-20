"""Base scene class for all game scenes."""

from abc import ABC, abstractmethod
from typing import List
import pygame


class BaseScene(ABC):
    """Abstract base class for all game scenes."""
    
    def __init__(self, engine):
        """Initialize the scene with a reference to the engine."""
        self.engine = engine
        
    @abstractmethod
    def initialize(self):
        """Called when the scene is first loaded."""
        pass
        
    @abstractmethod
    def cleanup(self):
        """Called when leaving the scene."""
        pass
        
    @abstractmethod
    def handle_events(self, events: List[pygame.event.Event]):
        """Handle pygame events."""
        pass
        
    @abstractmethod
    def update(self):
        """Update scene state."""
        pass
        
    @abstractmethod
    def render(self, surface: pygame.Surface):
        """Render the scene."""
        pass


