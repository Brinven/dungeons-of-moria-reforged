"""Procedural dungeon generation."""

import random
from typing import List, Tuple, Optional
from ..config import MAP_WIDTH, MAP_HEIGHT, MIN_ROOM_SIZE, MAX_ROOM_SIZE, MAX_ROOMS


class Room:
    """Represents a room in the dungeon."""
    
    def __init__(self, x: int, y: int, width: int, height: int):
        """Initialize a room."""
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        
    def center(self) -> Tuple[int, int]:
        """Get the center coordinates of the room."""
        center_x = self.x + self.width // 2
        center_y = self.y + self.height // 2
        return (center_x, center_y)
        
    def intersects(self, other: 'Room') -> bool:
        """Check if this room intersects with another room."""
        return (self.x <= other.x + other.width and
                self.x + self.width >= other.x and
                self.y <= other.y + other.height and
                self.y + self.height >= other.y)


class Dungeon:
    """Represents a dungeon level."""
    
    def __init__(self, width: int = MAP_WIDTH, height: int = MAP_HEIGHT):
        """Initialize an empty dungeon."""
        self.width = width
        self.height = height
        self.tiles = [['wall' for _ in range(width)] for _ in range(height)]
        self.rooms: List[Room] = []
        self.stairs_down: Optional[Tuple[int, int]] = None
        self.stairs_up: Optional[Tuple[int, int]] = None
        
    def generate(self):
        """Generate a new dungeon layout."""
        # Clear dungeon
        self.tiles = [['wall' for _ in range(self.width)] for _ in range(self.height)]
        self.rooms = []
        
        # Generate rooms
        for _ in range(MAX_ROOMS):
            # Random room size
            room_width = random.randint(MIN_ROOM_SIZE, MAX_ROOM_SIZE)
            room_height = random.randint(MIN_ROOM_SIZE, MAX_ROOM_SIZE)
            
            # Random position
            x = random.randint(1, self.width - room_width - 1)
            y = random.randint(1, self.height - room_height - 1)
            
            new_room = Room(x, y, room_width, room_height)
            
            # Check for intersections
            if not any(new_room.intersects(existing_room) for existing_room in self.rooms):
                # Carve out the room
                self._carve_room(new_room)
                self.rooms.append(new_room)
                
                # Connect to previous room with corridor
                if len(self.rooms) > 1:
                    prev_room = self.rooms[-2]
                    self._create_corridor(prev_room.center(), new_room.center())
        
        # Place stairs down in the last room
        if self.rooms:
            last_room = self.rooms[-1]
            center_x, center_y = last_room.center()
            self.stairs_down = (center_x, center_y)
            self.tiles[center_y][center_x] = 'stairs'
            
        # Place stairs up in the first room
        if self.rooms:
            first_room = self.rooms[0]
            center_x, center_y = first_room.center()
            # Ensure the center is actually a floor tile (should be, but verify)
            # If not, find a floor tile within the room
            if self.tiles[center_y][center_x] != 'floor':
                # Find any floor tile in the first room
                for y in range(first_room.y, first_room.y + first_room.height):
                    for x in range(first_room.x, first_room.x + first_room.width):
                        if 0 <= x < self.width and 0 <= y < self.height:
                            if self.tiles[y][x] == 'floor':
                                center_x, center_y = x, y
                                break
                    if self.tiles[center_y][center_x] == 'floor':
                        break
            self.stairs_up = (center_x, center_y)
            self.tiles[center_y][center_x] = 'stairs'  # Mark as stairs (stairs are walkable)
                
    def _carve_room(self, room: Room):
        """Carve out a room in the dungeon."""
        for y in range(room.y, room.y + room.height):
            for x in range(room.x, room.x + room.width):
                if 0 <= x < self.width and 0 <= y < self.height:
                    self.tiles[y][x] = 'floor'
                    
    def _create_corridor(self, start: Tuple[int, int], end: Tuple[int, int]):
        """Create a corridor between two points."""
        x1, y1 = start
        x2, y2 = end
        
        # L-shaped corridor
        # First horizontal, then vertical
        for x in range(min(x1, x2), max(x1, x2) + 1):
            if 0 <= x < self.width and 0 <= y1 < self.height:
                if self.tiles[y1][x] == 'wall':
                    self.tiles[y1][x] = 'floor'
                    
        for y in range(min(y1, y2), max(y1, y2) + 1):
            if 0 <= x2 < self.width and 0 <= y < self.height:
                if self.tiles[y][x2] == 'wall':
                    self.tiles[y][x2] = 'floor'
                    
    def get_tile(self, x: int, y: int) -> str:
        """Get tile type at position."""
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.tiles[y][x]
        return 'wall'
        
    def set_tile(self, x: int, y: int, tile_type: str):
        """Set tile type at position."""
        if 0 <= x < self.width and 0 <= y < self.height:
            self.tiles[y][x] = tile_type
            
    def is_walkable(self, x: int, y: int) -> bool:
        """Check if a position is walkable."""
        tile = self.get_tile(x, y)
        return tile in ['floor', 'door', 'stairs']
        
    def get_random_floor_position(self) -> Optional[Tuple[int, int]]:
        """Get a random floor position."""
        floor_positions = []
        for y in range(self.height):
            for x in range(self.width):
                if self.tiles[y][x] == 'floor':
                    floor_positions.append((x, y))
                    
        if floor_positions:
            return random.choice(floor_positions)
        return None

