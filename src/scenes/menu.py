"""Title screen."""

from __future__ import annotations

import math
import random
from typing import TYPE_CHECKING

import pygame

from src import __version__
from src.core.ship import Ship
from src.data.awards import AWARDS
from src.data.ships import PLAYER_SHIPS
from src.scenes.base import Scene
from src.scenes.hangar import HangarScene
from src.scenes.panels import FRAME, Handbook, close_button, draw_settings, frame
from src.scenes.play import PlayScene
from src.ui import theme
from src.ui.assets import add_glow, backdrop
from src.ui.ship_view import ShipView
from src.ui.widgets import UI

if TYPE_CHECKING:
    from src.main import Game

SPLASHES = (
    "Im Weltraum hört dich niemand fluchen",
    "Jetzt mit 40 % mehr Vakuum",
    "Enthält Spuren der letzten Crew",
    "Bitte nicht in den Reaktor weinen",
    "Garantiert ohne Rettungskapseln",
    "Von Leerlingen empfohlen: »...«",
    "Billionen Leben, ein Tippfehler",
    "Türen auf eigene Gefahr öffnen",
    "Die Galaxis schließt in wenigen Minuten",
    "Luft ist ein Luxusgut",
    "Mehr Schrott als Hoffnung",
    "Der Letzte macht den Stern aus",
    "Sterben ist hier Mannschaftssport",
    "Schwerkraft gegen Aufpreis",
)
DIFFICULTIES = ("Schonfrist", "Überlebenskampf", "Himmelfahrt")


class MenuScene(Scene):
    """Entry point with campaign, settings, handbook and high scores."""

    def __init__(self, app: Game) -> None:
        super().__init__(app)
        self.splash = random.choice(SPLASHES)
        self.ship = PLAYER_SHIPS[random.choice(sorted(app.profile.unlocked))]
        ship = Ship(self.ship, "player", random.Random(4))
        self.view = ShipView(ship, (1330, 560), 56)
        self.page = ""
        self.handbook = Handbook()
        self.time = 0.0
        self.notice = ""
        app.audio.music("menu")

    def update(self, dt: float) -> None:
        self.time += dt
        self.view.update(dt)
        for member in self.view.ship.crew:
            member.anim += dt

    def draw(self, target: pygame.Surface, ui: UI) -> None:
        target.blit(backdrop("menu", theme.WIDTH), (0, 0))
        self._stars(target)
        self._ship(target)
        ui.enabled = not self.page
        self._title(target)
        self._buttons(target, ui)
        ui.enabled = True
        if self.page:
            target.blit(theme.veil(150), (0, 0))
            with ui.centered(target) as middle:
                if self.page == "settings":
                    closed = draw_settings(self.app, middle, ui)
                elif self.page == "help":
                    closed = self.handbook.draw(middle, ui)
                elif self.page == "awards":
                    closed = self._awards(middle, ui)
                else:
                    closed = self._scores(middle, ui)
            if closed:
                self.page = ""

    def _stars(self, target: pygame.Surface) -> None:
        rng = random.Random(3)
        for _ in range(90):
            speed = rng.uniform(12, 120)
            x = theme.WIDTH - (rng.uniform(0, theme.WIDTH) + self.time * speed) % theme.WIDTH
            y = rng.uniform(0, theme.HEIGHT)
            shade = int(70 + speed)
            pygame.draw.line(
                target, (shade, shade, min(255, shade + 40)), (x, y), (x + speed / 9, y), 2
            )

    def _ship(self, target: pygame.Surface) -> None:
        x = theme.WIDTH - 590 + 24 * math.sin(self.time * 0.5)
        y = 560 + 18 * math.sin(self.time * 0.9)
        for i in range(8):
            flicker = 1 + 0.2 * math.sin(self.time * 30 + i)
            add_glow(
                target,
                (x - 370 - i * 24, y),
                (62 - i * 6) * flicker,
                theme.mix((70, 150, 220), (30, 30, 120), i / 8),
            )
        self.view.offset = (x - self.view.center[0], y - self.view.center[1])
        self.view.draw_hull(target)
        self.view.draw_interior(target, {room.id for room in self.view.ship.layout.rooms})
        self.view.draw_crew(target, {room.id for room in self.view.ship.layout.rooms}, [])

    def _title(self, target: pygame.Surface) -> None:
        theme.text(target, "WARPSINN", (124, 104), 150, (20, 12, 8), "title")
        theme.text(target, "WARPSINN", (118, 96), 150, theme.ACCENT, "title")
        splash = theme.render(self.splash, 30, theme.YELLOW, "head")
        scale = 1 + 0.025 * math.sin(self.time * 4)
        splash = pygame.transform.rotozoom(splash, 3, scale)
        target.blit(splash, splash.get_rect(midleft=(130, 296)))

    def _buttons(self, target: pygame.Surface, ui: UI) -> None:
        profile = self.app.profile
        entries = [
            ("Neue Reise", "new"),
            ("Bestenliste", "scores"),
            ("Auszeichnungen", "awards"),
            ("Handbuch", "help"),
            ("Einstellungen", "settings"),
            ("Beenden", "quit"),
        ]
        if profile.has_run:
            entries.insert(0, ("Weiterspielen", "continue"))
        for i, (label, action) in enumerate(entries):
            if ui.button(
                pygame.Rect(126, 380 + i * 78, 420, 64), label, size=31, active=i == 0, align="left"
            ):
                self._act(action)
        if self.notice:
            theme.text(target, self.notice, (126, 940), 23, theme.RED, "head")
        theme.text(target, f"Version {__version__}  ·  F11 Vollbild", (126, 1026), 20, theme.DIM)
        theme.text(
            target,
            f"Heute am Steg: {self.ship.name}",
            (theme.WIDTH - 126, 1026),
            20,
            theme.DIM,
            "body",
            "topright",
        )

    def _act(self, action: str) -> None:
        if action == "continue":
            run = self.app.profile.load_run()
            if run is None:
                self.app.profile.delete_run()
                self.notice = "Der Spielstand ist unleserlich. Es klebt Blut daran."
                return
            self.app.switch(PlayScene(self.app, run))
        elif action == "new":
            self.app.switch(HangarScene(self.app))
        elif action == "quit":
            self.app.running = False
        else:
            self.page = action

    def _awards(self, target: pygame.Surface, ui: UI) -> bool:
        owned = self.app.profile.awards
        frame(target, "Auszeichnungen")
        theme.text(
            target,
            f"{len(owned & AWARDS.keys())} von {len(AWARDS)}",
            (FRAME.right - 110, FRAME.y + 36),
            28,
            theme.YELLOW,
            "head",
            "topright",
        )
        for i, award in enumerate(AWARDS.values()):
            column, row = divmod(i, 9)
            card = pygame.Rect(FRAME.x + 40 + column * 376, FRAME.y + 98 + row * 82, 366, 76)
            done = award.id in owned
            theme.panel(target, card, theme.INK, theme.YELLOW if done else theme.DIM, 255, 10)
            color = theme.YELLOW if done else theme.MUTED
            theme.text(target, award.name, (card.x + 16, card.y + 6), 21, color, "bold")
            detail = theme.TEXT if done else theme.MUTED
            for j, line in enumerate(theme.wrap(award.goal, 17, card.width - 30)[:2]):
                theme.text(target, line, (card.x + 16, card.y + 32 + j * 19), 17, detail)
            if ui.over(card):
                ui.tooltip(award.name, [award.quip if done else "Noch offen. " + award.goal])
        return close_button(ui)

    def _scores(self, target: pygame.Surface, ui: UI) -> bool:
        profile = self.app.profile
        frame(target, "Bestenliste")
        y = FRAME.y + 120
        if not profile.scores:
            theme.text(
                target,
                "Noch leer. Bisher ist niemand zurückgekommen, um sich einzutragen.",
                (FRAME.x + 50, y),
                26,
                theme.MUTED,
            )
        for i, entry in enumerate(profile.scores):
            color = theme.YELLOW if i == 0 else theme.TEXT
            theme.text(target, f"{i + 1}.", (FRAME.x + 50, y), 26, theme.ACCENT, "title")
            theme.text(
                target, str(entry["score"]), (FRAME.x + 210, y), 26, color, "head", "topright"
            )
            theme.text(target, entry["ship"], (FRAME.x + 250, y), 25, color, "bold")
            theme.text(
                target, DIFFICULTIES[entry["difficulty"]], (FRAME.x + 700, y), 23, theme.MUTED
            )
            theme.text(
                target,
                "Sieg!" if entry["victory"] else f"Sektor {entry['sector']}",
                (FRAME.right - 60, y),
                25,
                theme.GREEN if entry["victory"] else theme.MUTED,
                "head",
                "topright",
            )
            y += 52
        stats = profile.stats
        text = f"Reisen: {stats.get('runs', 0)}   Siege: {stats.get('wins', 0)}   Zerlegte Schiffe: {stats.get('ships_destroyed', 0)}   Sprünge: {stats.get('jumps', 0)}"
        theme.text(target, text, (FRAME.x + 50, FRAME.bottom - 64), 23, theme.MUTED, "head")
        return close_button(ui)
