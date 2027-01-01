"""Heads-up display of the ship screen: resources, crew, power, weapons and drones."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

import pygame

from src.core.crew import Crew
from src.core.ship import Drone, System, Weapon
from src.data.species import SKILLS
from src.data.systems import EVASION, MAIN_SYSTEMS, ODD_BAR_HINT, SHIELD_HINT, SUBSYSTEMS
from src.data.weapons import stats_text
from src.ui import theme
from src.ui.assets import crew_frame, icon, scaled
from src.ui.widgets import UI

if TYPE_CHECKING:
    from src.scenes.play import PlayScene

ABILITIES = ("teleporter", "cloaking", "hacking", "mind", "battery")
WEAPON_KEYS = (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4)
DRONE_KEYS = (pygame.K_5, pygame.K_6, pygame.K_7)
SYSTEM_KEYS = {
    "shields": pygame.K_a,
    "engines": pygame.K_s,
    "oxygen": pygame.K_d,
    "medbay": pygame.K_w,
}


class Hud:
    """Draws the interface around the ships and reports commands to the scene."""

    def __init__(self, scene: PlayScene) -> None:
        self.scene = scene
        self.shown_scrap = float(scene.run.ship.res.scrap)
        self.time = 0.0

    def update(self, dt: float) -> None:
        self.time += dt
        target = self.scene.run.ship.res.scrap
        self.shown_scrap += (target - self.shown_scrap) * min(1.0, dt * 7)
        if abs(target - self.shown_scrap) < 0.6:
            self.shown_scrap = target

    # --------------------------------------------------------------------- top
    def draw_top(self, target: pygame.Surface, ui: UI) -> None:
        run = self.scene.run
        ship = run.ship
        theme.panel(target, pygame.Rect(-10, -14, 474, 104), theme.PANEL, theme.LINE, 236)
        share = ship.hull / ship.hull_max
        color = theme.health_color(share)
        target.blit(icon("hull", 30, color), (14, 11))
        width = 372 / ship.hull_max
        for i in range(ship.hull_max):
            rect = pygame.Rect(round(52 + i * width), 12, max(3, round(width) - 2), 26)
            pygame.draw.rect(
                target, color if i < ship.hull else (40, 46, 66), rect, border_radius=2
            )
            if i < ship.hull:
                pygame.draw.rect(
                    target,
                    theme.mix(color, (255, 255, 255), 0.4),
                    (rect.x, rect.y, rect.width, 6),
                    border_radius=2,
                )
        if share <= 0.3 and math.sin(ui.time * 7) > 0:
            pygame.draw.rect(target, theme.RED, (48, 8, 380, 34), 3, border_radius=4)
        if ui.over(pygame.Rect(10, 6, 430, 36)):
            ui.tooltip(
                f"Hülle {ship.hull} / {ship.hull_max}",
                ["Bei null bist du Teil der Landschaft."],
            )
        self._shield_bubbles(target, ui)
        area = theme.text(target, f"{ship.evasion} %", (300, 63), 24, theme.TEXT, "head", "midleft")
        target.blit(icon("evasion", 24, theme.CYAN), (270, 51))
        if ui.over(area.inflate(70, 16)):
            engines = ship.effective("engines")
            ui.tooltip(
                "Ausweichen",
                [
                    f"Triebwerke: {EVASION[engines]} %, Cockpit liefert {ship.piloted:.0%}.",
                    "Pilot und Maschinist geben zusätzlich 5 bis 10 %.",
                ],
            )
        air = ship.oxygen_average
        area = theme.text(
            target, f"{air:.0f} %", (404, 63), 24, theme.health_color(air / 100), "head", "midleft"
        )
        target.blit(icon("oxygen", 24, theme.CYAN), (374, 51))
        if ui.over(area.inflate(70, 16)):
            ui.tooltip("Sauerstoff", ["Unter 6 % wird erstickt. Rote Räume haben keine Luft."])
        self._resources(target, ui)
        self._buttons(target, ui)

    def _shield_bubbles(self, target: pygame.Surface, ui: UI) -> None:
        ship = self.scene.run.ship
        target.blit(icon("shields", 28, theme.CYAN), (15, 49))
        slots = max(1, ship.shield_max, ship.level("shields") // 2)
        for i in range(slots):
            center = (66 + i * min(34, 140 // slots), 63)
            pygame.draw.circle(target, (32, 42, 70), center, 13)
            if i < ship.shields:
                pygame.draw.circle(target, (84, 164, 255), center, 13)
                pygame.draw.circle(target, (190, 226, 255), (center[0] - 4, center[1] - 4), 4)
            elif i == ship.shields and i < ship.shield_max and ship.shield_timer:
                sweep = ship.shield_timer / 2 * math.tau
                pygame.draw.arc(
                    target, (84, 164, 255), (center[0] - 13, center[1] - 13, 26, 26), 0, sweep, 4
                )
            pygame.draw.circle(
                target, (120, 160, 220) if i < ship.shield_max else (56, 66, 96), center, 13, 2
            )
        if ship.supershield:
            theme.text(
                target, f"+{ship.supershield}", (212, 63), 24, theme.GREEN, "title", "midleft"
            )
        if ui.over(pygame.Rect(12, 46, 240, 34)):
            ui.tooltip(
                "Schilde",
                [
                    "Jede Schicht fängt einen Schuss ab und lädt nach.",
                    "Raketen und Bomben ignorieren sie.",
                    "+" + SHIELD_HINT,
                    "+" + ODD_BAR_HINT,
                ],
            )

    def _resources(self, target: pygame.Surface, ui: UI) -> None:
        res = self.scene.run.ship.res
        theme.panel(target, pygame.Rect(474, -14, 436, 66), theme.PANEL, theme.LINE, 236)
        entries = (
            (
                "scrap",
                str(round(self.shown_scrap)),
                theme.YELLOW,
                "Schrott",
                "Die letzte Währung der Galaxis. Früher waren das Schiffe.",
            ),
            (
                "fuel",
                str(res.fuel),
                theme.ACCENT if res.fuel > 3 else theme.RED,
                "Treibstoff",
                "Jeder Sprung kostet eine Einheit. Ohne treibst du nur noch.",
            ),
            (
                "missiles",
                str(res.missiles),
                theme.TEXT,
                "Raketen",
                "Munition für Raketenwerfer und Bomben.",
            ),
            (
                "drone_parts",
                str(res.drone_parts),
                theme.TEXT,
                "Drohnenteile",
                "Für Drohnen und Hacking-Sonden.",
            ),
        )
        x = 492
        for i, (name, amount, color, title, hint) in enumerate(entries):
            rect = theme.label_icon(target, name, amount, (x, 25), 27, color)
            if ui.over(rect.inflate(16, 16)):
                ui.tooltip(title, [hint])
            x += 132 if i == 0 else 98

    def _buttons(self, target: pygame.Surface, ui: UI) -> None:
        scene, run = self.scene, self.scene.run
        ship = run.ship
        rect = pygame.Rect(922, 8, 246, 74)
        ready = run.can_jump
        color = theme.GREEN if ready and not run.in_fight else theme.ACCENT if ready else theme.LINE
        hovered = ui.hot(rect, "jump")
        glow = 0.25 + 0.12 * math.sin(ui.time * 4) if ready else 0.0
        theme.panel(
            target,
            rect,
            theme.mix(theme.PANEL_LIGHT, color, 0.45 if hovered and ready else glow),
            color,
            245,
        )
        if ship.jump_charge < 1:
            fill = pygame.Rect(rect.x + 10, rect.bottom - 15, rect.width - 20, 8)
            theme.bar(target, fill, ship.jump_charge, theme.CYAN)
        target.blit(
            icon("jump", 34, theme.TEXT if ready else theme.DIM), (rect.x + 18, rect.y + 16)
        )
        theme.text(
            target,
            "SPRUNG",
            (rect.x + 64, rect.y + 32),
            32,
            theme.TEXT if ready else theme.DIM,
            "title",
            "midleft",
        )
        if hovered:
            reason = (
                []
                if ready
                else ["!Der Antrieb lädt noch. Pilot und Triebwerke müssen einsatzbereit sein."]
            )
            ui.tooltip(
                "Sternenkarte und Sprung (M)",
                [
                    "Öffnet die Karte."
                    + (
                        " Mitten im Kampf zu fliehen ist keine Schande. Sterben schon eher."
                        if run.in_fight
                        else ""
                    ),
                    *reason,
                ],
            )
        if ui.click(rect) or ui.pressed(pygame.K_m, pygame.K_j):
            ui.audio.play("click")
            scene.open("map")
        x = 1180
        if ui.button(
            pygame.Rect(x, 8, 142, 46),
            "Schiff",
            symbol="repair",
            size=23,
            key=pygame.K_TAB,
            hint="Aufrüsten, Besatzung und Fracht (Tab)",
        ):
            scene.open("ship")
        x += 150
        if (
            run.shop
            and not run.in_fight
            and ui.button(
                pygame.Rect(x, 8, 142, 46),
                "Laden",
                symbol="shop",
                size=23,
                key=pygame.K_l,
                color=theme.GREEN,
                active=True,
                hint="Einkaufen (L)",
            )
        ):
            scene.open("shop")
        if ui.button(pygame.Rect(theme.WIDTH - 64, 8, 54, 46), "II", size=23, hint="Menü (Esc)"):
            scene.open("pause")

    # -------------------------------------------------------------------- crew
    def draw_crew(self, target: pygame.Surface, ui: UI) -> None:
        scene = self.scene
        members = scene.player_crew()
        y = 104
        for index, member in enumerate(members):
            rect = pygame.Rect(10, y, 206, 50)
            chosen = member in scene.selected
            hovered = ui.over(rect)
            away = member.aboard != "player"
            border = (
                theme.GREEN
                if chosen
                else theme.VIOLET
                if member.charmed > 0
                else theme.ACCENT
                if away
                else theme.LINE
            )
            fill = (
                theme.mix(theme.PANEL, theme.GREEN, 0.25)
                if chosen
                else theme.PANEL_LIGHT
                if hovered
                else theme.PANEL
            )
            theme.panel(target, rect, fill, border, 236, 8)
            target.blit(crew_frame(member.look, 0, 44), (rect.x + 4, rect.y + 3))
            name = member.name if len(member.name) <= 13 else member.name[:12] + "…"
            theme.text(target, name, (rect.x + 52, rect.y + 5), 20, theme.TEXT, "bold")
            theme.bar(
                target,
                pygame.Rect(rect.x + 52, rect.y + 32, 144, 9),
                member.hp / member.max_hp,
                theme.health_color(member.hp / member.max_hp),
            )
            if hovered:
                ui.tooltip(f"{member.name}, {member.species.name}", self.crew_lines(member))
                scene.hover_crew = member
            if ui.click(rect):
                scene.select(member, add=bool(pygame.key.get_mods() & pygame.KMOD_SHIFT))
            if index < 8 and ui.pressed(pygame.K_F1 + index):
                scene.select(member)
            y += 54
        y += 6
        half = 100
        if ui.button(
            pygame.Rect(10, y, half, 38),
            "Posten",
            size=19,
            hint="Alle zurück auf ihren Posten (Enter)",
            key=pygame.K_RETURN,
        ):
            scene.run.ship.return_to_stations()
        if ui.button(
            pygame.Rect(116, y, half, 38),
            "Merken",
            size=19,
            hint="Aktuelle Plätze als Posten speichern",
        ):
            scene.run.ship.save_stations()
            scene.toast("Posten gemerkt")
        y += 44
        if ui.button(
            pygame.Rect(10, y, half, 38),
            "Türen zu",
            size=19,
            hint="Alle Türen und Schleusen schließen (X)",
            key=pygame.K_x,
            sound="door",
        ):
            scene.run.ship.set_doors(False)
        if ui.button(
            pygame.Rect(116, y, half, 38),
            "Türen auf",
            size=19,
            hint="Alle Innentüren öffnen (Z)",
            key=pygame.K_z,
            sound="door",
        ):
            scene.run.ship.set_doors(True)

    @staticmethod
    def crew_lines(member: Crew) -> list[str]:
        action = {
            "man": "bedient die Konsole",
            "repair": "repariert",
            "extinguish": "löscht",
            "fight": "kämpft",
            "walk": "ist unterwegs",
            "stun": "schläft",
        }.get(member.action, "starrt ins Leere")
        lines = [
            f"{member.hp:.0f} / {member.max_hp:.0f} Leben, {action}",
            *("+" + p for p in member.species.perks),
        ]
        skills = [f"{SKILLS[s]} {member.level(s)}" for s in SKILLS if member.level(s)]
        if skills:
            lines.append("Erfahrung: " + ", ".join(skills))
        return lines

    # ------------------------------------------------------------------- power
    def draw_power(self, target: pygame.Surface, ui: UI) -> None:
        ship = self.scene.run.ship
        base = 1022
        tall = ship.reactor_total > 9 or any(s in ship.systems for s in ABILITIES)
        tall = tall or any(s.level > 6 for s in ship.systems.values())
        top = 806 if tall else 876
        theme.panel(target, pygame.Rect(6, top, 772, 1074 - top), theme.PANEL, theme.LINE, 236)
        total, free = ship.reactor_total, ship.power_free
        for i in range(total):
            column, row = divmod(i, 13)
            rect = pygame.Rect(20 + column * 28, base - 14 - row * 15, 24, 11)
            color = theme.GREEN if i < free else (44, 58, 62)
            if i >= total - ship.battery_power and i < free:
                color = theme.ACCENT
            pygame.draw.rect(target, color, rect, border_radius=2)
            pygame.draw.rect(
                target, theme.mix(color, (255, 255, 255), 0.25), rect, 1, border_radius=2
            )
        theme.text(
            target,
            f"{free}",
            (20 + (28 if total > 13 else 12), base + 22),
            28,
            theme.GREEN if free else theme.DIM,
            "title",
            "center",
        )
        if ui.over(pygame.Rect(14, 816, 60, 250)):
            ui.tooltip(
                f"Reaktor: {free} von {total} frei",
                [
                    "Linksklick auf ein System gibt Energie, Rechtsklick nimmt sie weg.",
                    "Mehr Energie gibt es unter »Schiff«.",
                ],
            )
        x = 90
        for system_id in MAIN_SYSTEMS:
            if system_id in ship.systems:
                self._system(target, ui, ship.systems[system_id], x, base)
                x += 54
        x = max(x + 10, 540)
        for system_id in SUBSYSTEMS:
            if system_id in ship.systems:
                self._system(target, ui, ship.systems[system_id], x, base)
                x += 54

    def _system(self, target: pygame.Surface, ui: UI, system: System, x: int, base: int) -> None:
        scene, ship = self.scene, self.scene.run.ship
        rect = pygame.Rect(x, base - 2, 48, 48)
        hovered = ui.hot(pygame.Rect(x, 860, 48, 210), system.id)
        color = theme.GREEN if system.effective else theme.MUTED
        if system.damage >= system.level:
            color = theme.RED
        elif system.damage:
            color = theme.ACCENT
        if system.ion:
            color = theme.ION
        if system.hacked > 0:
            color = theme.VIOLET
        pygame.draw.circle(
            target, theme.mix(theme.INK, color, 0.35 if hovered else 0.16), rect.center, 24
        )
        pygame.draw.circle(target, color, rect.center, 24, 2)
        target.blit(
            icon(system.id, 30, theme.mix(color, theme.TEXT, 0.35)), (rect.x + 9, rect.y + 9)
        )
        if system.ion:
            sweep = system.ion_timer / 5 * math.tau
            pygame.draw.arc(target, theme.TEXT, rect, 0, sweep, 4)
            theme.text(
                target,
                str(system.ion),
                (rect.right - 4, rect.y + 4),
                18,
                theme.TEXT,
                "title",
                "center",
            )
        for i in range(system.level):
            bar_rect = pygame.Rect(x + 7, base - 18 - i * 15, 34, 11)
            broken = i >= system.level - system.damage
            blocked = not broken and i >= system.level - system.damage - system.ion
            powered = i < (system.effective if system.subsystem else system.power + system.bonus)
            if broken:
                pygame.draw.rect(target, (70, 24, 32), bar_rect, border_radius=2)
                pygame.draw.rect(target, theme.RED, bar_rect, 2, border_radius=2)
                if i == system.level - system.damage and system.repair > 0:
                    pygame.draw.rect(
                        target,
                        theme.ACCENT,
                        (bar_rect.x, bar_rect.y, int(34 * system.repair), 11),
                        border_radius=2,
                    )
                continue
            tint = theme.GREEN if powered else (44, 58, 62)
            if system.subsystem and powered:
                tint = (150, 200, 220)
            elif powered and i < system.bonus:
                tint = theme.YELLOW
            if blocked:
                tint = theme.mix(theme.ION, theme.INK, 0.45)
            pygame.draw.rect(target, tint, bar_rect, border_radius=2)
            pygame.draw.rect(
                target, theme.mix(tint, (255, 255, 255), 0.3), bar_rect, 1, border_radius=2
            )
        if hovered:
            self._system_tooltip(ui, system)
            scene.hover_system = system.id
        if system.id in ABILITIES:
            self._ability(target, ui, system, x)
        if system.subsystem:
            return
        area = pygame.Rect(x, 860, 48, 210)
        key = SYSTEM_KEYS.get(system.id)
        mods = pygame.key.get_mods() & pygame.KMOD_SHIFT
        pressed = key is not None and ui.pressed(key)
        if ui.click(area) or (pressed and not mods):
            ui.audio.play("power_up" if ship.add_power(system.id) else "error", 0.6)
        elif ui.right_click(area) or pressed:
            ui.audio.play("power_down" if ship.remove_power(system.id) else "error", 0.6)

    def _system_tooltip(self, ui: UI, system: System) -> None:
        definition = system.definition
        lines = [definition.desc]
        level = min(system.effective, len(definition.levels))
        if level > 0 and definition.levels[level - 1] != "–":
            lines.append("+Jetzt: " + definition.levels[level - 1])
        if system.damage:
            lines.append(f"!Beschädigt: {system.damage} von {system.level}. Schick jemanden hin!")
        if system.ion:
            lines.append("!Durch Ionen blockiert.")
        if system.hacked > 0:
            lines.append("!Gehackt! Das System hört gerade auf jemand anderen.")
        if system.bonus:
            lines.append(f"+{system.bonus} Energie von Lumenauten.")
        ui.tooltip(f"{definition.name} (Stufe {system.level})", lines)

    def _ability(self, target: pygame.Surface, ui: UI, system: System, x: int) -> None:
        scene, battle = self.scene, self.scene.run.battle
        problem = battle.can_use("player", system.id)
        rect = pygame.Rect(x - 1, 814, 50, 42)
        armed = scene.mode == system.id
        attached = system.id == "hacking" and battle.hacks["player"]
        color = theme.GREEN if problem is None else theme.LINE
        fill = theme.mix(
            theme.PANEL_LIGHT, theme.GREEN, 0.6 if armed else 0.25 if problem is None else 0
        )
        theme.panel(target, rect, fill, color, 245, 8)
        label = {
            "teleporter": "LOS",
            "cloaking": "PST",
            "hacking": "PULS" if attached else "SONDE",
            "mind": "LALA",
            "battery": "+" + str(2 * system.level),
        }[system.id]
        if system.active > 0:
            label = f"{system.active:.0f}s"
        elif system.cooldown > 0:
            label = f"{system.cooldown:.0f}s"
        theme.text(
            target,
            label,
            rect.center,
            15 if len(label) > 4 else 18,
            theme.TEXT if problem is None else theme.DIM,
            "title",
            "center",
        )
        titles = {
            "teleporter": (
                "Teleportieren (T)",
                (
                    "Schickt alle im Teleporterraum in einen gegnerischen Raum. Klickst du auf "
                    "einen Raum mit eigenen Leuten, kommen sie zurück."
                ),
            ),
            "cloaking": ("Tarnen (C)", "+60 % Ausweichen, der Gegner lädt keine Waffen."),
            "hacking": (
                "Hacking (H)",
                "Erst Sonde an ein System schicken (kostet ein Drohnenteil), dann den Puls auslösen.",
            ),
            "mind": (
                "Gedankenkontrolle (G)",
                "Klicke danach auf ein gegnerisches Besatzungsmitglied.",
            ),
            "battery": ("Notbatterie (B)", "Gibt für 30 Sekunden zusätzliche Energie."),
        }
        if ui.over(rect):
            title, hint = titles[system.id]
            ui.tooltip(title, [hint] + (["!" + problem] if problem else []))
        keys = {
            "teleporter": pygame.K_t,
            "cloaking": pygame.K_c,
            "hacking": pygame.K_h,
            "mind": pygame.K_g,
            "battery": pygame.K_b,
        }
        if ui.click(rect) or ui.pressed(keys[system.id]):
            scene.use_ability(system.id, problem)

    # ----------------------------------------------------------------- weapons
    def draw_weapons(self, target: pygame.Surface, ui: UI) -> None:
        ship = self.scene.run.ship
        slots = ship.definition.weapon_slots
        theme.panel(
            target, pygame.Rect(786, 878, 16 + slots * 160, 196), theme.PANEL, theme.LINE, 236
        )
        theme.text(target, "WAFFEN", (802, 884), 18, theme.MUTED, "title")
        if self.scene.run.in_fight:
            battle = self.scene.run.battle
            loaded = sum(w.powered and w.ready and battle.has_target(w) for w in ship.weapons)
            aimed = sum(w.powered and battle.has_target(w) for w in ship.weapons)
            on = bool(ship.weapons) and all(w.autofire for w in ship.weapons)
            rect = pygame.Rect(786 + 16 + slots * 160 - 128, 883, 118, 24)
            if ui.button(
                rect.move(-136, 0),
                f"Feuer! {loaded}/{aimed}",
                size=16,
                active=loaded > 0,
                enabled=loaded > 0,
                color=theme.RED,
                key=pygame.K_f,
                hint="Alle geladenen Waffen mit Ziel feuern gleichzeitig (F). Eine einzelne: Umschalt und ihre Nummer",
            ):
                battle.salvo("player")
            if ui.button(
                rect,
                "Dauerfeuer",
                size=16,
                active=on,
                color=theme.YELLOW,
                key=pygame.K_v,
                hint="An: Jede Waffe feuert, sobald sie geladen ist. Aus: Alle laden und warten auf »Feuer!« (V)",
            ):
                for weapon in ship.weapons:
                    weapon.autofire = not on
        for i in range(slots):
            rect = pygame.Rect(796 + i * 160, 910, 150, 156)
            if i < len(ship.weapons):
                self._weapon(target, ui, ship.weapons[i], i, rect)
            else:
                pygame.draw.rect(target, (40, 50, 76), rect, 2, border_radius=6)
                theme.text(target, "leer", rect.center, 20, theme.DIM, "body", "center")

    def _weapon(
        self, target: pygame.Surface, ui: UI, weapon: Weapon, slot: int, rect: pygame.Rect
    ) -> None:
        scene, ship = self.scene, self.scene.run.ship
        definition = weapon.definition
        aiming = scene.mode == "weapon" and scene.weapon_slot == slot
        hovered = ui.hot(rect, f"weapon{slot}")
        color = theme.LINE
        if weapon.powered:
            color = theme.GREEN if weapon.ready else theme.ACCENT
        if aiming:
            color = theme.YELLOW
        theme.panel(
            target,
            rect,
            theme.mix(theme.PANEL_LIGHT, color, 0.3 if aiming or hovered else 0.1),
            color,
            245,
            10,
        )
        gun = scaled(f"weapons/{definition.kind}.png", 84, 38)
        if not weapon.powered:
            gun = gun.copy()
            gun.fill((110, 110, 126, 255), special_flags=pygame.BLEND_RGBA_MULT)
        target.blit(gun, (rect.x + 10, rect.y + 8))
        theme.text(
            target,
            str(slot + 1),
            (rect.right - 12, rect.y + 6),
            20,
            theme.MUTED,
            "title",
            "topright",
        )
        for i, line in enumerate(theme.wrap(definition.name, 17, 136, "bold")[:2]):
            theme.text(
                target,
                line,
                (rect.x + 10, rect.y + 52 + i * 20),
                17,
                theme.TEXT if weapon.powered else theme.DIM,
                "bold",
            )
        for i in range(definition.power):
            pip = pygame.Rect(rect.x + 10 + i * 17, rect.y + 98, 13, 13)
            pygame.draw.rect(
                target, theme.GREEN if weapon.powered else (52, 62, 84), pip, border_radius=3
            )
        if weapon.autofire:
            theme.text(
                target,
                "AUTO",
                (rect.right - 10, rect.y + 96),
                16,
                theme.YELLOW,
                "title",
                "topright",
            )
        gauge = pygame.Rect(rect.x + 10, rect.y + 120, 130, 13)
        if definition.charges > 1:
            each = 130 // definition.charges
            for i in range(definition.charges):
                share = (
                    1.0
                    if i < weapon.stored
                    else weapon.charge / weapon.cooldown
                    if i == weapon.stored
                    else 0.0
                )
                theme.bar(
                    target,
                    pygame.Rect(gauge.x + i * each, gauge.y, each - 4, 13),
                    share,
                    theme.GREEN if share >= 1 else theme.ACCENT,
                )
        else:
            theme.bar(
                target,
                gauge,
                1.0 if weapon.ready else weapon.charge / weapon.cooldown,
                theme.GREEN if weapon.ready else theme.ACCENT,
            )
        status, aimed = "aus", False
        if weapon.powered:
            aimed = scene.run.battle.has_target(weapon)
            left = f"{weapon.cooldown - weapon.charge:.0f} s"
            if weapon.ready:
                status = "Feuer bereit" if aimed else "bereit, kein Ziel"
            else:
                status = f"Ziel, {left}" if aimed else left
        theme.text(
            target,
            status,
            (rect.x + 10, rect.y + 134),
            16,
            theme.CYAN if aimed else theme.MUTED,
            "bold",
        )
        if hovered:
            hints = [
                "Linksklick: Energie an oder zielen",
                "Rechtsklick: Ziel löschen, dann abschalten",
                "Umschalt+Klick: nur diese feuern, Strg+Klick: Dauerfeuer",
            ]
            ui.tooltip(
                definition.name,
                [definition.desc, *("+" + s for s in stats_text(definition)), *hints],
                definition.color,
            )
        control = pygame.key.get_mods() & pygame.KMOD_CTRL
        shift = pygame.key.get_mods() & pygame.KMOD_SHIFT
        if hovered and ui.clicked and control:
            ui.clicked = False
            weapon.autofire = not weapon.autofire
            ui.audio.play("click")
        elif ui.click(rect) or ui.pressed(WEAPON_KEYS[slot]):
            if shift and weapon.powered:
                if not scene.run.battle.fire("player", slot):
                    scene.toast("Noch nicht geladen oder ohne Ziel")
            elif not weapon.powered:
                done = ship.toggle_weapon(weapon)
                ui.audio.play("power_up" if done else "error", 0.7)
                if not done:
                    scene.toast("Nicht genug Energie für diese Waffe")
            else:
                scene.aim(slot)
        elif ui.right_click(rect):
            if scene.mode == "weapon":
                scene.mode = ""
            elif scene.run.battle.has_target(weapon):
                weapon.clear_aim()
            elif weapon.powered:
                ship.toggle_weapon(weapon)
                ui.audio.play("power_down")

    # ------------------------------------------------------------------ drones
    def draw_drones(self, target: pygame.Surface, ui: UI) -> None:
        ship = self.scene.run.ship
        if "drones" not in ship.systems:
            return
        slots = ship.definition.drone_slots
        left = 786 + 16 + ship.definition.weapon_slots * 160 + 8
        width = min(148, (theme.WIDTH - left - 22) // slots - 8)
        theme.panel(
            target,
            pygame.Rect(left, 878, 16 + slots * (width + 8), 196),
            theme.PANEL,
            theme.LINE,
            236,
        )
        theme.text(target, "DROHNEN", (left + 14, 884), 18, theme.MUTED, "title")
        for i in range(slots):
            rect = pygame.Rect(left + 10 + i * (width + 8), 910, width, 156)
            if i < len(ship.drones):
                self._drone(target, ui, ship.drones[i], i, rect)
            else:
                pygame.draw.rect(target, (40, 50, 76), rect, 2, border_radius=6)
                theme.text(target, "leer", rect.center, 20, theme.DIM, "body", "center")

    def _drone(
        self, target: pygame.Surface, ui: UI, drone: Drone, slot: int, rect: pygame.Rect
    ) -> None:
        scene, definition = self.scene, drone.definition
        hovered = ui.hot(rect, f"drone{slot}")
        color = theme.GREEN if drone.powered else theme.LINE
        theme.panel(
            target,
            rect,
            theme.mix(theme.PANEL_LIGHT, color, 0.25 if hovered else 0.08),
            color,
            245,
            10,
        )
        if definition.kind in ("repair", "guard", "boarder"):
            target.blit(crew_frame("bot_" + definition.kind, 0, 46), (rect.x + 8, rect.y + 4))
        else:
            target.blit(scaled(f"drones/{definition.kind}.png", 44, 44), (rect.x + 8, rect.y + 5))
        theme.text(
            target,
            str(slot + 5),
            (rect.right - 12, rect.y + 6),
            20,
            theme.MUTED,
            "title",
            "topright",
        )
        for i, line in enumerate(theme.wrap(definition.name, 17, 136, "bold")[:2]):
            theme.text(target, line, (rect.x + 10, rect.y + 52 + i * 20), 18, theme.TEXT, "bold")
        for i in range(definition.power):
            pip = pygame.Rect(rect.x + 10 + i * 17, rect.y + 98, 13, 13)
            pygame.draw.rect(
                target, theme.GREEN if drone.powered else (52, 62, 84), pip, border_radius=3
            )
        status = "fliegt" if drone.powered else "pausiert" if drone.deployed else "Hangar"
        if drone.dead > 0:
            status = f"Reparatur {drone.dead:.0f} s"
        theme.text(target, status, (rect.x + 10, rect.y + 126), 17, theme.MUTED, "bold")
        if hovered:
            ui.tooltip(
                definition.name,
                [definition.desc, f"+{definition.power} Energie, ein Drohnenteil pro Start"],
            )
        if ui.click(rect) or ui.pressed(DRONE_KEYS[slot]):
            problem = scene.run.battle.deploy_drone("player", slot)
            ui.audio.play(
                "error" if problem else "power_up" if drone.powered else "power_down", 0.7
            )
            if problem:
                scene.toast(problem)
        elif ui.right_click(rect) and drone.powered:
            scene.run.battle.deploy_drone("player", slot)

    # ------------------------------------------------------------------- enemy
    def draw_enemy(self, target: pygame.Surface, ui: UI) -> None:
        """Name, hull and shields in the corner, weapons below the ship. Gone once the fight is over."""
        run = self.scene.run
        enemy, view = run.battle.enemy, self.scene.enemy_view
        if enemy is None or view is None or run.battle.result is not None:
            return
        right = theme.WIDTH - 14
        title = theme.wrap(enemy.name, 25, 640, "title")[0]
        boss = run.boss_active or bool(run.guard)
        name = theme.text(
            target,
            title,
            (right, 62),
            25,
            theme.RED if boss else theme.TEXT,
            "title",
            "topright",
            True,
        )
        if rank := run.enemy_rank():
            tag = theme.render(rank, 19, theme.INK if boss else theme.MUTED, "title")
            box = tag.get_rect(midright=(name.left - 26, name.centery)).inflate(20, 8)
            theme.panel(
                target,
                box,
                theme.RED if boss else theme.PANEL,
                theme.RED if boss else theme.LINE,
                255,
                6,
            )
            target.blit(tag, tag.get_rect(center=box.center))
        color = theme.health_color(enemy.hull / enemy.hull_max)
        width = min(20, 400 / enemy.hull_max)
        left = right - enemy.hull_max * width
        for i in range(enemy.hull_max):
            cell = pygame.Rect(round(left + i * width), 98, max(3, round(width) - 2), 14)
            pygame.draw.rect(
                target, color if i < enemy.hull else (46, 40, 54), cell, border_radius=2
            )
        for i in range(max(enemy.shield_max, enemy.level("shields") // 2)):
            center = (right - 12 - i * 28, 132)
            pygame.draw.circle(
                target, (84, 164, 255) if i < enemy.shields else (32, 42, 70), center, 11
            )
            pygame.draw.circle(target, (120, 160, 220), center, 11, 2)
        if enemy.supershield:
            theme.text(
                target,
                f"+{enemy.supershield}",
                (right - 130, 132),
                22,
                theme.GREEN,
                "title",
                "midright",
            )
        if self.scene.sensor_level >= 2:
            self._enemy_weapons(target, ui, round(view.center[0]))
        if run.battle.enemy_jump is not None and run.in_fight:
            theme.text(
                target,
                f"Gegner flieht in {max(0, run.battle.enemy_jump):.0f} s",
                (right, 150),
                22,
                theme.ACCENT,
                "title",
                "topright",
                True,
            )

    def _enemy_weapons(self, target: pygame.Surface, ui: UI, middle: int) -> None:
        enemy = self.scene.run.battle.enemy
        if enemy is None:
            return
        count = len(enemy.weapons)
        width = min(172, 690 // max(1, count) - 8)
        left = min(middle - count * (width + 8) // 2, theme.WIDTH - 6 - count * (width + 8))
        for i, weapon in enumerate(enemy.weapons):
            rect = pygame.Rect(left + i * (width + 8), 812, width, 48)
            theme.panel(
                target,
                rect,
                theme.PANEL,
                weapon.definition.color if weapon.powered else theme.LINE,
                235,
                7,
            )
            name = weapon.definition.name
            while (
                theme.render(name, 16, theme.TEXT, "bold").get_width() > width - 16
                and len(name) > 3
            ):
                name = name[:-2].rstrip("… ") + "…"
            theme.text(
                target,
                name,
                (rect.x + 8, rect.y + 5),
                16,
                theme.TEXT if weapon.powered else theme.DIM,
                "bold",
            )
            if self.scene.sensor_level >= 3:
                share = 1.0 if weapon.ready else weapon.charge / weapon.cooldown
                theme.bar(
                    target, pygame.Rect(rect.x + 8, rect.y + 30, width - 16, 9), share, theme.RED
                )
            if ui.over(rect):
                ui.tooltip(
                    weapon.definition.name,
                    [weapon.definition.desc, *("+" + s for s in stats_text(weapon.definition))],
                )
