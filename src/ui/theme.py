"""Colours and drawing primitives that give every screen the same look."""

from __future__ import annotations

from functools import lru_cache

import pygame

from src.ui.assets import Color, font, icon

WIDTH, HEIGHT = 1920, 1080  # the width grows with wide windows, see set_width
BASE_WIDTH, MAX_WIDTH = 1920, 3840

INK = (10, 13, 24)
PANEL = (18, 24, 42)
PANEL_LIGHT = (30, 40, 66)
LINE = (74, 94, 138)
TEXT = (232, 238, 248)
MUTED = (150, 164, 192)
DIM = (92, 106, 134)
ACCENT = (255, 158, 66)
CYAN = (92, 208, 255)
GREEN = (108, 224, 132)
RED = (255, 92, 92)
YELLOW = (255, 214, 92)
BLUE_OPTION = (124, 196, 255)
VIOLET = (190, 130, 255)
ION = (110, 200, 255)


def set_width(window: tuple[int, int]) -> None:
    """Fits the canvas width to the window ratio, from 16:9 up to 32:9."""
    global WIDTH
    wanted = round(HEIGHT * window[0] / max(1, window[1]) / 2) * 2
    WIDTH = max(BASE_WIDTH, min(MAX_WIDTH, wanted))
    if abs(WIDTH - BASE_WIDTH) < 8:
        WIDTH = BASE_WIDTH
    veil.cache_clear()


def set_colorblind(enabled: bool) -> None:
    """Swaps the green/red signal pair for blue/orange."""
    global GREEN, RED
    GREEN, RED = ((92, 168, 255), (255, 122, 40)) if enabled else ((108, 224, 132), (255, 92, 92))


def mix(a: Color, b: Color, share: float) -> Color:
    return tuple(int(x + (y - x) * share) for x, y in zip(a, b, strict=True))  # type: ignore[return-value]


def health_color(share: float) -> Color:
    return GREEN if share > 0.6 else YELLOW if share > 0.3 else RED


@lru_cache(maxsize=4096)
def render(text: str, size: int, color: Color, style: str) -> pygame.Surface:
    return font(size, style).render(text, True, color)


def text(
    target: pygame.Surface,
    content: str,
    pos: tuple[float, float],
    size: int = 24,
    color: Color = TEXT,
    style: str = "body",
    anchor: str = "topleft",
    shadow: bool = False,
) -> pygame.Rect:
    """Draws a single line. ``anchor`` is any pygame Rect attribute."""
    surface = render(content, size, color, style)
    rect = surface.get_rect(**{anchor: (round(pos[0]), round(pos[1]))})
    if shadow:
        target.blit(render(content, size, (0, 0, 0), style), rect.move(2, 2))
    target.blit(surface, rect)
    return rect


@lru_cache(maxsize=1024)
def wrap(content: str, size: int, width: int, style: str = "body") -> tuple[str, ...]:
    """Breaks text into lines that fit ``width``. Keeps paragraphs."""
    face = font(size, style)
    lines: list[str] = []
    for paragraph in content.split("\n"):
        line = ""
        for word in paragraph.split(" "):
            candidate = f"{line} {word}" if line else word
            if face.size(candidate)[0] <= width or not line:
                line = candidate
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return tuple(lines)


def line_height(size: int, style: str = "body") -> int:
    return round(font(size, style).get_linesize() * 1.06)


def paragraph(
    target: pygame.Surface,
    content: str,
    rect: pygame.Rect,
    size: int = 24,
    color: Color = TEXT,
    style: str = "body",
) -> int:
    """Draws wrapped text and returns the used height."""
    y = rect.y
    step = line_height(size, style)
    for line in wrap(content, size, rect.width, style):
        if line:
            text(target, line, (rect.x, y), size, color, style)
        y += step if line else step // 2
    return y - rect.y


@lru_cache(maxsize=256)
def _panel(
    width: int, height: int, fill: Color, border: Color, alpha: int, cut: int
) -> pygame.Surface:
    scale = 2
    w, h, c = width * scale, height * scale, cut * scale
    surface = pygame.Surface((w, h), pygame.SRCALPHA)
    points = [(c, 1), (w - 2, 1), (w - 2, h - c), (w - c, h - 2), (1, h - 2), (1, c)]
    pygame.draw.polygon(surface, (*fill, alpha), points)
    shine = pygame.Surface((w, h), pygame.SRCALPHA)
    band = max(1, h // 3)
    for y in range(band):
        pygame.draw.line(shine, (255, 255, 255, int(16 * (1 - y / band))), (0, y), (w, y))
    mask = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.polygon(mask, (255, 255, 255, 255), points)
    shine.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    surface.blit(shine, (0, 0))
    pygame.draw.lines(surface, (*border, 255), True, points, 3)
    return pygame.transform.smoothscale(surface, (width, height))


def panel(
    target: pygame.Surface,
    rect: pygame.Rect,
    fill: Color = PANEL,
    border: Color = LINE,
    alpha: int = 232,
    cut: int = 14,
) -> None:
    """Angular panel with two cut corners."""
    if rect.width > 4 and rect.height > 4:
        cut = min(cut, rect.width // 3, rect.height // 3)
        target.blit(_panel(rect.width, rect.height, fill, border, alpha, cut), rect)


def bar(
    target: pygame.Surface,
    rect: pygame.Rect,
    share: float,
    color: Color,
    back: Color = (30, 36, 56),
    border: bool = True,
) -> None:
    pygame.draw.rect(target, back, rect, border_radius=3)
    width = round(rect.width * max(0.0, min(1.0, share)))
    if width > 0:
        pygame.draw.rect(target, color, (rect.x, rect.y, width, rect.height), border_radius=3)
        pygame.draw.rect(
            target,
            mix(color, (255, 255, 255), 0.35),
            (rect.x, rect.y, width, max(1, rect.height // 4)),
            border_radius=3,
        )
    if border:
        pygame.draw.rect(target, mix(color, INK, 0.3), rect, 1, border_radius=3)


def label_icon(
    target: pygame.Surface,
    name: str,
    content: str,
    pos: tuple[int, int],
    size: int = 28,
    color: Color = TEXT,
    tint: Color | None = None,
) -> pygame.Rect:
    """Icon followed by text, vertically centred on ``pos``."""
    picture = icon(name, size, tint or color)
    target.blit(picture, (pos[0], pos[1] - size // 2))
    rect = text(target, content, (pos[0] + size + 7, pos[1]), size, color, "head", "midleft")
    return pygame.Rect(pos[0], pos[1] - size // 2, rect.right - pos[0], size)


@lru_cache(maxsize=8)
def veil(alpha: int) -> pygame.Surface:
    surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    surface.fill((4, 6, 14, alpha))
    return surface
