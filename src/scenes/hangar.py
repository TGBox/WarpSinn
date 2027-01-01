"""Ship selection before a campaign."""

from __future__ import annotations

import random
from typing import TYPE_CHECKING

import pygame

from src.core.event_defs import opt, out
from src.core.run import Run, View
from src.core.ship import Ship
from src.data.gear import AUGMENTS, DRONES
from src.data.sectors import INTRO
from src.data.ships import HANGAR_ORDER, PLAYER_SHIPS
from src.data.weapons import WEAPONS, stats_text
from src.scenes.base import Scene
from src.scenes.play import PlayScene
from src.ui import theme
from src.ui.assets import backdrop, crew_frame, icon, scaled
from src.ui.ship_view import ShipView
from src.ui.widgets import UI, TextField

if TYPE_CHECKING:
    from src.main import Game

DIFFICULTIES = (
    ("Schonfrist", "Mehr Schrott, schwächere Gegner. Der Tod drückt ein Auge zu.", theme.GREEN),
    ("Überlebenskampf", "So ist es gedacht. Die meisten kommen nicht zurück.", theme.YELLOW),
    ("Himmelfahrt", "Wenig Schrott, harte Gegner, kein Mitleid. Testament empfohlen.", theme.RED),
)


class HangarScene(Scene):
    """Choose ship, variant, name and difficulty."""

    def __init__(self, app: Game) -> None:
        super().__init__(app)
        self.index = 0
        self.variant = ""
        self.difficulty = min(1, max(0, app.profile.stats.get("runs", 0)))
        self.names: dict[str, str] = {}
        self.field: TextField | None = None
        self.ship: Ship
        self.view: ShipView
        self._load()
        app.audio.music("menu")

    @property
    def ship_id(self) -> str:
        return HANGAR_ORDER[self.index] + self.variant

    @property
    def available(self) -> bool:
        return self.ship_id in self.app.profile.unlocked

    def _load(self) -> None:
        self.ship = Ship(PLAYER_SHIPS[self.ship_id], "player", random.Random(4))
        self.view = ShipView(self.ship, (1010, 420), 56)
        self.field = None

    def update(self, dt: float) -> None:
        self.view.update(dt)
        for member in self.ship.crew:
            member.anim += dt

    def draw(self, target: pygame.Surface, ui: UI) -> None:
        target.blit(backdrop("blue", theme.WIDTH), (0, 0))
        target.blit(theme.veil(70), (0, 0))
        with ui.centered(target) as middle:
            theme.text(middle, "Hangar", (40, 24), 50, theme.ACCENT, "title")
            self._list(middle, ui)
            self._preview(middle, ui)
            self._details(middle, ui)
            self._footer(middle, ui)

    def _list(self, target: pygame.Surface, ui: UI) -> None:
        profile = self.app.profile
        for i, ship_id in enumerate(HANGAR_ORDER):
            definition = PLAYER_SHIPS[ship_id]
            rect = pygame.Rect(36, 98 + i * 96, 330, 88)
            owned = ship_id in profile.unlocked
            hovered = ui.hot(rect, ship_id)
            color = theme.ACCENT if i == self.index else theme.LINE
            theme.panel(
                target,
                rect,
                theme.mix(
                    theme.PANEL, theme.ACCENT, 0.25 if i == self.index else 0.1 if hovered else 0
                ),
                color,
                240,
                12,
            )
            picture = scaled(f"ships/{definition.sprite}.png", 112, 74)
            if not owned:
                picture = picture.copy()
                picture.fill((26, 30, 48, 255), special_flags=pygame.BLEND_RGBA_MULT)
            target.blit(picture, (rect.x + 8, rect.y + 7))
            lines = theme.wrap(definition.name, 21, 190, "head")[:2]
            for j, line in enumerate(lines):
                theme.text(
                    target,
                    line,
                    (rect.x + 126, rect.y + (44 - 13 * len(lines)) + j * 25),
                    21,
                    theme.TEXT if owned else theme.DIM,
                    "head",
                )
            if not owned:
                target.blit(icon("lock", 24, theme.MUTED), (rect.x + 52, rect.y + 32))
                if hovered:
                    ui.tooltip(definition.name, ["Noch gesperrt. " + profile.unlock_hint(ship_id)])
            if ui.click(rect):
                ui.audio.play("click")
                self.index, self.variant = i, ""
                self._load()
        step = 1 if ui.pressed(pygame.K_DOWN) else -1 if ui.pressed(pygame.K_UP) else 0
        if step:
            self.index, self.variant = (self.index + step) % len(HANGAR_ORDER), ""
            self._load()

    def _preview(self, target: pygame.Surface, ui: UI) -> None:
        definition = self.ship.definition
        if self.available:
            self.view.draw_shields(target)
        self.view.draw_hull(target)
        everything = {r.id for r in self.ship.layout.rooms}
        self.view.draw_interior(target, everything if self.available else set())
        if self.available:
            self.view.draw_crew(target, everything, [])
            room = self.view.room_at(ui.mouse)
            if room and room.system and room.system in self.ship.systems:
                system = self.ship.systems[room.system]
                ui.tooltip(
                    f"{system.definition.name} (Stufe {system.level})", [system.definition.desc]
                )
        name = self.names.get(self.ship_id, definition.name)
        if self.field:
            result = self.field.draw(target, ui, pygame.Rect(720, 36, 580, 54))
            if result is not None:
                self.names[self.ship_id] = result or definition.name
                self.field = None
        else:
            rect = theme.text(target, name, (1010, 62), 46, theme.TEXT, "title", "center", True)
            if self.available:
                if ui.over(rect):
                    ui.tooltip(
                        "Umbenennen",
                        ["Klicken für einen neuen Namen. Er kommt später auf die Gedenktafel."],
                    )
                if ui.click(rect):
                    self.field = TextField(name)
        theme.text(
            target, definition.tagline, (1010, 108), 23, theme.ACCENT, "body", "center", True
        )
        for i, (suffix, label) in enumerate((("", "Modell A"), ("_b", "Modell B"))):
            owned = HANGAR_ORDER[self.index] + suffix in self.app.profile.unlocked
            if ui.button(
                pygame.Rect(836 + i * 178, 724, 168, 44),
                label,
                active=self.variant == suffix,
                size=22,
                symbol="" if owned else "lock",
                hint=""
                if owned
                else self.app.profile.unlock_hint(HANGAR_ORDER[self.index] + suffix),
            ):
                self.variant = suffix
                self._load()
        if not self.available:
            rect = pygame.Rect(700, 780, 620, 78)
            theme.panel(target, rect, theme.INK, theme.YELLOW, 245, 12)
            target.blit(icon("lock", 34, theme.YELLOW), (rect.x + 18, rect.y + 22))
            for i, line in enumerate(
                theme.wrap("Freischalten: " + self.app.profile.unlock_hint(self.ship_id), 21, 540)[
                    :2
                ]
            ):
                theme.text(target, line, (rect.x + 66, rect.y + 13 + i * 26), 21)
        else:
            lines = theme.wrap(definition.desc, 22, 860)[:3]
            rect = pygame.Rect(566, 776, 888, 24 + 28 * len(lines))
            theme.panel(target, rect, theme.INK, theme.LINE, 200, 12)
            y = 786
            for line in lines:
                theme.text(target, line, (1010, y), 22, theme.TEXT, "body", "midtop")
                y += 28

    def _details(self, target: pygame.Surface, ui: UI) -> None:
        definition = self.ship.definition
        rect = pygame.Rect(1500, 98, 384, 760)
        theme.panel(target, rect, theme.PANEL, theme.LINE, 235, 18)
        x, y = rect.x + 22, rect.y + 16
        theme.label_icon(target, "hull", str(definition.hull), (x, y + 16), 26)
        theme.label_icon(
            target, "battery", str(definition.reactor), (x + 88, y + 16), 26, theme.TEXT
        )
        theme.label_icon(target, "missiles", str(definition.missiles), (x + 176, y + 16), 26)
        theme.label_icon(target, "drone_parts", str(definition.drone_parts), (x + 264, y + 16), 26)
        y += 48
        sections = (
            (
                "WAFFEN",
                [
                    (WEAPONS[w].name, [WEAPONS[w].desc, *("+" + s for s in stats_text(WEAPONS[w]))])
                    for w in definition.weapons
                ],
            ),
            ("DROHNEN", [(DRONES[d].name, [DRONES[d].desc]) for d in definition.drones]),
            (
                "ERWEITERUNGEN",
                [(AUGMENTS[a].name, [AUGMENTS[a].desc]) for a in definition.augments],
            ),
        )
        for title, items in sections:
            if not items:
                continue
            theme.text(target, title, (x, y), 18, theme.MUTED, "title")
            y += 26
            for name, lines in items:
                area = theme.text(target, name, (x + 8, y), 22, theme.TEXT, "bold")
                if ui.over(area.inflate(30, 6)):
                    ui.tooltip(name, lines)
                y += 29
            y += 8
        theme.text(target, "BESATZUNG", (x, y), 18, theme.MUTED, "title")
        y += 24
        for i, member in enumerate(self.ship.crew):
            area = pygame.Rect(x + (i % 6) * 56, y + (i // 6) * 60, 54, 58)
            target.blit(crew_frame(member.look, 0, 54), area)
            if ui.over(area):
                species = member.species
                ui.tooltip(species.name, [species.desc, *("+" + p for p in species.perks)])
        y += 60 * ((len(definition.crew) + 5) // 6) + 8
        theme.text(target, "SYSTEME", (x, y), 18, theme.MUTED, "title")
        y += 28
        for i, system in enumerate(self.ship.systems.values()):
            area = pygame.Rect(x + (i % 5) * 68, y + (i // 5) * 42, 64, 38)
            theme.label_icon(
                target,
                system.id,
                str(system.level),
                (area.x, area.centery),
                26,
                theme.TEXT,
                theme.CYAN,
            )
            if ui.over(area):
                ui.tooltip(system.definition.name, [system.definition.desc])

    def _footer(self, target: pygame.Surface, ui: UI) -> None:
        for i, (label, hint, color) in enumerate(DIFFICULTIES):
            if ui.button(
                pygame.Rect(690 + i * 218, 890, 208, 52),
                label,
                active=self.difficulty == i,
                size=22,
                color=color,
            ):
                self.difficulty = i
            if self.difficulty == i:
                theme.text(target, hint, (1010, 966), 21, theme.MUTED, "body", "center")
        if ui.button(
            pygame.Rect(36, 978, 220, 60),
            "Zurück",
            size=26,
            key=None if self.field else pygame.K_ESCAPE,
        ):
            self.app.to_menu()
            return
        ready = self.available and self.field is None
        label = "Abflug!" if self.available else "Gesperrt"
        warn = self.app.profile.has_run and self.available
        if ui.button(
            pygame.Rect(1500, 884, 384, 84),
            label,
            symbol="jump",
            size=38,
            active=True,
            color=theme.GREEN,
            enabled=ready,
        ):
            run = Run(self.ship_id, self.difficulty)
            run.ship.name = self.names.get(self.ship_id, run.ship.name)
            run.view = View(
                INTRO, [opt("Leinen los!", out(""))], "Die letzte Reise beginnt", "human"
            )
            self.app.switch(PlayScene(self.app, run))
        if warn:
            theme.text(
                target,
                "Ersetzt die laufende Reise",
                (1692, 990),
                20,
                theme.ACCENT,
                "body",
                "center",
            )
