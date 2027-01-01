"""Cards that show everything about a piece of equipment at a glance."""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from src.core.crew import matching_look
from src.data.gear import AUGMENTS, DRONES, drone_effect
from src.data.species import SPECIES
from src.data.systems import SYSTEMS
from src.data.weapons import WEAPONS, stats_text
from src.ui import theme
from src.ui.assets import crew_frame, icon, scaled

WIDTH, HEIGHT = 448, 250
TEXT_SIZES = (19, 18, 17, 16)  # the largest one that fits is used


@dataclass
class Offer:
    """Everything a buyer wants to know."""

    picture: pygame.Surface
    name: str
    kind: str
    effects: list[str]
    desc: str
    warning: str = ""


def describe(kind: str, item: str, name: str = "", has_drones: bool = True) -> Offer:
    """Collects picture and texts of a weapon, drone, augment, system or recruit."""
    if kind == "weapon":
        weapon = WEAPONS[item]
        head, *effects = stats_text(weapon)
        picture = scaled(f"weapons/{weapon.kind}.png", 104, 48)
        return Offer(picture, weapon.name, head, effects, weapon.desc)
    if kind == "drone":
        drone = DRONES[item]
        if drone.kind in ("repair", "guard", "boarder"):
            picture = crew_frame("bot_" + drone.kind, 0, 56)
        else:
            picture = scaled(f"drones/{drone.kind}.png", 56, 56)
        warning = "" if has_drones else "Ohne Drohnensteuerung landet sie im Frachtraum."
        head = f"Drohne · {drone.power} Energie"
        return Offer(picture, drone.name, head, [drone_effect(drone)], drone.desc, warning)
    if kind == "augment":
        augment = AUGMENTS[item]
        effect, _, joke = augment.desc.partition(". ")
        effects = [effect.rstrip(".")]
        return Offer(icon("quest", 48, theme.YELLOW), augment.name, "Erweiterung", effects, joke)
    if kind == "system":
        system = SYSTEMS[item]
        effects = [f"Stufe {i + 1}: {level}" for i, level in enumerate(system.levels[:3])]
        head = "Subsystem" if system.subsystem else "Hauptsystem"
        return Offer(icon(item, 52, theme.CYAN), system.name, head, effects, system.desc)
    species = SPECIES[item]
    picture = scaled(f"crew/{matching_look(item, name)}_portrait.png", 72, 72)
    return Offer(picture, name, species.name, list(species.perks), species.desc)


def draw_card(target: pygame.Surface, rect: pygame.Rect, offer: Offer, hovered: bool) -> int:
    """Draws the card without its button and returns the lower edge of the text."""
    theme.panel(
        target,
        rect,
        theme.PANEL_LIGHT if hovered else theme.PANEL,
        theme.GREEN if hovered else theme.LINE,
        245,
        10,
    )
    target.blit(offer.picture, (rect.x + 12, rect.y + 10))
    left = rect.x + offer.picture.get_width() + 24
    y = rect.y + 8
    for line in theme.wrap(offer.name, 21, rect.right - left - 130, "head"):
        theme.text(target, line, (left, y), 21, theme.TEXT, "head")
        y += 24
    for line in theme.wrap(offer.kind, 17, rect.right - left - 130):
        theme.text(target, line, (left, y), 17, theme.CYAN)
        y += 20
    y = max(y + 6, rect.y + 16 + offer.picture.get_height())
    texts = [(effect, theme.GREEN) for effect in offer.effects]
    texts += [(offer.warning, theme.ACCENT), (offer.desc, theme.MUTED)]
    for size in TEXT_SIZES:
        lines = [
            (line, color)
            for text, color in texts
            if text
            for line in theme.wrap(text, size, rect.width - 28)
        ]
        if y + len(lines) * (size + 4) <= rect.bottom - 6:
            break
    for line, color in lines:
        theme.text(target, line, (rect.x + 14, y), size, color)
        y += size + 4
    return y
