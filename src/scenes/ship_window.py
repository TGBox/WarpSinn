"""Ship overlay: upgrades, crew roster and equipment."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from src.core import shop as trade
from src.core.crew import Crew
from src.core.ship import Drone, Weapon
from src.data.gear import AUGMENTS, DRONES, MAX_AUGMENTS
from src.data.species import FACES, SKILLS
from src.data.systems import reactor_cost, upgrade_cost
from src.data.weapons import WEAPONS, stats_text
from src.ui import theme
from src.ui.assets import crew_frame, icon, scaled
from src.ui.widgets import UI, TextField

if TYPE_CHECKING:
    from src.scenes.play import PlayScene

FRAME = pygame.Rect(250, 96, 1420, 890)
TABS = ("Ausbau", "Besatzung", "Ausrüstung")


class ShipWindow:
    """Tabs for everything that belongs to the own ship."""

    def __init__(self, scene: PlayScene) -> None:
        self.scene = scene
        self.tab = 0
        self.field: TextField | None = None
        self.renamed: Crew | None = None
        self.fired: Crew | None = None

    def draw(self, target: pygame.Surface, ui: UI) -> None:
        theme.panel(target, FRAME, theme.INK, theme.LINE, 250, 26)
        ship = self.scene.run.ship
        theme.text(target, ship.name, (FRAME.x + 40, FRAME.y + 22), 38, theme.TEXT, "title")
        theme.label_icon(
            target,
            "scrap",
            str(ship.res.scrap),
            (FRAME.right - 270, FRAME.y + 44),
            32,
            theme.YELLOW,
        )
        for i, name in enumerate(TABS):
            if ui.button(
                pygame.Rect(FRAME.x + 40 + i * 230, FRAME.y + 82, 220, 46),
                name,
                active=self.tab == i,
                color=theme.ACCENT if self.tab == i else theme.CYAN,
                size=24,
            ):
                self.tab, self.field = i, None
        typing = self.field is not None
        if ui.button(
            pygame.Rect(FRAME.right - 78, FRAME.y + 20, 54, 46),
            "X",
            size=24,
            key=None if typing else pygame.K_TAB,
        ):
            self.scene.window = None
            return
        (self._upgrades, self._crew, self._gear)[self.tab](target, ui)

    # ---------------------------------------------------------------- upgrades
    def _upgrades(self, target: pygame.Surface, ui: UI) -> None:
        run, ship = self.scene.run, self.scene.run.ship
        locked = run.in_fight
        top = FRAME.y + 150
        for i, system_id in enumerate(trade.upgradable(ship)):
            system = ship.systems[system_id]
            column, row = divmod(i, 6)
            rect = pygame.Rect(FRAME.x + 40 + column * 675, top + row * 98, 660, 88)
            cost = upgrade_cost(system_id, system.level)
            self._row(
                target,
                ui,
                rect,
                system_id,
                system.definition.name,
                system.level,
                system.definition.max_level,
                cost,
                locked,
                system.definition.levels,
                system.definition.desc,
            )
        rect = pygame.Rect(FRAME.x + 40, top + 6 * 98 + 10, 1335, 88)
        self._reactor(target, ui, rect, locked)
        if locked:
            theme.text(
                target,
                "Im Kampf wird nicht geschraubt. Der letzte Mechaniker liegt noch da.",
                (FRAME.centerx, FRAME.bottom - 14),
                20,
                theme.ACCENT,
                "body",
                "midbottom",
            )

    def _row(
        self,
        target: pygame.Surface,
        ui: UI,
        rect: pygame.Rect,
        system_id: str,
        name: str,
        level: int,
        maximum: int,
        cost: int | None,
        locked: bool,
        levels: tuple[str, ...],
        desc: str,
    ) -> None:
        ship = self.scene.run.ship
        affordable = cost is not None and ship.res.scrap >= cost and not locked
        hovered = ui.hot(rect, "up" + system_id)
        theme.panel(
            target,
            rect,
            theme.PANEL_LIGHT if hovered else theme.PANEL,
            theme.GREEN if affordable and hovered else theme.LINE,
            245,
            10,
        )
        target.blit(icon(system_id, 44, theme.TEXT), (rect.x + 16, rect.y + 22))
        theme.text(target, name, (rect.x + 76, rect.y + 8), 23, theme.TEXT, "head")
        for i in range(maximum):
            pip = pygame.Rect(rect.x + 76 + i * 26, rect.y + 42, 21, 12)
            color = (
                theme.GREEN
                if i < level
                else theme.YELLOW
                if i == level and hovered and affordable
                else (46, 56, 82)
            )
            pygame.draw.rect(target, color, pip, border_radius=3)
        after = levels[level] if level < len(levels) else ""
        if after and after != "–":
            line = theme.wrap("Nächste Stufe: " + after, 18, 420)[0]
            theme.text(target, line, (rect.x + 76, rect.y + 59), 18, theme.MUTED)
        if hovered:
            now = levels[min(level, len(levels)) - 1] if levels and level else ""
            ui.tooltip(
                name,
                [desc]
                + ([f"Jetzt: {now}"] if now and now != "–" else [])
                + ([f"+Danach: {after}"] if after and after != "–" else []),
            )
        button = pygame.Rect(rect.right - 146, rect.y + 18, 130, 52)
        if cost is None:
            theme.text(target, "Maximum", button.center, 21, theme.DIM, "head", "center")
        elif ui.button(
            button,
            str(cost),
            symbol="scrap",
            enabled=affordable,
            color=theme.GREEN,
            sound="buy",
            size=23,
        ):
            problem = trade.upgrade_system(ship, system_id)
            if problem:
                self.scene.toast(problem)

    def _reactor(self, target: pygame.Surface, ui: UI, rect: pygame.Rect, locked: bool) -> None:
        ship = self.scene.run.ship
        cost = reactor_cost(ship.reactor)
        affordable = cost is not None and ship.res.scrap >= cost and not locked
        hovered = ui.hot(rect, "reactor")
        theme.panel(
            target,
            rect,
            theme.PANEL_LIGHT if hovered else theme.PANEL,
            theme.YELLOW if hovered else theme.LINE,
            245,
            10,
        )
        target.blit(icon("battery", 44, theme.YELLOW), (rect.x + 16, rect.y + 22))
        theme.text(
            target,
            f"Reaktor: {ship.reactor} Energie",
            (rect.x + 76, rect.y + 10),
            25,
            theme.TEXT,
            "head",
        )
        for i in range(25):
            pygame.draw.rect(
                target,
                theme.GREEN if i < ship.reactor else (46, 56, 82),
                (rect.x + 76 + i * 30, rect.y + 50, 25, 16),
                border_radius=3,
            )
        if hovered:
            ui.tooltip(
                "Reaktor",
                [
                    (
                        "Systeme aufzurüsten bringt wenig, wenn der Strom fehlt. Im Dunkeln stirbt es sich "
                        "schlecht."
                    )
                ],
            )
        button = pygame.Rect(rect.right - 146, rect.y + 18, 130, 52)
        if cost is None:
            theme.text(target, "Maximum", button.center, 21, theme.DIM, "head", "center")
        elif ui.button(
            button,
            str(cost),
            symbol="scrap",
            enabled=affordable,
            color=theme.GREEN,
            sound="buy",
            size=23,
        ):
            trade.upgrade_reactor(ship)

    # -------------------------------------------------------------------- crew
    def _crew(self, target: pygame.Surface, ui: UI) -> None:
        run = self.scene.run
        members, typing = self.scene.player_crew(), self.field is not None
        for i, member in enumerate(members):
            column, row = divmod(i, 4)
            rect = pygame.Rect(FRAME.x + 40 + column * 675, FRAME.y + 148 + row * 178, 660, 168)
            theme.panel(target, rect, theme.PANEL, theme.LINE, 245, 12)
            target.blit(
                scaled(f"crew/{member.look}_portrait.png", 140, 140),
                (rect.x + 12, rect.y + 14),
            )
            picture = pygame.Rect(rect.x + 12, rect.y + 14, 140, 140)
            if member.look in FACES and not typing:
                if ui.over(picture):
                    ui.tooltip(member.name, ["Klicken für ein anderes Gesicht"])
                if ui.click(picture):
                    member.next_look()
            if self.renamed is member and self.field:
                result = self.field.draw(
                    target, ui, pygame.Rect(rect.x + 164, rect.y + 10, 300, 40)
                )
                if result is not None:
                    member.name = result or member.name
                    self.renamed = self.field = None
            else:
                name = theme.text(
                    target, member.name, (rect.x + 168, rect.y + 12), 26, theme.TEXT, "head"
                )
                if ui.click(name.inflate(20, 12)) or ui.button(
                    pygame.Rect(rect.right - 172, rect.y + 46, 160, 30), "Umbenennen", size=17
                ):
                    self.renamed, self.field = member, TextField(member.name)
                if ui.over(name.inflate(20, 12)):
                    ui.tooltip(member.name, ["Klicken zum Umbenennen", member.species.desc])
            theme.text(
                target,
                f"{member.species.name}, {member.hp:.0f} / {member.max_hp:.0f} Leben",
                (rect.x + 168, rect.y + 46),
                19,
                theme.MUTED,
            )
            for j, (skill, label) in enumerate(SKILLS.items()):
                col, line = divmod(j, 3)
                x, y = rect.x + 168 + col * 244, rect.y + 76 + line * 28
                theme.text(target, label, (x, y), 18, theme.MUTED)
                level = member.level(skill)
                for k in range(2):
                    share = 1.0 if level > k else member.progress(skill) if level == k else 0.0
                    theme.bar(
                        target,
                        pygame.Rect(x + 130 + k * 48, y + 6, 42, 11),
                        share,
                        theme.YELLOW if share >= 1 else theme.CYAN,
                    )
            if len(members) > 1 and not run.in_fight:
                sure = self.fired is member
                if ui.button(
                    pygame.Rect(rect.right - 172, rect.y + 10, 160, 32),
                    "Wirklich?" if sure else "Entlassen",
                    size=18,
                    color=theme.RED,
                    active=sure,
                    hint="Verlässt das Schiff durch die Schleuse. Mit Anzug, wir sind ja keine ZOB.",
                ):
                    if sure:
                        run.ship.crew.remove(member)
                        self.scene.toast(f"{member.name} geht. Mit dem guten Raumanzug.")
                    self.fired = None if sure else member

    # --------------------------------------------------------------- equipment
    def _gear(self, target: pygame.Surface, ui: UI) -> None:
        run, ship = self.scene.run, self.scene.run.ship
        locked = run.in_fight
        x, y = FRAME.x + 40, FRAME.y + 146
        theme.text(target, "WAFFEN", (x, y), 22, theme.MUTED, "title")
        for i in range(ship.definition.weapon_slots):
            rect = pygame.Rect(x + i * 338, y + 30, 326, 122)
            weapon = ship.weapons[i] if i < len(ship.weapons) else None
            self.item_card(target, ui, rect, weapon.id if weapon else "")
            if weapon and not locked:
                if i > 0 and ui.button(
                    pygame.Rect(rect.x + 10, rect.bottom - 40, 44, 32),
                    "<",
                    size=20,
                    hint="Platz tauschen",
                ):
                    ship.weapons[i - 1], ship.weapons[i] = ship.weapons[i], ship.weapons[i - 1]
                    return
                if ui.button(
                    pygame.Rect(rect.right - 146, rect.bottom - 40, 136, 32), "Ausbauen", size=18
                ):
                    self._unmount(weapon)
                    return
        y += 172
        theme.text(target, "DROHNEN", (x, y), 22, theme.MUTED, "title")
        slots = ship.definition.drone_slots if "drones" in ship.systems else 0
        if not slots:
            theme.text(
                target,
                "Ohne Drohnensteuerung sind Drohnen nur Särge für Ameisen.",
                (x, y + 32),
                21,
                theme.DIM,
            )
        for i in range(slots):
            rect = pygame.Rect(x + i * 338, y + 30, 326, 122)
            drone = ship.drones[i] if i < len(ship.drones) else None
            self.item_card(target, ui, rect, drone.id if drone else "")
            if (
                drone
                and not locked
                and ui.button(
                    pygame.Rect(rect.right - 146, rect.bottom - 40, 136, 32), "Ausbauen", size=18
                )
            ):
                self._unmount(drone)
                return
        y += 172
        theme.text(
            target,
            f"FRACHTRAUM ({len(run.cargo)} / {trade.MAX_WEAPONS_CARGO})",
            (x, y),
            22,
            theme.MUTED,
            "title",
        )
        for i in range(trade.MAX_WEAPONS_CARGO):
            rect = pygame.Rect(x + i * 338, y + 30, 326, 122)
            item = run.cargo[i] if i < len(run.cargo) else ""
            self.item_card(target, ui, rect, item)
            if (
                item
                and not locked
                and ui.button(
                    pygame.Rect(rect.right - 146, rect.bottom - 40, 136, 32),
                    "Einbauen",
                    size=18,
                    color=theme.GREEN,
                )
            ):
                self._mount(i)
                return
        y += 172
        theme.text(
            target,
            f"ERWEITERUNGEN ({len(ship.augments)} / {MAX_AUGMENTS})",
            (x, y),
            22,
            theme.MUTED,
            "title",
        )
        for i in range(MAX_AUGMENTS):
            rect = pygame.Rect(x + i * 452, y + 30, 440, 122)
            self.item_card(target, ui, rect, ship.augments[i] if i < len(ship.augments) else "")

    @staticmethod
    def item_card(target: pygame.Surface, ui: UI, rect: pygame.Rect, item: str) -> None:
        """Draws equipment with a tooltip."""
        if not item:
            pygame.draw.rect(target, (44, 54, 82), rect, 2, border_radius=8)
            theme.text(target, "leer", rect.center, 20, theme.DIM, "body", "center")
            return
        hovered = ui.hot(rect, f"item{rect.topleft}")
        theme.panel(
            target,
            rect,
            theme.PANEL_LIGHT if hovered else theme.PANEL,
            theme.ACCENT if hovered else theme.LINE,
            245,
            10,
        )
        if item in WEAPONS:
            definition = WEAPONS[item]
            target.blit(
                scaled(f"weapons/{definition.kind}.png", 92, 42), (rect.x + 10, rect.y + 10)
            )
            lines = [definition.desc, *("+" + s for s in stats_text(definition))]
            sub, name, left = (
                f"{definition.power} Energie, {definition.cooldown:.0f} s",
                definition.name,
                110,
            )
        elif item in DRONES:
            drone = DRONES[item]
            if drone.kind in ("repair", "guard", "boarder"):
                target.blit(crew_frame("bot_" + drone.kind, 0, 56), (rect.x + 14, rect.y + 6))
            else:
                target.blit(scaled(f"drones/{drone.kind}.png", 56, 56), (rect.x + 14, rect.y + 6))
            lines, sub, name, left = [drone.desc], f"{drone.power} Energie", drone.name, 84
        else:
            augment = AUGMENTS[item]
            lines, sub, name, left = [augment.desc], "", augment.name, 16
        wrapped = theme.wrap(name, 20, rect.width - left - 12, "head")[:2]
        for i, line in enumerate(wrapped):
            theme.text(target, line, (rect.x + left, rect.y + 8 + i * 22), 20, theme.TEXT, "head")
        if sub:
            theme.text(
                target, sub, (rect.x + left, rect.y + 10 + 22 * len(wrapped)), 17, theme.MUTED
            )
        elif item in AUGMENTS:
            y = rect.y + 10 + 24 * len(wrapped)
            for line in theme.wrap(AUGMENTS[item].desc, 18, rect.width - 32)[:3]:
                theme.text(target, line, (rect.x + 16, y), 18, theme.MUTED)
                y += 22
        if hovered:
            ui.tooltip(name, lines)

    def _unmount(self, item: Weapon | Drone) -> None:
        run, ship = self.scene.run, self.scene.run.ship
        if len(run.cargo) >= trade.MAX_WEAPONS_CARGO:
            self.scene.toast("Der Frachtraum ist voll")
            return
        if isinstance(item, Weapon):
            ship.weapons.remove(item)
        else:
            ship.drones.remove(item)
        ship.enforce_power()
        run.cargo.append(item.id)

    def _mount(self, index: int) -> None:
        run, ship = self.scene.run, self.scene.run.ship
        item = run.cargo[index]
        if item in WEAPONS and len(ship.weapons) < ship.definition.weapon_slots:
            ship.weapons.append(Weapon(WEAPONS[item]))
        elif (
            item in DRONES
            and "drones" in ship.systems
            and len(ship.drones) < ship.definition.drone_slots
        ):
            ship.drones.append(Drone(DRONES[item]))
        else:
            self.scene.toast("Kein Steckplatz frei. Erst etwas ausbauen.")
            self.scene.app.audio.play("error", 0.6)
            return
        run.cargo.pop(index)
