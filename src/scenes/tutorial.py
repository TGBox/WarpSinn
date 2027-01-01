"""Contextual introduction during the first campaign."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING

import pygame

from src.ui import theme
from src.ui.widgets import UI

if TYPE_CHECKING:
    from src.scenes.play import PlayScene


@dataclass(frozen=True)
class Step:
    """One hint. Without ``done`` the player confirms it with a button."""

    title: str
    text: str
    spot: pygame.Rect | None = None
    done: Callable[[PlayScene], bool] | None = None


CALM = (
    Step(
        "Willkommen an Bord!",
        (
            "Das ist dein Schiff. Die letzte Crew hat es kaum benutzt. Ich bin der Bordcomputer und "
            "erkläre dir kurz, wie man hier überlebt. Oder wenigstens länger als sie."
        ),
    ),
    Step(
        "Deine Besatzung",
        "Klicke jemanden an, im Schiff oder in dieser Liste. Merk dir die Namen nicht zu genau.",
        pygame.Rect(6, 100, 214, 220),
        lambda s: bool(s.selected),
    ),
    Step(
        "Bewegung",
        "Klicke jetzt mit rechts auf einen Raum. »Posten« (Enter) schickt später alle zurück an ihre Konsolen.",
        None,
        lambda s: any(c.action == "walk" for c in s.run.ship.crew),
    ),
    Step(
        "Energie",
        "Hier verteilst du den Strom: Linksklick auf ein System gibt Energie, Rechtsklick nimmt sie weg. Grün ist an, dunkel ist aus.",
        pygame.Rect(6, 804, 772, 272),
    ),
    Step(
        "Aufrüsten",
        (
            "Mit Schrott verbesserst du unter »Schiff« (Tab) deine Systeme. Schilde und Triebwerke "
            "zuerst, Grabschmuck zuletzt."
        ),
        pygame.Rect(1176, 4, 150, 54),
    ),
    Step(
        "Los geht's",
        (
            "Öffne die Karte mit »Sprung« und klicke auf einen verbundenen Punkt. Hinter dir kommt "
            "die ZOB und macht das Licht aus."
        ),
        pygame.Rect(918, 4, 254, 82),
        lambda s: s.run.tally.jumps > 0,
    ),
)
FIGHT = (
    Step(
        "Kampf!",
        (
            "Das Spiel ist angehalten. Mit der Leertaste geht es weiter, und du darfst jederzeit "
            "wieder pausieren. Tote dürfen das nicht mehr."
        ),
    ),
    Step(
        "Waffen",
        "Klicke eine Waffe an und dann einen Raum des Gegners. Das Ziel bleibt, bis du es änderst. Beliebt: Schilde und Waffen.",
        pygame.Rect(784, 876, 660, 200),
        lambda s: any(s.run.battle.has_target(w) for w in s.run.ship.weapons),
    ),
    Step(
        "Feuer frei",
        "Drücke die Leertaste. Geladene Waffen feuern von allein. Ohne »Dauerfeuer« (V) warten sie, bis du mit »Feuer!« (F) alle zugleich abschießt.",
        None,
        lambda s: not s.paused,
    ),
)


class Tutorial:
    """Shows one step after the other. Fight hints appear with the first enemy."""

    def __init__(self, scene: PlayScene) -> None:
        self.scene = scene
        profile = scene.app.profile
        active = (
            profile.settings["hints"] and not profile.tutorial_done and scene.run.tally.jumps == 0
        )
        self.calm = list(CALM) if active else []
        self.fight = list(FIGHT) if active else []
        self._time = 0.0

    @property
    def steps(self) -> list[Step]:
        return self.fight if self.scene.run.in_fight else self.calm

    @property
    def rect(self) -> pygame.Rect | None:
        """Area of the visible hint."""
        if not self.steps:
            return None
        step = self.steps[0]
        fighting = self.scene.run.in_fight
        width = 560 if fighting else 600
        lines = theme.wrap(step.text, 22, width - 48)
        height = 64 + len(lines) * theme.line_height(22) + (62 if step.done is None else 14)
        if fighting:
            return pygame.Rect(238, 796 - height, width, height)
        return pygame.Rect(theme.WIDTH - width - 30, 300, width, height)

    def update(self, dt: float) -> None:
        self._time += dt
        steps = self.steps
        if steps and steps[0].done and self._time > 0.6 and steps[0].done(self.scene):
            self._next()

    def _next(self) -> None:
        self.steps.pop(0)
        self._time = 0.0
        self.scene.app.audio.play("pling", 0.5)
        if not self.fight:
            self.calm = []
            self.scene.app.profile.tutorial_done = True
            self.scene.app.profile.save()

    def draw(self, target: pygame.Surface, ui: UI) -> None:
        rect = self.rect
        if rect is None:
            return
        step = self.steps[0]
        if step.spot:
            pulse = 0.5 + 0.5 * abs((ui.time * 1.6) % 2 - 1)
            pygame.draw.rect(
                target, theme.mix(theme.ACCENT, theme.TEXT, pulse), step.spot, 4, border_radius=8
            )
        theme.panel(target, rect, (34, 26, 20), theme.ACCENT, 250, 16)
        theme.text(target, step.title, (rect.x + 24, rect.y + 14), 28, theme.ACCENT, "title")
        theme.paragraph(
            target,
            step.text,
            pygame.Rect(rect.x + 24, rect.y + 54, rect.width - 48, rect.height),
            22,
        )
        skip = pygame.Rect(rect.right - 150, rect.y + 12, 138, 32)
        if ui.button(skip, "Überspringen", size=17):
            self.calm, self.fight = [], []
            self.scene.app.profile.tutorial_done = True
            self.scene.app.profile.save()
            return
        if step.done is None and ui.button(
            pygame.Rect(rect.x + 24, rect.bottom - 60, 180, 46), "Verstanden", size=23, active=True
        ):
            self._next()
