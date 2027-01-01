"""Dialogue window for events, rewards and offers."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from src.core.event_defs import Choice
from src.data.lexicon import SPECIES_LORE, TERMS, terms_in
from src.ui import theme
from src.ui.assets import scaled
from src.ui.widgets import UI

if TYPE_CHECKING:
    from src.core.run import View
    from src.scenes.play import PlayScene

WIDTH = 940
NOTE = 20  # text size of explanations
COSTS = {"scrap": "Schrott", "fuel": "Treibstoff", "missiles": "Raketen", "parts": "Drohnenteile"}


class EventWindow:
    """Shows ``run.view`` and forwards the chosen answer."""

    def __init__(self, scene: PlayScene) -> None:
        self.scene = scene
        self._view: object = None
        self._age = 0.0

    def label(self, choice: Choice) -> str:
        """Text of an answer including its requirement."""
        run = self.scene.run
        text = choice.text
        if run.is_special(choice):
            tag = run.requirement_label(choice)
            return f"[{tag}] {text}" if tag else text
        kind, _, amount = choice.req.partition(":")
        if kind in COSTS and "(" not in text and amount not in text.split():
            text += f" ({amount} {COSTS[kind]})"
        return text

    def draw(self, target: pygame.Surface, ui: UI) -> None:
        run = self.scene.run
        view = run.view
        if view is None:
            return
        if view is not self._view:
            self._view, self._age = view, ui.time
        newcomer = view.newcomer
        face = newcomer.look if newcomer else view.portrait
        portrait = 196 if face else 0
        text_width = WIDTH - 64 - (portrait + 24 if portrait else 0)
        lines = theme.wrap(view.text, 25, text_width) if view.text else ()
        step = theme.line_height(25)
        body = sum(step if line else step // 2 for line in lines)
        notes = self._notes(view, text_width - 30)
        note_step = theme.line_height(NOTE)
        mentioned = " ".join([view.text, view.context, *(c.text for c in view.choices)])
        terms = [] if newcomer else terms_in(mentioned)
        terms = [t for t in terms if TERMS[t][2] != view.context]
        extra = (len(notes) * note_step + 26 if notes else 0) + (40 if terms else 0)
        labels = [theme.wrap(self.label(c), 23, WIDTH - 130, "bold") for c in view.choices]
        rows = [len(label) * 28 + 20 for label in labels]
        head = 58 if view.title else 18
        result_height = 38 * len(view.results) + (12 if view.results else 0)
        height = (
            head
            + max(body + 14 + extra + result_height, portrait + 14 if portrait else 0)
            + sum(r + 8 for r in rows)
            + 34
        )
        rect = pygame.Rect(
            (theme.WIDTH - WIDTH) // 2, max(60, (theme.HEIGHT - height) // 2 - 40), WIDTH, height
        )
        theme.panel(target, rect, theme.INK, theme.ACCENT, 246, 20)
        if view.title:
            theme.text(target, view.title, (rect.x + 32, rect.y + 16), 31, theme.ACCENT, "title")
        x, y = rect.x + 32, rect.y + head
        if portrait:
            frame = pygame.Rect(x, y + 4, portrait, portrait)
            theme.panel(target, frame, theme.PANEL_LIGHT, theme.LINE, 255, 12)
            target.blit(
                scaled(f"crew/{face}_portrait.png", portrait - 12, portrait - 12),
                (x + 6, y + 10),
            )
            x += portrait + 24
        cursor = y
        for line in lines:
            theme.text(target, line, (x, cursor), 25)
            cursor += step if line else step // 2
        cursor = self._explain(target, ui, (x, cursor, text_width), notes, terms)
        cursor += 10 if view.results else 0
        for result in view.results:
            bad = result.startswith("-") or any(
                w in result
                for w in (
                    "beschädigt",
                    "verletzt",
                    "nicht mehr dabei",
                    "Feuer",
                    "bruch!",
                    "Eindringlinge",
                    "holt auf",
                )
            )
            chip = theme.render(result, 23, theme.RED if bad else theme.GREEN, "head")
            theme.panel(
                target,
                pygame.Rect(x, cursor, chip.get_width() + 28, 34),
                theme.PANEL,
                theme.RED if bad else theme.GREEN,
                240,
                8,
            )
            target.blit(chip, (x + 14, cursor + 17 - chip.get_height() // 2))
            cursor += 38
        cursor = rect.bottom - 18 - sum(r + 8 for r in rows)
        ready = ui.time - self._age > 0.25  # protects against accidental double clicks
        for i, (choice, wrapped, row) in enumerate(zip(view.choices, labels, rows, strict=True)):
            area = pygame.Rect(rect.x + 24, cursor, WIDTH - 48, row)
            allowed = run.meets(choice.req)
            special = run.is_special(choice)
            hovered = ui.hot(area, f"choice{i}") and allowed
            color = theme.BLUE_OPTION if special else theme.TEXT
            theme.panel(
                target,
                area,
                theme.mix(theme.PANEL, theme.ACCENT, 0.3 if hovered else 0.0),
                theme.ACCENT if hovered else theme.BLUE_OPTION if special else theme.LINE,
                240,
                8,
            )
            theme.text(
                target,
                f"{i + 1}.",
                (area.x + 16, area.y + 9),
                24,
                theme.ACCENT if allowed else theme.DIM,
                "title",
            )
            for j, line in enumerate(wrapped):
                theme.text(
                    target,
                    line,
                    (area.x + 54, area.y + 9 + j * 28),
                    23,
                    color if allowed else theme.DIM,
                    "bold",
                )
            cursor += row + 8
            chosen = ui.click(area) or ui.pressed(pygame.K_1 + i, pygame.K_KP1 + i)
            if i == 0 and len(view.choices) == 1:
                chosen = ui.pressed(pygame.K_SPACE, pygame.K_RETURN) or chosen
            if chosen and ready:
                self._choose(i, choice, allowed, ui)
                return

    @staticmethod
    def _notes(view: View, width: int) -> list[tuple[str, tuple[int, int, int], str]]:
        """Explanation lines as (text, color, style): the situation or the new crew member."""
        lines = [(line, theme.MUTED, "body") for line in theme.wrap(view.context, NOTE, width)]
        lines = lines if view.context else []
        member = view.newcomer
        if member:
            title = f"{member.name}, {member.species.name}"
            lines.append((title, theme.ACCENT, "head"))
            lore = theme.wrap(SPECIES_LORE[member.species_id], NOTE, width)
            lines += [(line, theme.MUTED, "body") for line in lore]
            lines += [("+ " + perk, theme.GREEN, "body") for perk in member.species.perks]
        return lines

    @staticmethod
    def _explain(
        target: pygame.Surface,
        ui: UI,
        area: tuple[int, int, int],
        notes: list[tuple[str, tuple[int, int, int], str]],
        terms: list[str],
    ) -> int:
        """Draws the explanation with its glossary and returns the next free line."""
        x, y, width = area
        if notes:
            step = theme.line_height(NOTE)
            box = pygame.Rect(x, y + 10, width, len(notes) * step + 12)
            pygame.draw.rect(target, theme.PANEL, box, border_radius=6)
            pygame.draw.rect(target, theme.CYAN, (x, box.y, 4, box.h), border_radius=2)
            for i, (line, color, style) in enumerate(notes):
                theme.text(target, line, (x + 18, box.y + 6 + i * step), NOTE, color, style)
            y = box.bottom + 4
        if terms:
            left = x + theme.text(target, "Nachschlagen:", (x, y + 8), 18, theme.DIM).width + 12
            for key in terms:
                title, _, lore = TERMS[key]
                chip = theme.render(title, 18, theme.CYAN, "head")
                rect = pygame.Rect(left, y + 6, chip.get_width() + 20, 28)
                hovered = ui.over(rect)
                theme.panel(
                    target, rect, theme.PANEL, theme.CYAN if hovered else theme.LINE, 240, 6
                )
                target.blit(chip, (rect.x + 10, rect.centery - chip.get_height() // 2))
                if hovered:
                    ui.tooltip(title, [lore], theme.CYAN)
                left = rect.right + 8
            y += 40
        return y

    def _choose(self, index: int, choice: Choice, allowed: bool, ui: UI) -> None:
        if not allowed:
            ui.audio.play("error", 0.6)
            return
        run = self.scene.run
        before = run.ship.res.scrap
        ui.audio.play("event", 0.6)
        run.choose(index)
        if run.ship.res.scrap > before:
            ui.audio.play("buy", 0.6)
        if any(o.effects.get("store") for o in choice.outcomes) and run.shop:
            self.scene.open("shop")
