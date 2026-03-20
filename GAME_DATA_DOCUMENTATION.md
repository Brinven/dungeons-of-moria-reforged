# Dungeons of Moria: Reforged - Game Data Documentation

This document provides comprehensive information about all game mechanics, stats, monsters, items, and calculations.

## Table of Contents
1. [Stat Calculations](#stat-calculations)
2. [Character Classes](#character-classes)
3. [Monsters](#monsters)
4. [Base Items](#base-items)
5. [Item Affixes](#item-affixes)
6. [Combat System](#combat-system)
7. [Spell System](#spell-system)
8. [Level Scaling](#level-scaling)

---

## Stat Calculations

### Player Stats

#### Starting Stats by Class
- **Fighter**: HP 120, STR 15, CON 12, DEX 8, INT 6, Mana 0
- **Mage**: HP 70, STR 6, CON 7, DEX 10, INT 15, Mana 20
- **Necromancer**: HP 80, STR 7, CON 8, DEX 9, INT 14, Mana 18
- **Monk**: HP 90, STR 10, CON 10, DEX 14, INT 8, Mana 0
- **Cleric**: HP 100, STR 9, CON 11, DEX 9, INT 12, Mana 15

#### Level Up Bonuses
- **Max HP**: +10 per level
- **Strength**: +2 per level
- **Constitution**: +1 per level
- **Dexterity**: +1 per level
- **Intelligence**: +1 per level
- **Max Mana**: +2 per level (for magic users only)
- **Full HP/Mana Restore**: On level up

#### Experience System
- **Base XP to Next Level**: 100
- **XP Multiplier per Level**: 1.5x (e.g., Level 2 = 150, Level 3 = 225, etc.)

#### Mana Regeneration
- **Rate**: 1 mana every 3 turns
- **Only applies to**: Classes with max_mana > 0 (Mage, Necromancer, Cleric)

---

## Character Classes

### Fighter
- **HP**: 120
- **Max HP**: 120
- **Strength**: 15
- **Constitution**: 12
- **Dexterity**: 8
- **Intelligence**: 6
- **Mana**: 0
- **Max Mana**: 0
- **Description**: High HP and strength, low magic
- **Allowed Weapons**: All weapons
- **Allowed Armor**: All armor types

### Mage
- **HP**: 70
- **Max HP**: 70
- **Strength**: 6
- **Constitution**: 7
- **Dexterity**: 10
- **Intelligence**: 15
- **Mana**: 20
- **Max Mana**: 20
- **Description**: High intelligence, low HP
- **Allowed Weapons**: Daggers, Staves
- **Allowed Armor**: Cloth only
- **Spells**: Fireball

### Necromancer
- **HP**: 80
- **Max HP**: 80
- **Strength**: 7
- **Constitution**: 8
- **Dexterity**: 9
- **Intelligence**: 14
- **Mana**: 18
- **Max Mana**: 18
- **Description**: Dark magic user, balanced stats
- **Allowed Weapons**: Daggers, Staves
- **Allowed Armor**: Cloth only
- **Spells**: Eldritch Bolt

### Monk
- **HP**: 90
- **Max HP**: 90
- **Strength**: 10
- **Constitution**: 10
- **Dexterity**: 14
- **Intelligence**: 8
- **Mana**: 0
- **Max Mana**: 0
- **Description**: High dexterity, balanced fighter
- **Allowed Weapons**: Daggers only
- **Allowed Armor**: Leather and below (no chainmail/plate)

### Cleric
- **HP**: 100
- **Max HP**: 100
- **Strength**: 9
- **Constitution**: 11
- **Dexterity**: 9
- **Intelligence**: 12
- **Mana**: 15
- **Max Mana**: 15
- **Description**: Healing and support, balanced
- **Allowed Weapons**: Swords, Axes, Daggers (no bows/staves)
- **Allowed Armor**: All armor types

---

## Monsters

### Base Monster Stats

All monsters scale with player level. Base stats are shown below, but actual in-game stats are scaled.

#### Goblin
- **Base HP**: 20
- **Base Damage**: 5
- **Base XP**: 10
- **Base Level**: 1
- **Color**: Red (255, 0, 0)
- **Description**: A small, weak goblin

#### Orc
- **Base HP**: 40
- **Base Damage**: 8
- **Base XP**: 25
- **Base Level**: 2
- **Color**: Dark Red (200, 50, 50)
- **Description**: A larger, stronger orc warrior

#### Troll
- **Base HP**: 80
- **Base Damage**: 15
- **Base XP**: 50
- **Base Level**: 3
- **Color**: Brown (150, 100, 50)
- **Description**: A massive troll with high HP

#### Skeleton
- **Base HP**: 25
- **Base Damage**: 6
- **Base XP**: 15
- **Base Level**: 1
- **Color**: Gray (200, 200, 200)
- **Description**: An undead skeleton warrior

#### Spider
- **Base HP**: 15
- **Base Damage**: 4
- **Base XP**: 8
- **Base Level**: 1
- **Color**: Purple (100, 50, 100)
- **Description**: A venomous giant spider

### Monster Scaling Formula

Monsters spawn at levels between `(player_level - 2)` and `(player_level + 2)`, but never below their base level.

**Level Multiplier**: `1.0 + (monster_level - 1) * 0.2`
- Level 1: 1.0x (100%)
- Level 2: 1.2x (120%)
- Level 3: 1.4x (140%)
- Level 4: 1.6x (160%)
- etc.

**Scaled Stats**:
- `Scaled HP = Base HP * Level Multiplier`
- `Scaled Damage = Base Damage * Level Multiplier`
- `Scaled XP = Base XP * Level Multiplier`

### Monster Color Coding (Based on Level Difference)

Monsters are color-coded based on their level relative to the player:
- **Gray**: Monster level << Player level (far below)
- **Green**: Monster level < Player level (below)
- **Blue**: Monster level < Player level (slightly below)
- **White**: Monster level = Player level (same)
- **Yellow**: Monster level > Player level (above)
- **Red**: Monster level >> Player level (far above)
- **Purple**: Monster level >>> Player level (extremely above)
- **Black**: Boss monsters

---

## Base Items

### Weapons

#### Sword (sword_basic)
- **Type**: Weapon
- **Base Value**: 50 gold
- **Damage**: +1
- **Description**: A basic sword (+1 damage)
- **Allowed Classes**: Fighter, Cleric

#### Axe (axe_basic)
- **Type**: Weapon
- **Base Value**: 45 gold
- **Damage**: +2
- **Description**: A basic axe (+2 damage)
- **Allowed Classes**: Fighter, Cleric

#### Dagger (dagger_basic)
- **Type**: Weapon
- **Base Value**: 30 gold
- **Damage**: +1
- **Description**: A small dagger (+1 damage)
- **Allowed Classes**: All classes

#### Bow (bow_basic)
- **Type**: Weapon (Ranged)
- **Base Value**: 40 gold
- **Damage**: +1 (ranged)
- **Range**: 1-5 tiles
- **Description**: A basic bow (ranged +1 damage)
- **Allowed Classes**: Fighter, Mage, Necromancer
- **Requires**: Line of sight

#### Staff (staff_basic)
- **Type**: Weapon
- **Base Value**: 35 gold
- **Damage**: +1
- **Description**: A basic staff (+1 damage)
- **Allowed Classes**: Mage, Necromancer

### Armor

#### Cloth Armor (cloth_armor)
- **Type**: Armor
- **Base Value**: 20 gold
- **Description**: Basic cloth armor
- **Allowed Classes**: All classes

#### Leather Armor (leather_armor)
- **Type**: Armor
- **Base Value**: 40 gold
- **Description**: Basic leather armor
- **Allowed Classes**: Fighter, Monk, Cleric

#### Chainmail (chainmail)
- **Type**: Armor
- **Base Value**: 60 gold
- **Description**: Chainmail armor
- **Allowed Classes**: Fighter, Cleric

#### Plate Armor (plate_armor)
- **Type**: Armor
- **Base Value**: 80 gold
- **Description**: Heavy plate armor
- **Allowed Classes**: Fighter, Cleric

### Rings

#### Ring (ring_basic)
- **Type**: Ring
- **Base Value**: 25 gold
- **Description**: A simple ring
- **Allowed Classes**: All classes

### Potions

#### Minor Health Potion (minor_health_potion)
- **Type**: Potion
- **Base Value**: 5 gold
- **Effect**: Restores 10% HP
- **Description**: Restores 10% HP

#### Health Potion (health_potion)
- **Type**: Potion
- **Base Value**: 15 gold
- **Effect**: Restores 50% HP
- **Description**: Restores 50% HP

#### Superior Health Potion (superior_health_potion)
- **Type**: Potion
- **Base Value**: 30 gold
- **Effect**: Restores 75% HP
- **Description**: Restores 75% HP

#### Complete Heal Potion (complete_heal_potion)
- **Type**: Potion
- **Base Value**: 50 gold
- **Effect**: Restores 100% HP
- **Description**: Restores 100% HP

#### Minor Mana Potion (minor_mana_potion)
- **Type**: Potion
- **Base Value**: 5 gold
- **Effect**: Restores 25% Mana
- **Description**: Restores 25% Mana

#### Mana Potion (mana_potion)
- **Type**: Potion
- **Base Value**: 15 gold
- **Effect**: Restores 50% Mana
- **Description**: Restores 50% Mana

#### Superior Mana Potion (superior_mana_potion)
- **Type**: Potion
- **Base Value**: 30 gold
- **Effect**: Restores 75% Mana
- **Description**: Restores 75% Mana

#### Complete Mana Potion (complete_mana_potion)
- **Type**: Potion
- **Base Value**: 50 gold
- **Effect**: Restores 100% Mana
- **Description**: Restores 100% Mana

---

## Item Affixes

### Prefixes

Prefixes appear before the item name (e.g., "Mighty Sword").

#### Mighty (mighty)
- **Stat Modifiers**: +5 Strength
- **Example**: "Mighty Sword"

#### Strong (strong)
- **Stat Modifiers**: +3 Strength
- **Example**: "Strong Axe"

#### Hardy (hardy)
- **Stat Modifiers**: +4 Constitution
- **Example**: "Hardy Plate Armor"

#### Tough (tough)
- **Stat Modifiers**: +2 Constitution, +20 Max HP
- **Example**: "Tough Leather Armor"

#### Nimble (nimble)
- **Stat Modifiers**: +4 Dexterity
- **Example**: "Nimble Dagger"

#### Wise (wise)
- **Stat Modifiers**: +5 Intelligence
- **Example**: "Wise Staff"

### Suffixes

Suffixes appear after the item name (e.g., "Sword of the Whale").

#### of the Whale (whale)
- **Stat Modifiers**: +30 Max HP, +3 Constitution
- **Example**: "Ring of the Whale"

#### of the Bear (bear)
- **Stat Modifiers**: +4 Strength, +2 Constitution
- **Example**: "Axe of the Bear"

#### of the Eagle (eagle)
- **Stat Modifiers**: +5 Dexterity
- **Example**: "Dagger of the Eagle"

#### of the Fox (fox)
- **Stat Modifiers**: +3 Dexterity, +2 Intelligence
- **Example**: "Staff of the Fox"

#### of the Giant (giant)
- **Stat Modifiers**: +6 Strength
- **Example**: "Sword of the Giant"

#### of the Sage (sage)
- **Stat Modifiers**: +4 Intelligence
- **Example**: "Ring of the Sage"

### Affix Quality Scaling

Items with affixes gain additional damage:
- **One Affix (prefix OR suffix)**: +1 damage
- **Two Affixes (prefix AND suffix)**: +2 damage total

---

## Combat System

### Hit Chance Calculation

**Base Hit Chance**: 75%

**Formula**: `Hit Chance = 0.75 + (Attacker DEX - Defender DEX) * 0.02`

**Clamped Range**: 10% to 95%

### Damage Calculation

**Base Damage**: Attacker's Strength

**Weapon Damage**:
- Sword: +1
- Axe: +2
- Dagger: +1
- Bow: +1 (ranged)
- Staff: +1

**Weapon Stat Modifiers**: Any Strength bonuses from affixes are added

**Quality Bonus**:
- One affix: +1 damage
- Two affixes: +2 damage

**Random Variation**: +1 to +4

**Total Damage Formula**: 
```
Damage = Strength + Weapon Damage + Weapon STR Modifiers + Quality Bonus + Random(1-4)
Minimum Damage: 1
```

### Critical Hits

- **Chance**: 5% (1 in 20)
- **Damage Multiplier**: 2x
- **Notification**: "CRITICAL HIT!" in yellow/orange

### Ranged Attacks

- **Range**: 1-5 tiles (Manhattan distance)
- **Requires**: Line of sight (Bresenham's line algorithm)
- **Weapons**: Bow only (for now)

---

## Spell System

### Fireball (Mage)
- **Mana Cost**: Current player level
- **Damage Formula**: `D4 (1-4) + Level + Intelligence Bonus`
- **Range**: 1-5 tiles (same as ranged)
- **Requires**: Line of sight
- **Visual**: Red projectile
- **Example**: Level 5 Mage with INT 20 = 1-4 + 5 + (20/4) = 11-14 damage

### Eldritch Bolt (Necromancer)
- **Mana Cost**: Current player level
- **Damage Formula**: `D4 (1-4) + Level + Intelligence Bonus`
- **Range**: 1-5 tiles (same as ranged)
- **Requires**: Line of sight
- **Visual**: Black projectile
- **Example**: Level 5 Necromancer with INT 18 = 1-4 + 5 + (18/4) = 10-13 damage

### Intelligence Bonus Calculation

**Formula**: `Intelligence Bonus = Intelligence / 4` (rounded down)

---

## Level Scaling

### Player Level Scaling

**Monster Level Range**: `max(base_level, player_level - 2)` to `player_level + 2`

**Example**: Player Level 5
- Goblin (base 1): Can spawn at levels 3-7
- Orc (base 2): Can spawn at levels 3-7
- Troll (base 3): Can spawn at levels 3-7

### Monster Stat Scaling

**Level Multiplier**: `1.0 + (monster_level - 1) * 0.2`

**Example**: Level 5 Goblin
- Multiplier: 1.0 + (5-1) * 0.2 = 1.8x
- HP: 20 * 1.8 = 36
- Damage: 5 * 1.8 = 9
- XP: 10 * 1.8 = 18

---

## Item Drop Rates

### Monster Drops
- **Gold**: 30% chance, 5-20 gold
- **Items**: 40% chance (from loot table)

### Loot Table
Items are generated from the base items list with random affixes:
- **Prefix Chance**: Variable
- **Suffix Chance**: Variable
- **Both Affixes**: Possible but rare

---

## Additional Mechanics

### Item Pickup Range
- Items can be picked up from adjacent tiles (within 1 tile distance)
- Auto-equip: Items auto-equip if slot is empty and class allows it

### Death Modes
- **Permadeath**: Game over on death (currently disabled for testing)
- **Corpse Run**: 
  - Respawn in town naked
  - Lose all gold and items (dropped at respawn point)
  - Lose 10% XP
  - Can return to dungeon to recover items

### Bank System
- Gold and items can be stored in bank
- Bank persists across scene transitions
- Bank data is saved with game

### Save System
- 9 save slots available (save1 through save9)
- Saves include: Player stats, inventory, equipment, gold, level, XP, bank data
- Save location: `saves/` directory

---

## Notes for Adding New Content

### Adding Monsters
1. Edit `src/game/data/monsters.json`
2. Add entry with: name, hp, damage, xp, level, color, description
3. Monsters will automatically scale with player level

### Adding Items
1. Edit `src/game/data/items.json`
2. Add entry with: item_id, name, item_type, base_value, description
3. Update `src/game/items/item_restrictions.py` for class restrictions

### Adding Affixes
1. Edit `src/game/data/prefixes.json` or `suffixes.json`
2. Add entry with: affix_id, name, stat_modifiers
3. Stat modifiers can include: strength, constitution, dexterity, intelligence, max_hp

### Adding Spells
1. Edit `src/game/systems/spells.py`
2. Add new `SpellType` enum value
3. Update `SpellSystem` methods to handle new spell
4. Add spell casting logic in `DungeonScene._cast_spell()`

---

*Last Updated: Game Version 0.1.0*

