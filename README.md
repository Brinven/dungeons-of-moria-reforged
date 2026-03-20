# Dungeons of Moria: Reforged

A modern roguelike game inspired by classic Moria, featuring procedurally-generated dungeons, turn-based combat, and a Diablo-style item system with prefixes and suffixes.

## Features

- **Procedural Dungeon Generation**: Each run features unique dungeon layouts with rooms and corridors
- **Turn-Based Combat**: Strategic combat system with hit/miss calculations and stat-based damage
- **Diablo-Style Items**: Items with random prefixes and suffixes that modify stats (e.g., "Mighty Sword of the Whale")
- **Town & Shops**: Visit town to buy and sell items with shopkeepers
- **Inventory & Equipment**: Manage your gear and equip items to boost your stats
- **Save/Load System**: Save your progress and continue your adventure later
- **8-bit Style Graphics**: Retro pixel-art aesthetic

## Requirements

- Python 3.11 or higher (3.11-3.13 recommended; Python 3.14+ requires pygame-ce)
- pygame 2.5.0 or higher (or pygame-ce for Python 3.14+)
- Windows 11 (tested on Windows, may work on other platforms)

## Installation

1. Clone or download this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   
   **Note for Python 3.14+ users:** If you encounter build errors with pygame, use pygame-ce instead:
   ```bash
   pip install pygame-ce
   ```
   
   Or using the project file:
   ```bash
   pip install -e .
   ```

## Running the Game

### Development Mode

Run the game directly:
```bash
python main.py
```

Or use the provided script (Windows):
```bash
scripts\run_dev.bat
```

### Controls

**Movement:**
- Arrow keys or WASD
- Numpad keys (including diagonals)

**Actions:**
- `I` - Open/close inventory
- `E` - Interact (talk to shopkeeper, etc.)
- `T` - Return to town (from dungeon)
- `S` - Save game (in town)
- `D` - Enter dungeon (from town)
- `ESC` - Return to menu / Close windows

**Inventory:**
- `1-9` - Equip item from inventory
- `TAB` - Switch between buy/sell in shop

**Combat:**
- Move into monsters to attack
- Monsters will move toward you and attack when adjacent

## Gameplay

1. **Start a New Game**: Begin in town with starting gear and gold
2. **Visit the Shop**: Talk to the merchant (press E near them) to buy and sell items
3. **Enter the Dungeon**: Press D to enter the procedurally-generated dungeon
4. **Fight Monsters**: Move into monsters to attack them. They drop items and XP
5. **Collect Loot**: Pick up items dropped by monsters
6. **Equip Items**: Open inventory (I) and press 1-9 to equip items
7. **Level Up**: Gain experience from killing monsters to level up and increase stats
8. **Return to Town**: Press T in dungeon to return to town and sell loot
9. **Save Progress**: Press S in town to save your game

## Project Structure

```
dungeons_of_moria_reforged/
├── src/
│   └── game/
│       ├── core/          # Engine, input, rendering
│       ├── scenes/         # Game scenes (menu, town, dungeon)
│       ├── world/          # Entities, dungeon generation, stats
│       ├── items/          # Item system, affixes, inventory
│       ├── systems/        # Combat, shops, saving/loading
│       └── data/           # JSON data files (items, monsters, affixes)
├── assets/                 # Game assets (sprites, audio)
├── saves/                  # Save game files
├── tests/                  # Unit tests
├── scripts/                # Build and run scripts
└── main.py                 # Entry point
```

## Building an Executable

To create a standalone Windows executable:

1. Install PyInstaller:
   ```bash
   pip install pyinstaller
   ```

2. Run the build script:
   ```bash
   scripts\build_exe.bat
   ```

Or manually:
```bash
pyinstaller --onefile --windowed --name "DungeonsOfMoria" main.py
```

## Development

### Running Tests

```bash
pytest tests/
```

### Code Structure

- **Scenes**: Each major game state (menu, town, dungeon) is a scene class
- **Entities**: Player, monsters, and NPCs inherit from base Entity class
- **Items**: Base items + affix system creates varied loot
- **Combat**: Turn-based system with hit chance and damage calculations
- **Dungeon Generation**: Room-and-corridor algorithm for procedural layouts

## License

This project is provided as-is for educational and entertainment purposes.

## Credits

Inspired by:
- Classic Moria roguelike
- Diablo item system
- Traditional roguelike mechanics

## Version

Current version: 0.1.0 (MVP)

## Future Enhancements

- More item types and affixes
- Multiple dungeon levels
- Skill system
- More monster variety
- Sound effects and music
- Minimap
- Achievements

