"""In-game menu."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from src.scenes.panels import Handbook, draw_settings
from src.ui import theme
from src.ui.widgets import UI

if TYPE_CHECKING:
    from src.scenes.play import PlayScene


class PauseWindow:
    """Continue, settings, handbook, save or give up."""

    def __init__(self, scene: PlayScene) -> None:
        self.scene = scene
        self.page = ""
        self.handbook = Handbook()
        self.sure = False

    def draw(self, target: pygame.Surface, ui: UI) -> None:
        app = self.scene.app
        if self.page:
            closed = (
                draw_settings(app, target, ui)
                if self.page == "settings"
                else self.handbook.draw(target, ui)
            )
            if closed:
                self.page = ""
            return
        rect = pygame.Rect(690, 240, 540, 560)
        theme.panel(target, rect, theme.INK, theme.ACCENT, 250, 24)
        theme.text(
            target,
            "Kurze Unterbrechung",
            (rect.centerx, rect.y + 46),
            36,
            theme.TEXT,
            "title",
            "center",
        )
        fighting = self.scene.run.in_fight
        entries = (
            ("Weiterspielen", "play"),
            ("Einstellungen", "settings"),
            ("Handbuch", "help"),
            ("Speichern und Hauptmenü", "menu"),
            ("Wirklich aufgeben?" if self.sure else "Reise aufgeben", "quit"),
        )
        for i, (label, action) in enumerate(entries):
            color = theme.RED if action == "quit" else theme.ACCENT
            if ui.button(
                pygame.Rect(rect.x + 60, rect.y + 100 + i * 76, 420, 60),
                label,
                size=27,
                color=color,
                active=action == "quit" and self.sure,
            ):
                self._run(action)
        if fighting:
            theme.text(
                target,
                "Im Kampf gilt der Speicherstand vor dem letzten Sprung.",
                (rect.centerx, rect.bottom - 40),
                19,
                theme.MUTED,
                "body",
                "center",
            )

    def _run(self, action: str) -> None:
        scene = self.scene
        if action == "play":
            scene.window = None
        elif action in ("settings", "help"):
            self.page = action
        elif action == "menu":
            scene.app.to_menu()
        elif self.sure:
            scene.window = None
            scene.run.give_up()
        else:
            self.sure = True
