"""Line of sight checking for ranged attacks."""

from typing import Tuple, List
from ..world.dungeon_gen import Dungeon


class LineOfSight:
    """Handles line of sight calculations."""
    
    @staticmethod
    def has_line_of_sight(dungeon: Dungeon, x1: int, y1: int, x2: int, y2: int) -> bool:
        """
        Check if there's a clear line of sight between two points.
        Uses Bresenham's line algorithm to check all tiles along the path.
        
        Args:
            dungeon: The dungeon to check
            x1, y1: Starting position
            x2, y2: Target position
            
        Returns:
            True if there's a clear line of sight (no walls blocking)
        """
        # Get all points along the line
        points = LineOfSight._get_line_points(x1, y1, x2, y2)
        
        # Check each point (skip first and last as they're the start/end positions)
        for x, y in points[1:-1]:
            if not dungeon.is_walkable(x, y):
                return False
                
        return True
    
    @staticmethod
    def _get_line_points(x1: int, y1: int, x2: int, y2: int) -> List[Tuple[int, int]]:
        """
        Get all points along a line using Bresenham's algorithm.
        
        Returns:
            List of (x, y) tuples along the line
        """
        points = []
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx - dy
        
        x, y = x1, y1
        
        while True:
            points.append((x, y))
            
            if x == x2 and y == y2:
                break
                
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy
                
        return points


