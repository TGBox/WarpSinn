"""Immediate mode widgets: buttons, sliders, tooltips and input state."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from contextlib import contextmanager

import pygame

from src.ui import theme
from src.ui.assets import Color, icon
from src.ui.audio import Audio


class UI:
    """Collects the input of one frame and draws interactive elements."""

    def __init__(self, audio: Audio) -> None:
        self.audio = audio
        self.surface = pygame.Surface((theme.WIDTH, theme.HEIGHT))
        self.mouse = (0, 0)
        self.clicked = False
        self.right_clicked = False
        self.held = False
        self.keys: list[pygame.event.Event] = []
        self.wheel = 0
        self.enabled = True
        self.time = 0.0
        self._tooltip: tuple[str, Sequence[str], Color] | None = None
        self._hot: set[str] = set()  # nested areas can be hovered at the same time
        self._was_hot: set[str] = set()

    def begin(
        self,
        surface: pygame.Surface,
        events: list[pygame.event.Event],
        mouse: tuple[int, int],
        dt: float,
    ) -> None:
        """Stores the input of this frame."""
        self.surface = surface
        self.mouse = mouse
        self.time += dt
        self.clicked = self.right_clicked = False
        self.wheel = 0
        self.keys = []
        self.enabled = True
        self._tooltip = None
        self._was_hot, self._hot = self._hot, set()
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                self.clicked |= event.button == 1
                self.right_clicked |= event.button == 3
                self.held |= event.button == 1
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.held = False
            elif event.type == pygame.MOUSEWHEEL:
                self.wheel += event.y
            elif event.type == pygame.KEYDOWN:
                self.keys.append(event)

    def pressed(self, *keys: int) -> bool:
        """True when one of the keys went down this frame. The key is consumed."""
        if not self.enabled:
            return False
        for event in self.keys:
            if event.key in keys:
                self.keys.remove(event)
                return True
        return False

    @contextmanager
    def covered_by(self, panel: pygame.Rect | None) -> Iterator[None]:
        """Hides the pointer from everything drawn inside the block while it is over ``panel``.

        Needed for panels on top of an area that reacts to clicks, because whoever is drawn first gets the click.
        """
        if panel is None or not panel.collidepoint(self.mouse):
            yield
            return
        state = self.mouse, self.clicked, self.right_clicked
        self.mouse, self.clicked, self.right_clicked = (-9999, -9999), False, False
        yield
        self.mouse, self.clicked, self.right_clicked = state

    @contextmanager
    def centered(self, target: pygame.Surface) -> Iterator[pygame.Surface]:
        """Yields the middle 1920 pixels of a wide canvas and moves the pointer along."""
        shift = (target.get_width() - theme.BASE_WIDTH) // 2
        if shift <= 0:
            yield target
            return
        surface = self.surface
        part = target.subsurface((shift, 0, theme.BASE_WIDTH, theme.HEIGHT))
        self.surface, self.mouse = part, (self.mouse[0] - shift, self.mouse[1])
        yield part
        self.surface, self.mouse = surface, (self.mouse[0] + shift, self.mouse[1])

    def over(self, rect: pygame.Rect) -> bool:
        return self.enabled and rect.collidepoint(self.mouse)

    def click(self, rect: pygame.Rect) -> bool:
        """Consumes a left click inside the rectangle."""
        if self.clicked and self.over(rect):
            self.clicked = False
            return True
        return False

    def right_click(self, rect: pygame.Rect) -> bool:
        if self.right_clicked and self.over(rect):
            self.right_clicked = False
            return True
        return False

    def hot(self, rect: pygame.Rect, key: str) -> bool:
        """Hover test with a soft tick when a new element is entered."""
        if not self.over(rect):
            return False
        self._hot.add(key)
        if key not in self._was_hot:
            self.audio.play("hover", 0.25)
        return True

    def tooltip(self, title: str, lines: Sequence[str] = (), color: Color = theme.TEXT) -> None:
        self._tooltip = (title, lines, color)

    def button(
        self,
        rect: pygame.Rect,
        label: str,
        *,
        enabled: bool = True,
        color: Color = theme.ACCENT,
        size: int = 26,
        symbol: str = "",
        active: bool = False,
        key: int | None = None,
        sound: str = "click",
        align: str = "center",
        hint: str = "",
    ) -> bool:
        """Draws a button and returns True when it was triggered."""
        surface = self.surface
        hovered = self.hot(rect, f"{label}{rect.topleft}") and enabled
        fill = theme.mix(theme.PANEL_LIGHT, color, 0.42 if hovered else 0.24 if active else 0.0)
        border = color if (hovered or active) else theme.LINE
        ink = theme.TEXT
        if not enabled:
            fill, border, ink = (22, 27, 44), (48, 58, 84), theme.DIM
        theme.panel(surface, rect, fill, border, 240, 10)
        x = rect.centerx
        width = theme.render(label, size, ink, "head").get_width() if label else 0
        if symbol:
            total = size + (10 + width if label else 0)
            left = rect.centerx - total // 2 if align == "center" else rect.x + 18
            surface.blit(
                icon(symbol, size + 2, ink if not enabled else theme.mix(color, theme.TEXT, 0.4)),
                (left, rect.centery - size // 2 - 1),
            )
            if label:
                theme.text(
                    surface, label, (left + size + 10, rect.centery), size, ink, "head", "midleft"
                )
        elif align == "center":
            theme.text(surface, label, (x, rect.centery), size, ink, "head", "center")
        else:
            theme.text(surface, label, (rect.x + 18, rect.centery), size, ink, "head", "midleft")
        if hint and self.over(rect):
            self.tooltip(label or hint, [hint] if label else [])
        fired = self.click(rect) or (key is not None and self.pressed(key))
        if fired:
            self.audio.play(sound if enabled else "error", 0.7)
        return fired and enabled

    def slider(self, rect: pygame.Rect, value: float) -> float:
        """Horizontal slider between 0 and 1."""
        area = rect.inflate(20, 24)
        if self.held and self.over(area):
            value = max(0.0, min(1.0, (self.mouse[0] - rect.x) / rect.width))
        theme.bar(self.surface, rect, value, theme.ACCENT)
        pygame.draw.circle(
            self.surface, theme.TEXT, (int(rect.x + rect.width * value), rect.centery), 12
        )
        return value

    def toggle(self, rect: pygame.Rect, label: str, value: bool) -> bool:
        """Switch with a label on the left."""
        theme.text(self.surface, label, (rect.x, rect.centery), 26, theme.TEXT, "body", "midleft")
        knob = pygame.Rect(rect.right - 70, rect.centery - 17, 70, 34)
        pygame.draw.rect(
            self.surface, theme.GREEN if value else (54, 62, 88), knob, border_radius=17
        )
        pygame.draw.circle(
            self.surface, theme.TEXT, (knob.right - 17 if value else knob.x + 17, knob.centery), 13
        )
        if self.click(rect):
            self.audio.play("click")
            return not value
        return value

    def end(self) -> None:
        """Draws the tooltip on top of everything."""
        if self._tooltip is None:
            return
        title, lines, color = self._tooltip
        width = 420
        rows: list[tuple[str, int, Color, str]] = []
        for part in theme.wrap(title, 24, width, "head"):
            rows.append((part, 24, color, "head"))
        for line in lines:
            tint = theme.MUTED
            if line.startswith("!"):
                line, tint = line[1:], theme.RED
            elif line.startswith("+"):
                line, tint = line[1:], theme.GREEN
            for part in theme.wrap(line, 20, width):
                rows.append((part, 20, tint, "body"))
        total = max(theme.render(r[0], r[1], r[2], r[3]).get_width() for r in rows) + 32
        height = sum(theme.line_height(r[1], r[3]) for r in rows) + 22
        x, y = self.mouse[0] + 22, self.mouse[1] + 20
        if x + total > theme.WIDTH - 8:
            x = self.mouse[0] - total - 14
        y = min(y, theme.HEIGHT - height - 8)
        rect = pygame.Rect(max(8, x), max(8, y), total, height)
        theme.panel(self.surface, rect, theme.INK, theme.mix(color, theme.LINE, 0.5), 246, 8)
        cursor = rect.y + 10
        for content, size, tint, style in rows:
            theme.text(self.surface, content, (rect.x + 16, cursor), size, tint, style)
            cursor += theme.line_height(size, style)


class TextField:
    """Single line text input. ``draw`` returns the text once it is confirmed."""

    LIMIT = 22

    def __init__(self, value: str) -> None:
        self.value = value

    def draw(self, target: pygame.Surface, ui: UI, rect: pygame.Rect) -> str | None:
        done = ui.clicked and not ui.over(rect)
        for event in list(ui.keys):
            ui.keys.remove(event)
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_ESCAPE):
                done = True
            elif event.key == pygame.K_BACKSPACE:
                self.value = self.value[:-1]
            elif event.unicode and event.unicode.isprintable() and len(self.value) < self.LIMIT:
                self.value += event.unicode
        theme.panel(target, rect, theme.INK, theme.ACCENT, 255, 6)
        cursor = "|" if ui.time % 1 < 0.5 else ""
        theme.text(
            target,
            self.value + cursor,
            (rect.x + 12, rect.centery),
            25,
            theme.TEXT,
            "head",
            "midleft",
        )
        return self.value.strip() if done else None
