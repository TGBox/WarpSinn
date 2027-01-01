"""Trading overlay."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pygame

from src.core import shop as trade
from src.core.crew import matching_look
from src.data.gear import AUGMENTS, DRONES
from src.data.lexicon import SPECIES_LORE
from src.data.species import SPECIES
from src.data.systems import SYSTEMS
from src.data.weapons import WEAPONS, stats_text
from src.scenes.ship_window import ShipWindow
from src.ui import theme
from src.ui.assets import crew_frame, icon, scaled
from src.ui.widgets import UI

if TYPE_CHECKING:
    from src.scenes.play import PlayScene

FRAME = pygame.Rect(230, 96, 1460, 890)
SECTIONS = {
    "weapon": "Waffen",
    "drone": "Drohnen",
    "augment": "Erweiterungen",
    "system": "Systeme",
    "crew": "Personal",
}
SUPPLIES = (
    ("fuel", "Treibstoff", "fuel"),
    ("missiles", "Raketen", "missiles"),
    ("parts", "Drohnenteile", "drone_parts"),
)
GREETINGS = (
    "»Alles aus erster Hand. Die Hand ist auch noch da.«",
    "»Der Vorbesitzer braucht es nicht mehr. Ich hab nachgesehen.«",
    "»Rabatt gibt es erst, wenn hier der Stern ausgeht. Also Donnerstag.«",
    "»Rückgabe nur lebend.«",
    "»Das ist kein Blut, das ist Patina.«",
    "»Zahlen Sie heute. Morgen gibt es vielleicht keinen von uns.«",
)


class ShopWindow:
    """Buy, sell and repair."""

    def __init__(self, scene: PlayScene) -> None:
        self.scene = scene
        self.selling = False
        self.greeting = scene.rng.choice(GREETINGS)

    def draw(self, target: pygame.Surface, ui: UI) -> None:
        run = self.scene.run
        shop = run.shop
        if shop is None:
            self.scene.window = None
            return
        theme.panel(target, FRAME, theme.INK, theme.GREEN, 250, 26)
        theme.text(target, shop["name"], (FRAME.x + 40, FRAME.y + 20), 36, theme.TEXT, "title")
        theme.text(target, self.greeting, (FRAME.x + 42, FRAME.y + 66), 21, theme.MUTED)
        theme.label_icon(
            target,
            "scrap",
            str(run.ship.res.scrap),
            (FRAME.right - 270, FRAME.y + 44),
            34,
            theme.YELLOW,
        )
        if ui.button(
            pygame.Rect(FRAME.right - 78, FRAME.y + 20, 54, 46), "X", size=24, key=pygame.K_l
        ):
            self.scene.window = None
            return
        for i, name in enumerate(("Kaufen", "Verkaufen")):
            if ui.button(
                pygame.Rect(FRAME.x + 40 + i * 210, FRAME.y + 104, 200, 44),
                name,
                active=self.selling == bool(i),
                size=23,
                color=theme.GREEN,
            ):
                self.selling = bool(i)
        self._supplies(target, ui, shop)
        if self.selling:
            self._sell(target, ui)
        else:
            self._items(target, ui, shop)
        if self.scene.toasts:
            message, _, color = self.scene.toasts[-1]
            theme.text(
                target, message, (FRAME.centerx + 100, FRAME.y + 126), 23, color, "head", "center"
            )

    def _done(self, ui: UI, problem: str | None) -> None:
        if problem:
            self.scene.toast(problem, theme.RED)
            ui.audio.play("error", 0.6)
        else:
            ui.audio.play("buy", 0.7)

    def _supplies(self, target: pygame.Surface, ui: UI, shop: dict[str, Any]) -> None:
        ship = self.scene.run.ship
        rect = pygame.Rect(FRAME.right - 356, FRAME.y + 164, 316, 690)
        theme.panel(target, rect, theme.PANEL, theme.LINE, 245, 14)
        theme.text(target, "VORRÄTE", (rect.x + 20, rect.y + 14), 23, theme.MUTED, "title")
        y = rect.y + 52
        for kind, label, attribute in SUPPLIES:
            symbol = {"parts": "drone_parts"}.get(kind, kind)
            target.blit(icon(symbol, 38, theme.TEXT), (rect.x + 20, y + 6))
            theme.text(target, label, (rect.x + 70, y), 23, theme.TEXT, "head")
            theme.text(
                target,
                f"An Bord: {getattr(ship.res, attribute)}, im Regal: {shop[kind]}",
                (rect.x + 70, y + 28),
                18,
                theme.MUTED,
            )
            cost = trade.price(ship, shop[kind + "_price"])
            if ui.button(
                pygame.Rect(rect.x + 20, y + 58, 276, 44),
                f"Kaufen für {cost}",
                size=21,
                color=theme.GREEN,
                enabled=shop[kind] > 0 and ship.res.scrap >= cost,
                sound="buy",
            ):
                self._done(ui, trade.buy_supply(ship, shop, kind))
            y += 126
        pygame.draw.line(target, theme.LINE, (rect.x + 20, y), (rect.right - 20, y))
        y += 16
        cost = trade.price(ship, shop["repair_price"])
        theme.label_icon(
            target,
            "hull",
            f"Hülle {ship.hull} / {ship.hull_max}",
            (rect.x + 20, y + 18),
            32,
            theme.health_color(ship.hull / ship.hull_max),
        )
        theme.text(target, f"{cost} Schrott pro Punkt", (rect.x + 20, y + 42), 19, theme.MUTED)
        missing = ship.hull_max - ship.hull
        if ui.button(
            pygame.Rect(rect.x + 20, y + 76, 276, 46),
            "1 Punkt reparieren",
            size=21,
            color=theme.GREEN,
            enabled=missing > 0 and ship.res.scrap >= cost,
            sound="repair",
        ):
            trade.repair(ship, shop, 1)
        amount = min(missing, ship.res.scrap // cost)
        if ui.button(
            pygame.Rect(rect.x + 20, y + 130, 276, 46),
            f"Alles ({amount * cost})",
            symbol="repair",
            size=21,
            color=theme.GREEN,
            enabled=amount > 0,
            sound="repair",
        ):
            trade.repair(ship, shop, missing)

    def _items(self, target: pygame.Surface, ui: UI, shop: dict[str, Any]) -> None:
        run = self.scene.run
        kinds = list(dict.fromkeys(i["kind"] for i in shop["items"]))
        for column, kind in enumerate(kinds):
            x = FRAME.x + 40 + column * 338
            theme.text(
                target, SECTIONS[kind].upper(), (x + 4, FRAME.y + 166), 23, theme.MUTED, "title"
            )
            row = 0
            for index, item in enumerate(shop["items"]):
                if item["kind"] != kind:
                    continue
                rect = pygame.Rect(x, FRAME.y + 200 + row * 220, 326, 210)
                row += 1
                self._offer(target, ui, rect, item)
                cost = trade.price(run.ship, item["price"])
                button = pygame.Rect(rect.x + 12, rect.bottom - 52, rect.width - 24, 42)
                if item["sold"]:
                    theme.text(target, "VERKAUFT", button.center, 24, theme.DIM, "title", "center")
                elif ui.button(
                    button,
                    str(cost),
                    symbol="scrap",
                    size=22,
                    color=theme.GREEN,
                    enabled=run.ship.res.scrap >= cost,
                    sound="click",
                ):
                    problem = trade.buy_item(run.ship, run.cargo, shop, index, run.rng)
                    self._done(ui, problem)
                    if not problem and kind == "crew":
                        run.tally.crew_hired += 1

    def _offer(
        self, target: pygame.Surface, ui: UI, rect: pygame.Rect, item: dict[str, Any]
    ) -> None:
        kind, item_id = item["kind"], item["id"]
        hovered = ui.hot(rect, f"offer{rect.topleft}")
        theme.panel(
            target,
            rect,
            theme.PANEL_LIGHT if hovered else theme.PANEL,
            theme.GREEN if hovered else theme.LINE,
            245,
            10,
        )
        details: list[str] = []
        if kind == "weapon":
            weapon = WEAPONS[item_id]
            picture, name, desc = (
                scaled(f"weapons/{weapon.kind}.png", 104, 48),
                weapon.name,
                weapon.desc,
            )
            details = ["+" + s for s in stats_text(weapon)]
            sub = f"{weapon.power} Energie, {weapon.cooldown:.0f} s"
        elif kind == "drone":
            drone = DRONES[item_id]
            body = drone.kind in ("repair", "guard", "boarder")
            picture = (
                crew_frame("bot_" + drone.kind, 0, 56)
                if body
                else scaled(f"drones/{drone.kind}.png", 56, 56)
            )
            name, desc, sub = drone.name, drone.desc, f"{drone.power} Energie"
            if "drones" not in self.scene.run.ship.systems:
                details = ["!Ohne Drohnensteuerung landet sie im Frachtraum"]
        elif kind == "augment":
            picture, name, desc, sub = (
                icon("quest", 48, theme.YELLOW),
                AUGMENTS[item_id].name,
                AUGMENTS[item_id].desc,
                "Erweiterung",
            )
        elif kind == "system":
            system = SYSTEMS[item_id]
            picture, name, desc, sub = (
                icon(item_id, 52, theme.CYAN),
                system.name,
                system.desc,
                "Subsystem" if system.subsystem else "Hauptsystem",
            )
            details = [
                f"+Stufe {i + 1}: {level}"
                for i, level in enumerate(system.levels[:3])
                if level != "–"
            ]
        else:
            species = SPECIES[item_id]
            picture = scaled(f"crew/{matching_look(item_id, item['name'])}_portrait.png", 72, 72)
            name, desc, sub = item["name"], species.desc, species.name
            desc, details = SPECIES_LORE[item_id], ["+" + p for p in species.perks]
        target.blit(picture, (rect.x + 12, rect.y + 12))
        left = rect.x + picture.get_width() + 24
        y = rect.y + 10
        for line in theme.wrap(name, 21, rect.right - left - 8, "head")[:2]:
            theme.text(target, line, (left, y), 21, theme.TEXT, "head")
            y += 24
        theme.text(target, sub, (left, y), 17, theme.CYAN)
        y = max(y + 24, rect.y + 90)
        for line in theme.wrap(desc, 17, rect.width - 24)[:3]:
            theme.text(target, line, (rect.x + 14, y), 17, theme.MUTED)
            y += 21
        if hovered:
            ui.tooltip(name, [desc, *details])

    def _sell(self, target: pygame.Surface, ui: UI) -> None:
        run, ship = self.scene.run, self.scene.run.ship
        entries: list[tuple[str, str, Any, int]] = []
        entries += [("weapon", w.id, ship.weapons, i) for i, w in enumerate(ship.weapons)]
        entries += [("drone", d.id, ship.drones, i) for i, d in enumerate(ship.drones)]
        entries += [
            ("weapon" if c in WEAPONS else "drone", c, run.cargo, i)
            for i, c in enumerate(run.cargo)
        ]
        entries += [("augment", a, ship.augments, i) for i, a in enumerate(ship.augments)]
        if not entries:
            theme.text(
                target,
                "Du besitzt nichts, was jemand haben wollte. Nieren zählen hier nicht. Noch nicht.",
                (FRAME.x + 44, FRAME.y + 190),
                24,
                theme.MUTED,
            )
        for n, (kind, item, holder, index) in enumerate(entries):
            row, column = divmod(n, 3)
            rect = pygame.Rect(FRAME.x + 40 + column * 338, FRAME.y + 168 + row * 136, 326, 126)
            ShipWindow.item_card(target, ui, rect, item)
            value = trade.sell_value(kind, item)
            if ui.button(
                pygame.Rect(rect.right - 160, rect.bottom - 42, 150, 34),
                f"Weg: +{value}",
                size=18,
                color=theme.YELLOW,
                sound="buy",
            ):
                holder.pop(index)
                ship.res.scrap += value
                ship.enforce_power()
                return
