"""Shared inventory logic for potion use, equipping, and rendering."""

import pygame
from typing import List, Optional
from ..items.base_items import ItemType
from ..items.item_restrictions import ItemRestrictions
from ..config import WINDOW_WIDTH, WINDOW_HEIGHT


def use_potion(player, index: int) -> bool:
    """
    Use a potion from player inventory.

    Returns True if a potion was consumed, False otherwise.
    """
    item = player.inventory.get_item(index)
    if not item or item.base_item.item_type != ItemType.POTION:
        return False

    item_id = item.base_item.item_id

    # Health potions
    if 'health_potion' in item_id or 'heal' in item_id:
        if 'minor' in item_id:
            heal = int(player.stats.max_hp * 0.10)
        elif 'superior' in item_id:
            heal = int(player.stats.max_hp * 0.75)
        elif 'complete' in item_id:
            heal = player.stats.max_hp
        else:
            heal = int(player.stats.max_hp * 0.50)
        player.stats.heal(heal)
        player.inventory.remove_item(item)
        return True

    # Mana potions
    if 'mana_potion' in item_id or 'mana' in item_id:
        if player.stats.max_mana <= 0:
            return False
        if 'minor' in item_id:
            mana = int(player.stats.max_mana * 0.25)
        elif 'superior' in item_id:
            mana = int(player.stats.max_mana * 0.75)
        elif 'complete' in item_id:
            mana = player.stats.max_mana
        else:
            mana = int(player.stats.max_mana * 0.50)
        if mana > 0:
            player.stats.mana = min(player.stats.max_mana, player.stats.mana + mana)
            player.inventory.remove_item(item)
            return True

    return False


def equip_item(player, index: int, notifications: List[tuple]) -> None:
    """Equip a non-potion item from inventory, with class restriction checks."""
    item = player.inventory.get_item(index)
    if not item or item.base_item.item_type == ItemType.POTION:
        return

    if not ItemRestrictions.can_equip_item(player.char_class, item.base_item.item_id, item.base_item.item_type):
        class_name = player.char_class.value.capitalize()
        notifications.append((f"{class_name}s cannot equip {item.get_name()}!", (255, 0, 0), 120))
        return

    old_item = player.equipment.equip(item)
    if old_item:
        player.inventory.add_item(old_item)
    player.inventory.remove_item(item)
    player.update_stats_from_equipment()


def format_stat_modifiers(modifiers: dict) -> str:
    """Format stat modifiers dict into a display string like '+3 STR +2 CON'."""
    labels = {
        'strength': 'STR', 'constitution': 'CON', 'dexterity': 'DEX',
        'intelligence': 'INT', 'max_hp': 'HP',
    }
    parts = [f"+{v} {labels[k]}" for k, v in modifiers.items() if k in labels]
    return " ".join(parts)


# ---------------------------------------------------------------------------
# Combat stat helpers (mirroring CombatSystem logic for display purposes)
# ---------------------------------------------------------------------------

_WEAPON_BASE_DAMAGE = {
    'axe': 2,
}
_WEAPON_DEFAULT_DAMAGE = 1  # sword, dagger, bow, staff, etc.

_ARMOR_DEFENSE = {
    'plate': 8, 'chainmail': 5, 'chain': 5, 'leather': 3, 'cloth': 1,
}

_ARMOR_TIER_LABEL = {
    'plate': 'Heavy', 'chainmail': 'Medium', 'chain': 'Medium',
    'leather': 'Light', 'cloth': 'Cloth',
}


def get_weapon_damage(weapon) -> int:
    """Get the damage contribution of a weapon (before strength/d4)."""
    if not weapon:
        return 0
    weapon_id = weapon.base_item.item_id.lower()
    base = _WEAPON_DEFAULT_DAMAGE
    for key, val in _WEAPON_BASE_DAMAGE.items():
        if key in weapon_id:
            base = val
            break
    mods = weapon.get_stat_modifiers()
    base += mods.get('strength', 0)
    if weapon.prefix or weapon.suffix:
        base += 1
    if weapon.prefix and weapon.suffix:
        base += 1
    return base


def get_armor_defense(armor) -> int:
    """Get the defense value of an armor piece (before constitution)."""
    if not armor:
        return 0
    armor_id = armor.base_item.item_id.lower()
    base = 0
    for key, val in _ARMOR_DEFENSE.items():
        if key in armor_id:
            base = val
            break
    mods = armor.get_stat_modifiers()
    base += mods.get('constitution', 0)
    if armor.prefix or armor.suffix:
        base += 1
    if armor.prefix and armor.suffix:
        base += 1
    return base


def get_armor_tier(armor) -> str:
    """Get the tier label of an armor piece (Cloth/Light/Medium/Heavy)."""
    if not armor:
        return ""
    armor_id = armor.base_item.item_id.lower()
    for key, label in _ARMOR_TIER_LABEL.items():
        if key in armor_id:
            return label
    return ""


def get_player_damage_range(player) -> tuple:
    """Get player's total damage range (min, max) with current equipment."""
    from ..world.character_class import CharacterClass
    weapon_dmg = get_weapon_damage(player.equipment.weapon)
    # Monk unarmed bonus when no weapon equipped
    if (not player.equipment.weapon and
            hasattr(player, 'char_class') and
            player.char_class == CharacterClass.MONK):
        weapon_dmg = getattr(player, 'level', 1) + player.stats.dexterity // 4
    base = player.stats.strength + weapon_dmg
    return (base + 1, base + 4)  # +d4


def get_player_defense(player) -> int:
    """Get player's total defense with current equipment."""
    defense = player.stats.constitution // 5
    defense += get_armor_defense(player.equipment.armor)
    return defense


# ---------------------------------------------------------------------------
# Inventory rendering
# ---------------------------------------------------------------------------

def render_inventory(surface: pygame.Surface, player, font, inv_font,
                     scroll_offset: int = 0) -> None:
    """Render the inventory overlay panel."""
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
    overlay.set_alpha(200)
    overlay.fill((0, 0, 0))
    surface.blit(overlay, (0, 0))

    panel_width = 650
    panel_height = 530
    panel_x = (WINDOW_WIDTH - panel_width) // 2
    panel_y = (WINDOW_HEIGHT - panel_height) // 2

    pygame.draw.rect(surface, (50, 50, 50),
                     (panel_x, panel_y, panel_width, panel_height))
    pygame.draw.rect(surface, (255, 255, 255),
                     (panel_x, panel_y, panel_width, panel_height), 2)

    # Title
    title = font.render("INVENTORY", True, (255, 255, 255))
    title_rect = title.get_rect(center=(panel_x + panel_width // 2, panel_y + 25))
    surface.blit(title, title_rect)

    # --- Player combat summary bar ---
    dmg_min, dmg_max = get_player_damage_range(player)
    total_def = get_player_defense(player)
    summary = f"ATK: {dmg_min}-{dmg_max}    DEF: {total_def}    STR: {player.stats.strength}  CON: {player.stats.constitution}  DEX: {player.stats.dexterity}  INT: {player.stats.intelligence}"
    summary_surface = inv_font.render(summary, True, (200, 200, 150))
    surface.blit(summary_surface, (panel_x + 20, panel_y + 48))

    # Divider
    pygame.draw.line(surface, (100, 100, 100),
                     (panel_x + 15, panel_y + 65), (panel_x + panel_width - 15, panel_y + 65))

    # --- Equipment slots ---
    equip_y = panel_y + 72
    equip_text = inv_font.render("EQUIPPED:", True, (200, 200, 255))
    surface.blit(equip_text, (panel_x + 20, equip_y))

    slot_data = [
        ("Weapon:", player.equipment.weapon),
        ("Armor:", player.equipment.armor),
        ("Ring:", player.equipment.ring),
    ]

    for i, (slot_name, item) in enumerate(slot_data):
        y = equip_y + 22 + i * 28
        slot_text = inv_font.render(slot_name, True, (255, 255, 255))
        surface.blit(slot_text, (panel_x + 30, y))
        if item:
            item_name = inv_font.render(item.get_name(), True, (200, 200, 100))
            surface.blit(item_name, (panel_x + 110, y))

            # Combat stat for this slot
            combat_str = _get_item_combat_label(item)
            affix_str = format_stat_modifiers(item.get_stat_modifiers())
            detail = f"{combat_str}  {affix_str}".strip()
            if detail:
                detail_surface = inv_font.render(detail, True, (150, 200, 150))
                surface.blit(detail_surface, (panel_x + 110, y + 14))
        else:
            empty_surface = inv_font.render("(empty)", True, (100, 100, 100))
            surface.blit(empty_surface, (panel_x + 110, y))

    # Divider
    div_y = equip_y + 22 + 3 * 28 + 4
    pygame.draw.line(surface, (100, 100, 100),
                     (panel_x + 15, div_y), (panel_x + panel_width - 15, div_y))

    # --- Inventory items ---
    inv_y = div_y + 6
    inv_label = inv_font.render("INVENTORY:", True, (200, 200, 255))
    surface.blit(inv_label, (panel_x + 20, inv_y))

    visible_items = 8
    start_idx = scroll_offset
    end_idx = min(start_idx + visible_items, len(player.inventory.items))
    visible_inventory = player.inventory.items[start_idx:end_idx]

    for i, item in enumerate(visible_inventory):
        actual_index = start_idx + i
        y = inv_y + 22 + i * 32

        if item.base_item.item_type == ItemType.POTION:
            color = (0, 255, 0)
            label = f"{actual_index+1}. {item.get_name()} (USE)"
            item_surface = inv_font.render(label, True, color)
            surface.blit(item_surface, (panel_x + 30, y))
        else:
            can_equip = ItemRestrictions.can_equip_item(
                player.char_class, item.base_item.item_id, item.base_item.item_type
            )
            color = (255, 0, 0) if not can_equip else (255, 255, 255)
            label = f"{actual_index+1}. {item.get_name()}"
            item_surface = inv_font.render(label, True, color)
            surface.blit(item_surface, (panel_x + 30, y))

            # Show combat value + stat mods + comparison to equipped
            combat_str = _get_item_combat_label(item)
            affix_str = format_stat_modifiers(item.get_stat_modifiers())
            compare_str = _get_comparison_label(player, item)
            detail = f"{combat_str}  {affix_str}  {compare_str}".strip()
            if detail:
                stats_color = (200, 0, 0) if not can_equip else (200, 200, 255)
                detail_surface = inv_font.render(detail, True, stats_color)
                surface.blit(detail_surface, (panel_x + 30, y + 15))

    # Instructions
    has_scroll = len(player.inventory.items) > visible_items
    if has_scroll:
        inst = "Press 1-9 to use/equip, UP/DOWN to scroll, I to close"
    else:
        inst = "Press 1-9 to use/equip, I to close"
    inst_text = inv_font.render(inst, True, (128, 128, 128))
    surface.blit(inst_text, (panel_x + 20, panel_y + panel_height - 30))


def _get_item_combat_label(item) -> str:
    """Get a combat-relevant label for an item (DMG for weapons, DEF for armor)."""
    if item.base_item.item_type == ItemType.WEAPON:
        dmg = get_weapon_damage(item)
        return f"[DMG +{dmg}]"
    elif item.base_item.item_type == ItemType.ARMOR:
        defense = get_armor_defense(item)
        tier = get_armor_tier(item)
        tier_str = f" {tier}" if tier else ""
        return f"[DEF +{defense}{tier_str}]"
    return ""


def _get_comparison_label(player, item) -> str:
    """Compare an inventory item to the currently equipped item in its slot."""
    if item.base_item.item_type == ItemType.WEAPON:
        current_dmg = get_weapon_damage(player.equipment.weapon)
        new_dmg = get_weapon_damage(item)
        diff = new_dmg - current_dmg
    elif item.base_item.item_type == ItemType.ARMOR:
        current_def = get_armor_defense(player.equipment.armor)
        new_def = get_armor_defense(item)
        diff = new_def - current_def
    else:
        return ""

    if diff > 0:
        return f"(+{diff} upgrade)"
    elif diff < 0:
        return f"({diff} downgrade)"
    else:
        return "(same)"
