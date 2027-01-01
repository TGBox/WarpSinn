"""Victory or defeat with statistics, score and unlocked ships."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from src.core.run import Run
from src.data.awards import AWARDS
from src.data.sectors import FINAL_SECTOR
from src.data.ships import HANGAR_ORDER, PLAYER_SHIPS
from src.scenes.base import Scene
from src.ui import theme
from src.ui.assets import backdrop, scaled
from src.ui.effects import Effects
from src.ui.widgets import UI

if TYPE_CHECKING:
    from src.main import Game


class ResultScene(Scene):
    """Last page of a campaign."""

    def __init__(self, app: Game, run: Run) -> None:
        super().__init__(app)
        self.run = run
        self.won = run.over == "victory"
        app.profile.finish_run(run)
        self.best = 0 < run.score >= app.profile.scores[0]["score"]
        self.goals = self._next_goals()
        self.effects = Effects()
        self.time = 0.0
        app.audio.play("victory" if self.won else "defeat")
        app.audio.music("menu")

    def _next_goals(self) -> list[tuple[str, str]]:
        """A few open goals as a reason to try again."""
        profile = self.app.profile
        ships = [s for s in HANGAR_ORDER if s not in profile.unlocked]
        goals = [(PLAYER_SHIPS[s].name, PLAYER_SHIPS[s].unlock) for s in ships[:2]]
        awards = [a for a in AWARDS.values() if a.id not in profile.awards]
        return goals + [(a.name, a.goal) for a in awards[: 4 - len(goals)]]

    def update(self, dt: float) -> None:
        self.time += dt
        self.effects.update(dt)
        if self.won and self.effects.rng.random() < dt * 4:
            self.effects.confetti(
                (
                    self.effects.rng.uniform(100, theme.WIDTH - 100),
                    self.effects.rng.uniform(60, 400),
                ),
                16,
            )

    def draw(self, target: pygame.Surface, ui: UI) -> None:
        target.blit(backdrop("amber" if self.won else "red", theme.WIDTH), (0, 0))
        target.blit(theme.veil(120), (0, 0))
        self.effects.draw(target)
        with ui.centered(target) as middle:
            self._summary(middle, ui)

    def _summary(self, target: pygame.Surface, ui: UI) -> None:
        run, tally = self.run, self.run.tally
        rect = pygame.Rect(330, 40, 1260, 1000)
        theme.panel(target, rect, theme.INK, theme.YELLOW if self.won else theme.RED, 240, 30)
        title = "ÜBERLEBT!" if self.won else "Ende der Reise"
        theme.text(
            target,
            title,
            (rect.centerx, rect.y + 70),
            72 if self.won else 58,
            theme.YELLOW if self.won else theme.RED,
            "title",
            "center",
        )
        y = rect.y + 140
        y += (
            theme.paragraph(
                target, run.epilogue, pygame.Rect(rect.x + 90, y, rect.width - 180, 300), 25
            )
            + 24
        )
        shown = round(run.score * min(1.0, self.time / 1.4))
        theme.text(target, f"{shown} Punkte", (rect.x + 90, y), 46, theme.ACCENT, "title")
        if self.best and self.time > 1.4:
            theme.text(
                target,
                "Neuer Rekord! Er wird auf den Grabstein graviert.",
                (rect.x + 480, y + 14),
                24,
                theme.YELLOW,
                "head",
            )
        y += 78
        rows = (
            ("Schiff", run.ship.name),
            ("Sektor", f"{run.sector_index} von {FINAL_SECTOR}"),
            ("Sprünge", tally.jumps),
            ("Zerstörte Schiffe", tally.ships_destroyed),
            ("Gesammelter Schrott", tally.scrap_total),
            ("Begegnungen", tally.events),
            ("Verlorene Crew", tally.crew_lost),
            ("Fluchten", tally.escapes),
        )
        for i, (label, value) in enumerate(rows):
            column, row = divmod(i, 4)
            x = rect.x + 90 + column * 560
            theme.text(target, label, (x, y + row * 38), 23, theme.MUTED)
            theme.text(
                target, str(value), (x + 500, y + row * 38), 23, theme.TEXT, "head", "topright"
            )
        y += 178
        if run.unlocked:
            theme.text(
                target, "In dieser Reise verdient:", (rect.x + 90, y), 22, theme.MUTED, "head"
            )
            for i, ship_id in enumerate(run.unlocked[:6]):
                ship = PLAYER_SHIPS[ship_id]
                x = rect.x + 90 + i * 182
                target.blit(scaled(f"ships/{ship.sprite}.png", 164, 104), (x, y + 30))
                theme.text(
                    target,
                    theme.wrap(ship.name, 17, 176, "bold")[0],
                    (x + 82, y + 138),
                    17,
                    theme.GREEN,
                    "bold",
                    "midtop",
                )
            y += 176
        if run.awards:
            y = self._awards(target, ui, rect, y)
        if self.goals and y < rect.bottom - 250:
            theme.text(
                target, "Im nächsten Leben vielleicht:", (rect.x + 90, y), 22, theme.MUTED, "head"
            )
            for i, (name, goal) in enumerate(self.goals[: 4 if y < rect.bottom - 340 else 2]):
                column, row = i % 2, i // 2
                x = rect.x + 90 + column * 560
                theme.text(target, name, (x, y + 36 + row * 92), 23, theme.ACCENT, "bold")
                area = pygame.Rect(x, y + 64 + row * 92, 520, 60)
                theme.paragraph(target, goal, area, 20, theme.TEXT)
        if ui.button(
            pygame.Rect(rect.centerx - 330, rect.bottom - 86, 310, 60),
            "Nochmal!",
            active=True,
            size=29,
        ):
            from src.scenes.hangar import HangarScene

            self.app.switch(HangarScene(self.app))
        elif ui.button(
            pygame.Rect(rect.centerx + 20, rect.bottom - 86, 310, 60),
            "Hauptmenü",
            size=27,
            key=pygame.K_ESCAPE,
        ):
            self.app.to_menu()

    def _awards(self, target: pygame.Surface, ui: UI, rect: pygame.Rect, y: int) -> int:
        """Badges earned in this campaign. Returns the next free line."""
        theme.text(target, "Auszeichnungen:", (rect.x + 90, y), 22, theme.MUTED, "head")
        x, line = rect.x + 90, y + 36
        for award_id in self.run.awards:
            award = AWARDS[award_id]
            label = theme.render(award.name, 20, theme.YELLOW, "bold")
            badge = pygame.Rect(x, line, label.get_width() + 28, 38)
            if badge.right > rect.right - 90:
                badge.topleft = (rect.x + 90, line + 46)
                x, line = badge.topleft
            if badge.bottom > rect.bottom - 100:
                break
            theme.panel(target, badge, theme.INK, theme.YELLOW, 255, 8)
            target.blit(label, label.get_rect(center=badge.center))
            if ui.over(badge):
                ui.tooltip(award.name, [award.goal, award.quip])
            x = badge.right + 12
        return line + 62
