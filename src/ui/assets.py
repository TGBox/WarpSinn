"""Loads and caches fonts, images and tinted icons. Missing files never crash the game."""

from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

import pygame

Color = tuple[int, int, int]


def asset_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent)) / "assets"
    return Path(__file__).resolve().parents[2] / "assets"


@lru_cache(maxsize=64)
def font(size: int, style: str = "body") -> pygame.font.Font:
    """Styles: body, bold, title, head."""
    name = {
        "body": "Barlow-Medium",
        "bold": "Barlow-SemiBold",
        "title": "ChakraPetch-Bold",
        "head": "ChakraPetch-SemiBold",
    }[style]
    path = asset_root() / "fonts" / f"{name}.ttf"
    try:
        return pygame.font.Font(str(path), size)
    except (OSError, pygame.error):
        return pygame.font.SysFont(None, size)


@lru_cache(maxsize=256)
def image(path: str) -> pygame.Surface:
    """Loads an image relative to assets/sprites, or a visible placeholder."""
    try:
        picture = pygame.image.load(str(asset_root() / "sprites" / path))
        if pygame.display.get_surface() is None:
            return picture
        return picture.convert() if path.endswith(".jpg") else picture.convert_alpha()
    except (OSError, pygame.error):
        placeholder = pygame.Surface((64, 64), pygame.SRCALPHA)
        placeholder.fill((255, 0, 200, 120))
        return placeholder


@lru_cache(maxsize=1)
def rocket() -> pygame.Surface:
    """A missile in flight, nose to the right."""
    big = pygame.Surface((184, 80), pygame.SRCALPHA)
    pygame.draw.polygon(big, (120, 40, 36), [(8, 4), (62, 26), (62, 54), (8, 76), (24, 40)])
    pygame.draw.rect(big, (224, 228, 238), (24, 24, 108, 32), border_radius=6)
    pygame.draw.rect(big, (150, 158, 178), (24, 44, 108, 12), border_radius=6)
    pygame.draw.rect(big, (214, 76, 52), (86, 24, 14, 32))
    pygame.draw.polygon(big, (232, 92, 56), [(130, 24), (180, 40), (130, 56)])
    pygame.draw.rect(big, (52, 58, 76), (14, 28, 14, 24))
    return pygame.transform.smoothscale(big, (46, 20))


@lru_cache(maxsize=4)
def backdrop(name: str, width: int) -> pygame.Surface:
    """Background that fills a canvas of this width, cropped at the top and bottom."""
    picture = image(f"backgrounds/{name}.jpg")
    full, height = picture.get_size()
    if width == full:
        return picture
    keep = round(height * full / width)
    part = picture.subsurface((0, (height - keep) // 2, full, keep))
    return pygame.transform.smoothscale(part, (width, height))


@lru_cache(maxsize=1024)
def icon(name: str, size: int, color: Color = (255, 255, 255)) -> pygame.Surface:
    picture = pygame.transform.smoothscale(image(f"icons/{name}.png"), (size, size))
    tint = pygame.Surface((size, size), pygame.SRCALPHA)
    tint.fill((*color, 255))
    picture = picture.copy()
    picture.blit(tint, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return picture


@lru_cache(maxsize=256)
def scaled(path: str, width: int, height: int, flip: bool = False) -> pygame.Surface:
    picture = pygame.transform.smoothscale(image(path), (width, height))
    return pygame.transform.flip(picture, True, False) if flip else picture


@lru_cache(maxsize=2048)
def crew_frame(species: str, frame: int, size: int, flip: bool = False) -> pygame.Surface:
    sheet = image(f"crew/{species}.png")
    height = sheet.get_height()
    frame = min(frame, sheet.get_width() // height - 1)
    picture = sheet.subsurface((frame * height, 0, height, height))
    if size != height:
        picture = pygame.transform.smoothscale(picture, (size, size))
    return pygame.transform.flip(picture, True, False) if flip else picture


@lru_cache(maxsize=512)
def glow(radius: int, color: Color) -> pygame.Surface:
    """Soft additive light blob."""
    radius = max(2, radius)
    surface = pygame.Surface((radius * 2, radius * 2))
    steps = min(radius, 24)
    for i in range(steps):
        share = i / steps
        strength = share**2.2
        pygame.draw.circle(
            surface,
            [int(c * strength) for c in color],
            (radius, radius),
            max(1, int(radius * (1 - share))),
        )
    return surface


def add_glow(target: pygame.Surface, pos: tuple[float, float], radius: float, color: Color) -> None:
    light = glow(int(radius), color)
    target.blit(
        light,
        (pos[0] - light.get_width() / 2, pos[1] - light.get_height() / 2),
        special_flags=pygame.BLEND_RGB_ADD,
    )
