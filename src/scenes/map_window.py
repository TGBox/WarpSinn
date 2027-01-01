"""Star map with beacons, the pursuing fleet and the choice of the next sector."""

from __future__ import annotations

import math
import random
from typing import TYPE_CHECKING

import pygame

from src.core.starmap import Beacon
from src.data.sectors import FINAL_SECTOR, HAZARD_TEXT, SECTORS
from src.data.ships import FACTION_NAMES, GUARDS
from src.ui import theme
from src.ui.assets import add_glow, icon, image, scaled
from src.ui.widgets import UI

if TYPE_CHECKING:
    from src.scenes.play import PlayScene

FRAME = pygame.Rect(130, 96, 1660, 900)
AREA = pygame.Rect(190, 244, 1540, 622)
KINDS = {
    "store": ("shop", "Laden", theme.GREEN),
    "distress": ("repair", "Notruf", theme.YELLOW),
    "hazard": ("breach", "Gefahrenzone", theme.ACCENT),
    "quest": ("quest", "Auftrag", theme.VIOLET),
    "quest_goal": ("quest", "Auftragsziel", theme.VIOLET),
    "exit": ("jump", "Ausfahrt", theme.CYAN),
    "fight": ("combat", "Feindliches Schiff", theme.RED),
    "repair": ("repair", "Außenposten", theme.GREEN),
    "base": ("shields", "Hauptquartier", theme.CYAN),
}
SECTOR_COLORS = {
    "civil": theme.GREEN,
    "hostile": theme.RED,
    "nebula": theme.VIOLET,
    "final": theme.YELLOW,
}
SECTOR_KINDS = {"civil": "Zivil", "hostile": "Feindlich", "nebula": "Nebel", "final": "Finale"}


class MapWindow:
    """Overlay used for every jump."""

    def __init__(self, scene: PlayScene) -> None:
        self.scene = scene
        self.choosing = False
        self.warned = -1

    def position(self, beacon: Beacon) -> tuple[int, int]:
        return round(AREA.x + beacon.x * AREA.width), round(AREA.y + beacon.y * AREA.height)

    def visible_kind(self, beacon: Beacon) -> str:
        """What the player knows about a beacon."""
        star_map = self.scene.run.star_map
        if beacon.known or beacon.kind in ("exit", "base", "quest_goal"):
            return beacon.kind
        if beacon.id in star_map.beacon().links and beacon.kind in ("store", "distress", "hazard"):
            return beacon.kind
        return ""

    def draw(self, target: pygame.Surface, ui: UI) -> None:
        run = self.scene.run
        theme.panel(target, FRAME, theme.INK, theme.LINE, 250, 26)
        theme.text(
            target,
            f"Sektor {run.sector_index} von {FINAL_SECTOR}: {run.sector.name}",
            (FRAME.x + 40, FRAME.y + 24),
            38,
            theme.TEXT,
            "title",
        )
        kind = run.sector.kind
        theme.text(
            target,
            SECTOR_KINDS[kind],
            (FRAME.x + 42, FRAME.y + 74),
            23,
            SECTOR_COLORS[kind],
            "head",
        )
        self._progress(target)
        if ui.button(
            pygame.Rect(FRAME.right - 78, FRAME.y + 20, 54, 46), "X", size=24, key=pygame.K_m
        ):
            self.scene.window = None
            return
        if self.choosing:
            self._sectors(target, ui)
            return
        self._chart(target, ui)
        self._footer(target, ui)

    def _progress(self, target: pygame.Surface) -> None:
        run = self.scene.run
        x = FRAME.right - 560
        for i in range(1, FINAL_SECTOR + 1):
            center = (x + (i - 1) * 56, FRAME.y + 44)
            if i < FINAL_SECTOR:
                pygame.draw.line(target, theme.LINE, center, (center[0] + 56, center[1]), 3)
            color = (
                SECTOR_COLORS[SECTORS[run.sector_path[i - 1]].kind]
                if i <= len(run.sector_path)
                else (50, 60, 88)
            )
            pygame.draw.circle(target, color, center, 13 if i == run.sector_index else 9)
            if i == run.sector_index:
                pygame.draw.circle(target, theme.TEXT, center, 17, 2)

    # ------------------------------------------------------------------- chart
    def _chart(self, target: pygame.Surface, ui: UI) -> None:
        run = self.scene.run
        star_map = run.star_map
        canvas = AREA.inflate(70, 50)
        target.set_clip(canvas)
        backdrop = image(f"backgrounds/{run.sector.backdrop}.jpg")
        target.blit(backdrop, canvas, pygame.Rect(180, 200, canvas.width, canvas.height))
        target.blit(theme.veil(90), canvas, canvas)
        self._fleet(target, ui, canvas)
        here = star_map.beacon()
        for beacon in star_map.beacons:
            for other in beacon.links:
                if other > beacon.id:
                    near = here.id in (beacon.id, other)
                    pygame.draw.line(
                        target,
                        (150, 176, 224) if near else (62, 76, 112),
                        self.position(beacon),
                        self.position(star_map.beacons[other]),
                        3 if near else 1,
                    )
        if run.boss_at is not None and run.sector.kind == "final":
            way = [here.id, *star_map.route(here.id, run.boss_at)]
            if len(way) > 1:
                spots = [self.position(star_map.beacons[i]) for i in way]
                pygame.draw.lines(target, theme.mix(theme.RED, theme.INK, 0.35), False, spots, 5)
        hovered = next(
            (b for b in star_map.beacons if math.dist(self.position(b), ui.mouse) < 28), None
        )
        if hovered and hovered is not here:
            points = [self.position(here)] + [
                self.position(star_map.beacons[i]) for i in star_map.route(here.id, hovered.id)
            ]
            if len(points) > 1:
                pygame.draw.lines(target, theme.ACCENT, False, points, 4)
        for beacon in star_map.beacons:
            self._beacon(target, ui, beacon, beacon is hovered)
        self._boss(target, ui)
        x, y = self.position(here)
        ship = scaled(f"ships/{run.ship.definition.sprite}.png", 104, 74)
        target.blit(ship, (x - 52, y - 72 + 4 * math.sin(ui.time * 2)))
        target.set_clip(None)
        pygame.draw.rect(target, theme.LINE, canvas, 2)
        if hovered:
            self._describe(ui, hovered)
            if ui.clicked:
                ui.clicked = False
                self._travel(hovered)

    def _fleet(self, target: pygame.Surface, ui: UI, canvas: pygame.Rect) -> None:
        run = self.scene.run
        if run.sector.kind == "final":
            return
        edge = AREA.x + run.star_map.fleet * AREA.width
        if edge <= canvas.x:
            theme.text(
                target,
                "Die ZOB-Flotte ist noch weit weg. Noch.",
                (canvas.x + 14, canvas.bottom - 34),
                20,
                theme.RED,
                "head",
            )
            return
        layer = pygame.Surface((int(edge - canvas.x) + 40, canvas.height), pygame.SRCALPHA)
        points = [(0, 0)]
        for i in range(25):
            y = i / 24 * canvas.height
            bulge = 26 * math.sin(i / 24 * math.pi) + 5 * math.sin(ui.time * 2 + i)
            points.append((edge - canvas.x + bulge - 12, y))
        points.append((0, canvas.height))
        pygame.draw.polygon(layer, (170, 30, 44, 105), points)
        pygame.draw.lines(layer, (255, 92, 92, 230), False, points[1:-1], 4)
        target.blit(layer, canvas)
        rng = random.Random(run.sector_index)
        for _ in range(int((edge - canvas.x) / 34)):
            x = rng.uniform(canvas.x + 10, edge - 30)
            y = rng.uniform(canvas.y + 20, canvas.bottom - 20) + math.sin(ui.time + x) * 4
            pygame.draw.polygon(
                target, (255, 130, 120), [(x + 9, y), (x - 6, y - 5), (x - 6, y + 5)]
            )

    def _beacon(self, target: pygame.Surface, ui: UI, beacon: Beacon, hovered: bool) -> None:
        run = self.scene.run
        star_map = run.star_map
        pos = self.position(beacon)
        near = beacon.id in star_map.beacon().links
        kind = self.visible_kind(beacon)
        color = theme.DIM if beacon.visited else theme.YELLOW
        if run.sector.kind != "final" and star_map.overrun(beacon):
            color = theme.RED
        if near:
            pulse = 20 + 3 * math.sin(ui.time * 4)
            pygame.draw.circle(
                target,
                theme.TEXT if hovered else theme.mix(theme.ACCENT, theme.INK, 0.3),
                pos,
                pulse,
                2,
            )
        add_glow(target, pos, 24, theme.mix((0, 0, 0), color, 0.7))
        pygame.draw.circle(target, color, pos, 8)
        pygame.draw.circle(target, (255, 255, 255) if not beacon.visited else theme.MUTED, pos, 4)
        if kind in KINDS and (not beacon.visited or kind in ("store", "exit", "base")):
            name, label, tint = KINDS[kind]
            target.blit(icon(name, 26, tint), (pos[0] + 13, pos[1] - 34))
            if kind in ("exit", "base", "store", "quest_goal"):
                theme.text(
                    target, label.upper(), (pos[0], pos[1] + 24), 17, tint, "title", "midtop", True
                )
        if beacon.guard:
            add_glow(target, pos, 54 + 6 * math.sin(ui.time * 4), (120, 50, 20))
            target.blit(
                scaled(f"ships/{beacon.guard}.png", 104, 74, True), (pos[0] - 52, pos[1] - 78)
            )
            theme.text(
                target,
                "ZWISCHENBOSS",
                (pos[0], pos[1] + 42),
                17,
                theme.ACCENT,
                "title",
                "midtop",
                True,
            )
        elif beacon.visited and kind not in ("store", "exit", "base"):
            theme.text(target, "besucht", (pos[0], pos[1] + 14), 15, theme.DIM, "body", "midtop")

    def _boss(self, target: pygame.Surface, ui: UI) -> None:
        run = self.scene.run
        if run.boss_at is None or run.sector.kind != "final":
            return
        x, y = self.position(run.star_map.beacons[run.boss_at])
        add_glow(target, (x, y), 70 + 8 * math.sin(ui.time * 5), (130, 24, 24))
        target.blit(scaled("ships/boss.png", 150, 110, True), (x - 75, y - 96))
        theme.text(
            target,
            f"ENDBOSS · Phase {run.boss_phase + 1}/3",
            (x, y + 24),
            24,
            theme.RED,
            "title",
            "midtop",
            True,
        )
        route = run.star_map.route(run.boss_at, run.star_map.exit)
        if route:
            goal = self.position(run.star_map.beacons[route[0]])
            pygame.draw.line(target, theme.RED, (x, y), goal, 3)
            pygame.draw.circle(target, theme.RED, goal, 26, 2)
            jumps = run.boss_countdown()
            label = f"zieht in {jumps} {'Sprung' if jumps == 1 else 'Sprüngen'} hierher"
            theme.text(
                target, label, (goal[0], goal[1] + 28), 17, theme.RED, "head", "midtop", True
            )

    def _describe(self, ui: UI, beacon: Beacon) -> None:
        run = self.scene.run
        star_map = run.star_map
        kind = self.visible_kind(beacon)
        title = KINDS[kind][1] if kind in KINDS else "Unbekanntes Signal"
        lines: list[str] = []
        if beacon.id == star_map.current:
            title, lines = "Du bist hier", ["Noch."]
        elif beacon.visited:
            lines.append("Schon besucht.")
        elif not kind:
            lines.append("Könnte alles sein. Vieles davon hat Zähne.")
        if kind == "hazard":
            lines.append("!" + HAZARD_TEXT.get(beacon.hazard, "Hier stirbt man an der Umgebung"))
        if beacon.guard:
            title = f"Zwischenboss: {GUARDS[beacon.guard].name}"
            lines.append("!Bewacht die Ausfahrt. Erst nach einem Sieg geht es weiter.")
        elif kind == "exit":
            lines.append("Von hier geht es in den nächsten Sektor.")
        if run.sector.kind != "final" and star_map.overrun(beacon):
            lines.append("!Von der ZOB besetzt. Hier wartet ein Elitekreuzer.")
        if run.boss_at == beacon.id and run.sector.kind == "final":
            title = f"Endboss: Die Endabrechnung (Phase {run.boss_phase + 1} von 3)"
            lines.append(
                "!Das Flaggschiff der ZOB. Bring Raketen mit. Und jemanden, der dich vermisst."
            )
        jumps = star_map.distance(star_map.current, beacon.id)
        if beacon.id != star_map.current:
            lines.append(f"Entfernung: {jumps} {'Sprung' if jumps == 1 else 'Sprünge'}")
        if beacon.id in star_map.beacon().links:
            lines.append(
                "+Klicken zum Springen"
                if run.can_jump and run.ship.res.fuel
                else "!Sprung gerade nicht möglich"
            )
        ui.tooltip(title, lines, KINDS[kind][2] if kind in KINDS else theme.TEXT)

    def _travel(self, beacon: Beacon) -> None:
        scene, run = self.scene, self.scene.run
        audio = scene.app.audio
        if beacon.id == run.star_map.current:
            return
        if beacon.id not in run.star_map.beacon().links:
            scene.toast("Zu weit weg. Ein Sprung nach dem anderen.")
            audio.play("error", 0.6)
            return
        if not run.can_jump:
            scene.toast("Der Sprungantrieb lädt noch")
            audio.play("error", 0.6)
            return
        if self._abandons_crew(beacon.id):
            return
        if run.jump(beacon.id):
            scene.after_jump()
        else:
            scene.toast("Kein Treibstoff mehr. Du treibst.")
            audio.play("error", 0.6)

    def _abandons_crew(self, goal: int) -> bool:
        """Asks for a second click when crew would be left on the enemy ship."""
        run = self.scene.run
        away = [c for c in self.scene.player_crew() if c.aboard != "player"] if run.in_fight else []
        if away and self.warned != goal:
            self.warned = goal
            self.scene.toast(
                f"{away[0].name} ist noch drüben! Nochmal klicken zum Zurücklassen.", theme.RED
            )
            self.scene.app.audio.play("alarm", 0.6)
            return True
        return False

    def _footer(self, target: pygame.Surface, ui: UI) -> None:
        run = self.scene.run
        y = FRAME.bottom - 74
        warning = next((t for t in self.scene.toasts), None)
        message = (
            "Wähle einen verbundenen Punkt. Jeder Sprung kostet einen Treibstoff, und die Flotte "
            "rückt nach."
        )
        if run.sector.kind == "final":
            left = run.boss_countdown()
            message = (
                f"Die Endabrechnung belagert das Hauptquartier! Noch {left} Sprünge, um sie zu stoppen."
                if run.boss_at == run.star_map.exit
                else (
                    f"{run.boss_position()} Springst du auf seinen Punkt, kann es nicht ausweichen. Außenposten "
                    "reparieren dich."
                )
            )
        if warning:
            theme.text(
                target, warning[0], (FRAME.x + 40, y + 26), 24, warning[2], "head", "midleft"
            )
        else:
            theme.text(target, message, (FRAME.x + 40, y + 26), 22, theme.MUTED, "body", "midleft")
        if run.at_exit:
            if ui.button(
                pygame.Rect(FRAME.right - 380, y, 340, 52),
                "Nächster Sektor",
                symbol="jump",
                enabled=run.can_jump,
                color=theme.CYAN,
                active=True,
            ):
                self.choosing = True
        elif (
            run.ship.res.fuel <= 0
            and not run.in_fight
            and ui.button(
                pygame.Rect(FRAME.right - 380, y, 340, 52),
                "Auf Hilfe warten",
                symbol="fuel",
                color=theme.YELLOW,
                active=True,
                hint="Kostet Zeit. Die Flotte hat viel davon.",
            )
        ):
            run.wait()
            self.scene.window = None

    # ----------------------------------------------------------------- sectors
    def _sectors(self, target: pygame.Surface, ui: UI) -> None:
        run = self.scene.run
        options = run.sector_options()
        theme.text(
            target,
            "Wo möchtest du als Nächstes sterben?",
            (FRAME.centerx, FRAME.y + 150),
            34,
            theme.TEXT,
            "title",
            "center",
        )
        width = 480
        left = FRAME.centerx - (len(options) * (width + 30) - 30) // 2
        for i, sector_id in enumerate(options):
            sector = SECTORS[sector_id]
            rect = pygame.Rect(left + i * (width + 30), FRAME.y + 210, width, 520)
            color = SECTOR_COLORS[sector.kind]
            hovered = ui.hot(rect, sector_id)
            theme.panel(
                target,
                rect,
                theme.mix(theme.PANEL, color, 0.2 if hovered else 0.05),
                color if hovered else theme.LINE,
                250,
                18,
            )
            target.blit(
                scaled(f"backgrounds/{sector.backdrop}.jpg", width - 40, 220),
                (rect.x + 20, rect.y + 20),
            )
            pygame.draw.rect(target, color, (rect.x + 20, rect.y + 20, width - 40, 220), 2)
            y = rect.y + 256
            for line in theme.wrap(sector.name, 30, width - 48, "title"):
                theme.text(target, line, (rect.x + 24, y), 30, theme.TEXT, "title")
                y += 36
            theme.text(target, SECTOR_KINDS[sector.kind], (rect.x + 24, y), 22, color, "head")
            y += 36
            y += (
                theme.paragraph(
                    target,
                    sector.desc,
                    pygame.Rect(rect.x + 24, y, width - 48, 100),
                    22,
                    theme.MUTED,
                )
                + 10
            )
            names = ", ".join(dict.fromkeys(FACTION_NAMES[f] for f in sector.factions))
            theme.paragraph(
                target,
                "Unterwegs: " + names,
                pygame.Rect(rect.x + 24, y, width - 48, 80),
                20,
                theme.DIM,
            )
            if ui.click(rect) or ui.pressed(pygame.K_1 + i):
                if self._abandons_crew(-2):
                    return
                if run.enter_sector(sector_id):
                    self.scene.after_jump()
                return
        if ui.button(pygame.Rect(FRAME.centerx - 120, FRAME.bottom - 100, 240, 52), "Zurück"):
            self.choosing = False
