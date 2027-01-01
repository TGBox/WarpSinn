"""The main screen: both ships, the simulation and every command of the player."""

from __future__ import annotations

import math
import random
from typing import TYPE_CHECKING

import pygame

from src.core.battle import Battle, Effect
from src.core.crew import Crew
from src.core.defs import WeaponDef
from src.core.run import Run
from src.core.ship import Notice, Ship
from src.data.sectors import HAZARD_TEXT
from src.data.ships import PLAYER_SHIPS
from src.data.systems import GUN_CREW_HINT, ODD_BAR_HINT, SHIELD_HINT
from src.scenes.base import Scene
from src.scenes.event_window import EventWindow
from src.scenes.hud import Hud
from src.scenes.map_window import MapWindow
from src.scenes.pause_window import PauseWindow
from src.scenes.ship_window import ShipWindow
from src.scenes.shop_window import ShopWindow
from src.scenes.tutorial import Tutorial
from src.ui import theme
from src.ui.assets import add_glow, backdrop, icon, rocket
from src.ui.effects import Effects
from src.ui.ship_view import ShipView
from src.ui.widgets import UI

if TYPE_CHECKING:
    from src.main import Game

CREW_LIST = 224  # the ships start right of the crew list


def battlefield() -> pygame.Rect:
    """Area between the crew list, the top bar and the control panels."""
    return pygame.Rect(CREW_LIST, 90, theme.WIDTH - CREW_LIST - 6, 712)


def place_ship(ship: Ship, mirrored: bool) -> tuple[tuple[int, int], int]:
    """Center and cell size of a ship. Both keep to their edge of the screen."""
    area = battlefield()
    spread = area.width / 1690
    wide, high = ship.layout.width + 4.8, ship.layout.height + 4.0
    cell = int(min(56, 44 * spread, 0.44 * area.width / wide, 600 / high))
    edge = (wide * cell) / 2 + 0.05 * (theme.WIDTH - theme.BASE_WIDTH)
    return (round(area.right - edge), 478) if mirrored else (round(area.x + edge), 448), cell


PAUSE_LINES = (
    "Der Tod wartet kurz",
    "Zeit eingefroren. Die Leichen auch.",
    "Letzte Gelegenheit für letzte Worte",
    "Das Universum hält den Atem an",
    "Pause. Niemand stirbt. Genieß es.",
    "Das Sterben wird gleich fortgesetzt",
)


class PlayScene(Scene):
    """Runs one campaign."""

    def __init__(self, app: Game, run: Run) -> None:
        super().__init__(app)
        self.run = run
        self.rng = random.Random()
        self.effects = Effects()
        self.hud = Hud(self)
        self.player_view = ShipView(run.ship, *place_ship(run.ship, False))
        self.canvas_width = theme.WIDTH
        self.enemy_view: ShipView | None = None
        self.battle: Battle | None = None
        self.paused = False
        self.pause_line = PAUSE_LINES[0]
        self.fast = False
        self.mode = ""  # weapon, teleporter, hacking, mind
        self.weapon_slot = 0
        self.beam_start: tuple[float, float] | None = None
        self.selected: list[Crew] = []
        self.hover_crew: Crew | None = None
        self.hover_system = ""
        self.drag_from: tuple[int, int] | None = None
        self.toasts: list[list] = []
        self.window: MapWindow | ShipWindow | ShopWindow | PauseWindow | None = None
        self.event_window = EventWindow(self)
        self.tutorial = Tutorial(self)
        self.warp = 0.0
        self.end_delay = 0.0
        self.wreck_time = 0.0
        self.theme_name = "a"
        self._sector = run.sector_index
        self._saved_jumps = -1
        self._sync_battle()

    # ------------------------------------------------------------------ helpers
    @property
    def sensor_level(self) -> int:
        level = self.run.ship.effective("sensors")
        return 0 if self.run.battle.hazard == "nebula" else level

    def player_crew(self) -> list[Crew]:
        crew = [c for c in self.run.ship.crew if c.side == "player" and not c.from_drone]
        if self.run.battle.enemy:
            crew += [
                c for c in self.run.battle.enemy.crew if c.side == "player" and not c.from_drone
            ]
        return sorted(crew, key=lambda c: c.name)

    def toast(self, message: str, color: tuple[int, int, int] = theme.TEXT) -> None:
        if not any(t[0] == message for t in self.toasts):
            self.toasts.append([message, 3.2, color])
            self.toasts = self.toasts[-4:]

    def open(self, name: str) -> None:
        self.mode = ""
        self.toasts = []
        if name == "map":
            self.window = MapWindow(self)
        elif name == "ship":
            self.window = ShipWindow(self)
        elif name == "shop" and self.run.shop:
            self.window = ShopWindow(self)
        elif name == "pause":
            self.window = PauseWindow(self)

    def select(self, member: Crew, add: bool = False) -> None:
        if member.fights_for != "player":
            self.toast(f"{member.name} gehorcht gerade jemand anderem")
            return
        if add:
            self.selected = [c for c in self.selected if c is not member] + [member]
        else:
            self.selected = [member]
        self.app.audio.play("click", 0.6)

    def aim(self, slot: int) -> None:
        if not self.run.in_fight:
            self.toast("Kein Gegner da. Nur die Leere, und die blutet nicht.")
            return
        self.mode, self.weapon_slot, self.beam_start = "weapon", slot, None
        self.app.audio.play("click", 0.6)

    def use_ability(self, system_id: str, problem: str | None) -> None:
        battle = self.run.battle
        audio = self.app.audio
        if problem:
            self.toast(problem)
            audio.play("error", 0.6)
            return
        if system_id == "cloaking":
            battle.use_cloak("player")
        elif system_id == "battery":
            battle.use_battery("player")
            audio.play("power_up")
        elif system_id == "hacking" and battle.hacks["player"]:
            message = battle.pulse_hack("player")
            if message:
                self.toast(message)
        else:
            self.mode = "" if self.mode == system_id else system_id
            audio.play("click")

    # ------------------------------------------------------------------- update
    def _fit_ships(self) -> None:
        """Moves the ships when the window got another ratio."""
        if self.canvas_width == theme.WIDTH:
            return
        self.canvas_width = theme.WIDTH
        for view in (self.player_view, self.enemy_view):
            if view:
                view.place(*place_ship(view.ship, view.mirrored))
        self.beam_start = self.drag_from = None

    def _sync_battle(self) -> None:
        """Creates views when a new battle object appears."""
        if self.battle is self.run.battle:
            return
        self.battle = self.run.battle
        self.mode, self.beam_start = "", None
        enemy = self.battle.enemy
        self.wreck_time = 0.0
        if enemy is None:
            self.enemy_view = None
            return
        self.enemy_view = ShipView(enemy, *place_ship(enemy, True), mirrored=True)
        self.theme_name = "b" if self.run.sector_index % 2 == 0 else "a"
        if self.app.profile.settings["auto_pause"]:
            self.set_pause(True)

    def set_pause(self, value: bool) -> None:
        self.paused = value
        if value:
            self.pause_line = self.rng.choice(PAUSE_LINES)

    @property
    def event_visible(self) -> bool:
        """Events wait until the enemy has finished exploding."""
        return self.run.view is not None and (
            self.run.battle.result is None or self.wreck_time > 1.1
        )

    @property
    def frozen(self) -> bool:
        return self.paused or self.window is not None or self.run.view is not None

    def update(self, dt: float) -> None:
        run = self.run
        self._sync_battle()
        if not self.frozen and self.warp <= 0 and run.over is None:
            steps = 2 if self.fast else 1
            for _ in range(steps):
                run.update(min(dt, 0.05))
        self._collect()
        self._sync_battle()
        self._music()
        moving = 0.0 if self.paused and not self.window else dt
        self.effects.update(moving if self.frozen and self.paused else dt)
        self.player_view.update(moving if self.paused else dt)
        self.player_view.smoke(self.effects, moving)
        if self.enemy_view:
            self.enemy_view.update(moving if self.paused else dt)
            self._wreck(dt)
        self.hud.update(dt)
        self.tutorial.update(dt)
        for item in self.toasts:
            item[1] -= dt
        self.toasts = [t for t in self.toasts if t[1] > 0]
        self.selected = [
            c
            for c in self.selected
            if not c.dead and c.fights_for == "player" and c in self.player_crew()
        ]
        if self.warp > 0:
            self.warp = max(0.0, self.warp - dt)
        self._check_progress(dt)

    def _wreck(self, dt: float) -> None:
        """Lets a destroyed enemy burst apart before it disappears."""
        view = self.enemy_view
        if view is None or self.run.battle.result is None:
            return
        self.wreck_time += dt
        if self.run.battle.result == "destroyed":
            view.fade = max(0.0, 1 - self.wreck_time / 0.9)
            if self.wreck_time < 1.0 and self.rng.random() < dt * 14:
                room = self.rng.choice(view.ship.layout.rooms)
                self.effects.explosion(view.to_screen(room.center), 0.7)
        else:
            view.fade = max(0.0, 1 - self.wreck_time / 0.6)

    def _music(self) -> None:
        run = self.run
        if (run.boss_active or run.guard) and run.in_fight:
            self.app.audio.music("boss", 1.0)
        else:
            self.app.audio.music(self.theme_name, 1.0 if run.in_fight else 0.0)

    def _check_progress(self, dt: float) -> None:
        run = self.run
        for ship_id in self.app.profile.absorb(run):
            self.toast(f"Neues Schiff im Hangar: {PLAYER_SHIPS[ship_id].name}", theme.YELLOW)
            self.app.audio.play("levelup")
        for award in self.app.profile.honor(run):
            self.toast(f"Auszeichnung: {award.name}", theme.YELLOW)
            self.app.audio.play("levelup")
        if run.over:
            self.end_delay += dt
            if self.end_delay > (2.6 if run.over == "victory" else 2.2):
                from src.scenes.result import ResultScene

                self.app.switch(ResultScene(self.app, run))
            return
        if (
            run.tally.jumps != self._saved_jumps
            and not run.in_fight
            and run.view is None
            and self.window is None
        ):
            self._saved_jumps = run.tally.jumps
            self.app.profile.save_run(run)

    def after_jump(self) -> None:
        """Visual transition after a jump."""
        self.warp = 0.9
        self.window = None
        self.selected = []
        self.fast = False
        self.app.audio.play("jump")
        self._sync_battle()

    def leave(self) -> None:
        if self.run.over is None and not self.run.in_fight and self.run.view is None:
            self.app.profile.save_run(self.run)

    # ------------------------------------------------------------ battle effects
    def _view(self, side: str) -> ShipView | None:
        return self.player_view if side == "player" else self.enemy_view

    def _collect(self) -> None:
        effects, notices = self.run.collect()
        for effect in effects:
            self._show_effect(effect)
        for notice in notices:
            self._show_notice(notice)

    def _show_effect(self, effect: Effect) -> None:
        audio, fx = self.app.audio, self.effects
        view = self._view(effect.side)
        if view is None:
            return
        pos = view.to_screen(effect.pos)
        pan = -0.35 if effect.side == "player" else 0.35
        kind = effect.kind
        if kind.startswith("launch_"):
            name = kind.removeprefix("launch_")
            audio.play(
                {
                    "laser": "laser",
                    "ion": "ion",
                    "missile": "missile",
                    "bomb": "bomb",
                    "flak": "flak",
                }.get(name, "laser"),
                0.6,
                pan,
            )
        elif kind == "fire_beam":
            audio.play("beam", 0.7, pan)
        elif kind == "shield_hit" or kind == "supershield_hit" or kind == "beam_blocked":
            view.shield_flash = 1.0
            audio.play("shield", 0.45, pan)
            fx.burst(self._shield_point(view, pos), (120, 190, 255), 10, 150, 0.4, 8)
        elif kind == "hit":
            power = 0.5 + 0.35 * effect.value
            if effect.value:
                fx.explosion(pos, min(1.3, power))
                fx.floater(
                    f"-{effect.value:.0f}",
                    (pos[0], pos[1] - 20),
                    theme.RED if effect.side == "player" else theme.YELLOW,
                    32,
                )
                audio.play("hit", min(1.0, 0.5 + 0.2 * effect.value), pan)
                if effect.side == "player" and self.app.profile.settings["shake"]:
                    fx.flash, fx.flash_color = 0.12 * effect.value, (255, 60, 40)
            else:
                fx.burst(pos, effect.color, 14, 150, 0.6, 14)
                audio.play("ion", 0.4, pan)
        elif kind == "miss":
            fx.floater("Daneben!", pos, theme.CYAN, 24)
            audio.play("miss", 0.5, pan)
        elif kind == "explosion":
            for _ in range(5):
                fx.explosion(
                    (pos[0] + self.rng.uniform(-90, 90), pos[1] + self.rng.uniform(-60, 60)), 1.4
                )
            fx.flash, fx.flash_color = 0.7, (255, 220, 170)
            fx.confetti(pos, 26)
            audio.play("explosion")
        elif kind == "teleport":
            for i in range(14):
                fx.emit(
                    pos[0] + self.rng.uniform(-16, 16),
                    pos[1] + 18,
                    0,
                    -90 - i * 8,
                    0.7,
                    9,
                    (110, 230, 255),
                )
            audio.play("teleport", 0.6, pan)
        elif kind in ("intercept",):
            fx.floater(effect.text, pos, theme.GREEN, 20)
            fx.burst(pos, (160, 255, 170), 10, 140, 0.4, 8)
            audio.play("flak", 0.4)
        elif kind == "weapon_ready" and effect.side == "player":
            audio.play("ready", 0.35)
        elif kind == "no_ammo" and effect.side == "player":
            self.toast("Keine Raketen mehr. Beten ist noch auf Lager.")
            audio.play("error")
        elif kind == "flare":
            fx.flash, fx.flash_color = 0.6, (255, 170, 60)
            audio.play("fire")
        elif kind == "pulse":
            fx.flash, fx.flash_color = 0.5, (90, 170, 255)
            audio.play("ion")
        elif kind == "jump_ready" and self.run.in_fight:
            self.toast("Sprungantrieb bereit", theme.GREEN)
            audio.play("ready")
        elif kind == "cloak":
            fx.ring(view.to_screen((view.width / 2, view.height / 2)), 300, (90, 160, 255), 0.8)
            audio.play("cloak", 0.7, pan)
        elif kind in ("hack", "hack_attached"):
            fx.floater(effect.text, pos, theme.VIOLET, 22)
            audio.play("hack", 0.6, pan)
        elif kind == "mind":
            for i in range(6):
                fx.floater("psst …", (pos[0] + i * 9 - 27, pos[1] - i * 5), theme.VIOLET, 18)
            audio.play("mind", 0.7, pan)
        elif kind == "enemy_fleeing":
            self.toast(effect.text, theme.ACCENT)
            audio.play("alarm", 0.5)
        elif kind == "board":
            fx.explosion(pos, 0.7)
            audio.play("hit", 0.7, pan)
        elif effect.text:
            fx.floater(effect.text, pos, theme.GREEN, 22)

    def _shield_point(self, view: ShipView, pos: tuple[float, float]) -> tuple[float, float]:
        source = (theme.WIDTH, pos[1]) if view is self.player_view else (0, pos[1])
        share = view.shield_share(source, pos)
        return source[0] + (pos[0] - source[0]) * share, pos[1]

    def _show_notice(self, notice: Notice) -> None:
        audio, fx = self.app.audio, self.effects
        view = self._view(notice.side)
        if view is None:
            return
        pos = view.to_screen(notice.pos) if notice.pos else view.to_screen((view.width / 2, 0))
        mine = notice.side == "player"
        if notice.kind == "death":
            fx.burst(pos, (220, 220, 240), 16, 110, 0.9, 12, "smoke")
            audio.play("death", 0.7 if notice.value else 0.4)
            if notice.value:
                self.toast(
                    f"{notice.text} ist gestorben. Die Koje ist noch warm.",
                    theme.RED,
                )
        elif notice.kind == "levelup" and mine:
            fx.floater("Beförderung!", pos, theme.YELLOW, 22)
            audio.play("levelup", 0.5)
        elif notice.kind == "system_down":
            fx.floater(f"{notice.text} ausgefallen!", pos, theme.RED if mine else theme.YELLOW, 22)
            if mine:
                audio.play("alarm", 0.6)
        elif notice.kind == "repaired" and mine:
            fx.floater("Repariert", pos, theme.GREEN, 20)
            audio.play("repair", 0.4)
        elif notice.kind in ("plating", "resist"):
            fx.floater(notice.text, pos, theme.CYAN, 22)
        elif notice.kind == "drone_lost":
            fx.explosion(pos, 0.5)

    # --------------------------------------------------------------------- draw
    def visible_rooms(self, side: str) -> set[int]:
        """Rooms the player can currently look into."""
        run = self.run
        ship = run.ship if side == "player" else run.battle.enemy
        if ship is None:
            return set()
        everything = {r.id for r in ship.layout.rooms}
        needed = 1 if side == "player" else 2
        if self.sensor_level >= needed:
            return everything
        seen = {ship.layout.cell_room[c.cell] for c in ship.crew if c.side == "player"}
        if side == "player" and any(c.species.telepathic for c in ship.own_crew):
            for room in list(seen):
                seen.update(ship.layout.neighbours(room))
        return seen

    def senses_life(self) -> bool:
        ship = self.run.ship
        return bool(ship.augment("lifeforms")) or any(c.species.telepathic for c in ship.own_crew)

    def draw(self, target: pygame.Surface, ui: UI) -> None:
        run = self.run
        self._fit_ships()
        self.hover_crew, self.hover_system = None, ""
        blocked = (
            self.window is not None or run.view is not None or run.over is not None or self.warp > 0
        )
        ui.enabled = not blocked
        # The hint lies on top of the ships, so it gets the pointer first (unless a selection frame is being drawn).
        hint = None if blocked or self.drag_from else self.tutorial.rect
        with ui.covered_by(hint):
            self._backdrop(target)
            self._scenery(target)
            self._ships(target, ui)
            self._shots(target)
            self.effects.draw(target)
            # banter is for the quiet moments, in a fight it would cover the ships
            if not self.run.in_fight:
                self.player_view.draw_barks(target, self.visible_rooms("player"))
            self.hud.draw_top(target, ui)
            self.hud.draw_crew(target, ui)
            self.hud.draw_power(target, ui)
            self.hud.draw_weapons(target, ui)
            self.hud.draw_drones(target, ui)
            self._status(target)
            self._warnings(target)
            if not blocked:
                self._commands(target, ui)
        if not blocked:
            self.tutorial.draw(target, ui)
        ui.enabled = True
        if self.warp > 0:
            self._draw_warp(target)
        elif run.over:
            self._draw_ending(target)
        elif self.event_visible:
            target.blit(theme.veil(110), (0, 0))
            with ui.centered(target) as middle:
                self.event_window.draw(middle, ui)
        elif self.window is not None and run.view is None:
            target.blit(theme.veil(150), (0, 0))
            if ui.pressed(pygame.K_ESCAPE):
                self.window = None
            else:
                with ui.centered(target) as middle:
                    self.window.draw(middle, ui)

    def _backdrop(self, target: pygame.Surface) -> None:
        target.blit(backdrop(self.run.sector.backdrop, theme.WIDTH), (0, 0))

    def _scenery(self, target: pygame.Surface) -> None:
        """Weather of the current beacon."""
        hazard = self.run.battle.hazard
        time = self.player_view.time
        if hazard == "sun":
            for i in range(4):
                add_glow(
                    target,
                    (theme.WIDTH * 0.62, -120),
                    620 - i * 120 + 14 * math.sin(time + i),
                    (120, 54, 14),
                )
        elif hazard in ("nebula", "ion_storm"):
            for i in range(7):
                x = (i * 353 + time * (14 + i * 3)) % (theme.WIDTH + 700) - 350
                color = (58, 26, 84) if hazard == "nebula" else (24, 44, 96)
                add_glow(target, (x, 200 + (i * 211) % 680), 330, color)
            if hazard == "ion_storm" and self.rng.random() < 0.02:
                self.effects.flash, self.effects.flash_color = 0.25, (120, 150, 255)
        elif hazard == "asteroids":
            for i in range(16):
                speed = 40 + i * 17 % 90
                x = theme.WIDTH + 80 - (i * 271 + time * speed) % (theme.WIDTH + 160)
                y = (i * 157) % 860 + 40
                self._rock(target, (x, y), 8 + i * 7 % 22, i + time * 0.4, (86, 76, 70))
        elif hazard == "pulsar":
            pulse = max(0.0, math.sin(time * 5)) ** 6
            add_glow(target, (theme.WIDTH * 0.62, 60), 160 + 160 * pulse, (70, 110, 190))

    @staticmethod
    def _rock(
        target: pygame.Surface,
        pos: tuple[float, float],
        size: float,
        angle: float,
        color: tuple[int, int, int],
    ) -> None:
        points = []
        for i in range(9):
            radius = size * (0.75 + 0.25 * math.sin(i * 2.3 + size))
            a = angle + i / 9 * math.tau
            points.append((pos[0] + math.cos(a) * radius, pos[1] + math.sin(a) * radius))
        pygame.draw.polygon(target, color, points)
        pygame.draw.polygon(target, theme.mix(color, (0, 0, 0), 0.5), points, 2)
        pygame.draw.circle(
            target,
            theme.mix(color, (255, 255, 255), 0.25),
            (pos[0] - size * 0.25, pos[1] - size * 0.3),
            size * 0.22,
        )

    def _ships(self, target: pygame.Surface, ui: UI) -> None:
        run = self.run
        view = self.player_view
        view.ship = run.ship
        hover = view.room_at(ui.mouse) if ui.enabled else None
        order = hover if self.selected and self.mode == "" else None
        view.fade = 0.45 if run.ship.cloaked > 0 else 1.0
        view.draw_shields(target)
        view.draw_hull(target)
        visible = self.visible_rooms("player")
        view.draw_interior(target, visible, order, theme.GREEN)
        self._order_markers(target, view)
        view.draw_crew(target, visible, self.selected)
        enemy = self.enemy_view
        if enemy is None:
            view.draw_drones(target, None)
            return
        self.hud.draw_enemy(target, ui)
        if enemy.fade > 0.02:
            if run.battle.result is None:
                enemy.fade = 0.4 if enemy.ship.cloaked > 0 else 1.0
            aimed = enemy.room_at(ui.mouse) if ui.enabled and (self.mode or self.selected) else None
            if run.battle.result is None:
                enemy.draw_shields(target)
            enemy.draw_hull(target)
            if enemy.fade > 0.35:
                seen = self.visible_rooms("enemy")
                enemy.draw_interior(target, seen, aimed, theme.RED)
                enemy.draw_crew(target, seen, self.selected, self.senses_life())
                self._target_markers(target, enemy)
        if run.battle.result is None:
            enemy.draw_drones(target, view)
        view.draw_drones(target, enemy)

    def _order_markers(self, target: pygame.Surface, view: ShipView) -> None:
        for member in view.ship.crew:
            if member.target and member.side == "player":
                x, y = view.to_screen((member.target[0] + 0.5, member.target[1] + 0.5))
                size = 10 + 2 * math.sin(view.time * 8)
                pygame.draw.circle(target, theme.GREEN, (x, y), size, 2)

    def _target_markers(self, target: pygame.Surface, enemy: ShipView) -> None:
        for slot, weapon in enumerate(self.run.ship.weapons):
            color = weapon.definition.color
            if weapon.target_room is not None:
                spot = weapon.target_point or enemy.ship.layout.rooms[weapon.target_room].center
                self._crosshair(target, enemy, weapon.definition, enemy.to_screen(spot))
                x, y = enemy.to_screen(spot)
                angle = math.radians(-45 + slot * 90)  # numbers stay apart on a shared spot
                label = (x + math.cos(angle) * 20, y + math.sin(angle) * 20)
                theme.text(target, str(slot + 1), label, 18, color, "title", "center", True)
            elif weapon.beam:
                a, b = (
                    enemy.to_screen(p)
                    for p in self.run.battle.beam_path(weapon.definition, *weapon.beam)
                )
                pygame.draw.line(target, color, a, b, 3)
                pygame.draw.circle(target, color, a, 6)
                theme.text(
                    target, str(slot + 1), (a[0], a[1] - 16), 18, color, "title", "center", True
                )

    @staticmethod
    def _crosshair(
        target: pygame.Surface,
        enemy: ShipView,
        definition: WeaponDef,
        spot: tuple[float, float],
    ) -> None:
        """Exact aim point, with a ring for the spread or the blast of the weapon."""
        color = definition.color
        x, y = spot
        radius = (definition.spread or definition.blast) * enemy.cell
        if radius:
            disc = pygame.Surface((radius * 2 + 4, radius * 2 + 4), pygame.SRCALPHA)
            middle = (radius + 2, radius + 2)
            pygame.draw.circle(disc, (*color, 46), middle, radius)
            pygame.draw.circle(disc, (*color, 170), middle, radius, 2)
            target.blit(disc, (x - radius - 2, y - radius - 2))
        for width, shade in ((5, (10, 8, 16)), (2, color)):
            pygame.draw.circle(target, shade, (x, y), 9, width)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                pygame.draw.line(
                    target, shade, (x + dx * 6, y + dy * 6), (x + dx * 14, y + dy * 14), width
                )
        pygame.draw.circle(target, (255, 255, 255), (x, y), 2)

    def _reach(self, target: pygame.Surface, enemy: ShipView, definition: WeaponDef) -> None:
        """Darkens everything the chosen weapon cannot aim at and draws the limit."""
        if not definition.reach:
            return
        x, y = enemy.to_screen((enemy.width, enemy.height / 2))
        radius = definition.reach * enemy.width * enemy.cell
        for room in enemy.ship.layout.rooms:
            rect = enemy.room_rect(room)
            shade = pygame.Surface(rect.size, pygame.SRCALPHA)
            shade.fill((8, 6, 14, 190))
            for i in range(0, rect.w + rect.h, 18):
                pygame.draw.line(shade, (*theme.DIM, 150), (i, 0), (i - rect.h, rect.h), 2)
            pygame.draw.circle(shade, (0, 0, 0, 0), (x - rect.x, y - rect.y), radius)
            target.blit(shade, rect)
        for i in range(-30, 31):  # dashed arc, the bow of the enemy points left
            angle = i * 0.045
            spot = (x + math.cos(angle) * radius, y + math.sin(angle) * radius)
            if abs(spot[1] - y) < (enemy.height / 2 + 0.8) * enemy.cell:
                pygame.draw.circle(target, definition.color, spot, 3)

    def _shots(self, target: pygame.Surface) -> None:
        battle = self.run.battle
        for shot in battle.projectiles:
            if not shot.launched:
                continue
            source_view, goal_view = (
                self._view(shot.side),
                self._view("enemy" if shot.side == "player" else "player"),
            )
            if goal_view is None:
                continue
            goal = goal_view.to_screen(shot.target)
            if shot.source == "hazard":
                side = 1 if goal_view is self.player_view else -1
                start = (
                    goal[0] + side * 500 * math.cos(shot.seed * 2 - 1),
                    -40 if shot.seed < 0.5 else 1100,
                )
            elif shot.source == "drone" and source_view:
                start = source_view.drone_position(shot.slot, goal_view)
            elif source_view:
                start = source_view.muzzle(shot.slot)
            else:
                continue
            self._shot(target, shot, start, goal, goal_view)
        for beam in battle.beams:
            source_view, goal_view = (
                self._view(beam.side),
                self._view("enemy" if beam.side == "player" else "player"),
            )
            if source_view is None or goal_view is None:
                continue
            start = (
                source_view.drone_position(beam.slot, goal_view)
                if beam.source == "drone"
                else source_view.muzzle(beam.slot)
            )
            end = goal_view.to_screen(beam.point)
            color = beam.definition.color
            wobble = 1 + 0.3 * math.sin(source_view.time * 60)
            pygame.draw.line(target, theme.mix((0, 0, 0), color, 0.5), start, end, int(9 * wobble))
            pygame.draw.line(target, color, start, end, 5)
            pygame.draw.line(target, (255, 255, 255), start, end, 2)
            add_glow(target, end, 40, theme.mix((0, 0, 0), color, 0.8))
            add_glow(target, start, 26, theme.mix((0, 0, 0), color, 0.6))
            if self.rng.random() < 0.5 and not self.paused:
                self.effects.burst(end, color, 2, 170, 0.4, 5, "spark")
            pygame.draw.line(
                target, theme.mix((20, 12, 10), color, 0.3), goal_view.to_screen(beam.start), end, 3
            )

    def _shot(
        self,
        target: pygame.Surface,
        shot,
        start: tuple[float, float],
        goal: tuple[float, float],
        goal_view: ShipView,
    ) -> None:
        kind, color = shot.definition.kind, shot.definition.color
        cross = goal_view.shield_share(start, goal)
        progress = shot.progress
        share = (
            progress / 0.8 * cross
            if progress < 0.8
            else cross + (progress - 0.8) / 0.2 * (1 - cross)
        )
        dx, dy = goal[0] - start[0], goal[1] - start[1]
        length = math.hypot(dx, dy) or 1.0
        ux, uy = dx / length, dy / length
        x, y = start[0] + dx * share, start[1] + dy * share
        if kind == "bomb":
            if progress > 0.5:
                size = int(34 + 5 * math.sin(progress * 40))
                add_glow(target, goal, 44, theme.mix((0, 0, 0), color, 0.7))
                pygame.draw.circle(target, (40, 42, 56), goal, size // 2)
                pygame.draw.circle(target, color, goal, size // 2, 3)
            return
        if kind == "missile":
            sway = math.sin(progress * 14 + shot.seed * 6) * 9 * (1 - min(1, progress))
            x, y = x - uy * sway, y + ux * sway
            angle = -math.degrees(math.atan2(dy, dx))
            body = pygame.transform.rotate(rocket(), angle)
            for i in range(4):
                add_glow(
                    target,
                    (x - ux * (20 + i * 9), y - uy * (20 + i * 9)),
                    16 - i * 3,
                    (200 - i * 36, 110 - i * 22, 30),
                )
            if not self.paused and self.rng.random() < 0.6:
                self.effects.emit(x - ux * 24, y - uy * 24, 0, 0, 0.7, 12, (90, 90, 100), "smoke")
            target.blit(body, (x - body.get_width() / 2, y - body.get_height() / 2))
            return
        if shot.source == "hazard":
            self._rock(target, (x, y), 17, shot.seed * 6 + progress * 7, (150, 128, 108))
            return
        if kind == "flak":
            add_glow(target, (x, y), 15, theme.mix((0, 0, 0), color, 0.6))
            angle = progress * 20 + shot.seed * 6
            tip = (x + math.cos(angle) * 9, y + math.sin(angle) * 9)
            pygame.draw.line(target, (236, 230, 250), (x * 2 - tip[0], y * 2 - tip[1]), tip, 4)
            return
        if kind == "ion":
            add_glow(target, (x, y), 24, theme.mix((0, 0, 0), color, 0.8))
            pygame.draw.circle(target, (225, 248, 255), (x, y), 7)
            for i in range(3):
                angle = progress * 30 + i * 2.1
                pygame.draw.line(
                    target, color, (x, y), (x + math.cos(angle) * 16, y + math.sin(angle) * 16), 2
                )
            return
        size = 26 + 7 * shot.definition.damage
        tail = (x - ux * size, y - uy * size)
        add_glow(
            target,
            (x - ux * size / 2, y - uy * size / 2),
            size * 0.8,
            theme.mix((0, 0, 0), color, 0.6),
        )
        pygame.draw.line(target, color, tail, (x, y), 4 + 2 * shot.definition.damage)
        pygame.draw.line(target, (255, 255, 255), tail, (x, y), 2)

    def warnings(self) -> list[tuple[str, str]]:
        """Dangers on the own ship as (icon, text)."""
        ship = self.run.ship
        found = []
        if ship.effective("oxygen") == 0 and any(c.species.needs_air for c in ship.own_crew):
            found.append(("oxygen", "Kein Sauerstoff!"))
        if any(r.fires for r in ship.layout.rooms):
            found.append(("fire", "Feuer!"))
        if any(r.breaches for r in ship.layout.rooms):
            found.append(("breach", "Hüllenbruch!"))
        if ship.intruders:
            found.append(("combat", "Eindringlinge!"))
        if ship.effective("pilot") == 0 and self.run.in_fight:
            found.append(("pilot", "Cockpit ausgefallen!"))
        return found

    def _warnings(self, target: pygame.Surface) -> None:
        blink = 0.55 + 0.45 * math.sin(self.hud.time * 6)
        for i, (name, label) in enumerate(self.warnings()):
            rect = pygame.Rect(CREW_LIST + 8, 104 + i * 40, 222, 36)
            theme.panel(
                target, rect, (52, 16, 24), theme.mix((120, 40, 50), theme.RED, blink), 235, 8
            )
            target.blit(icon(name, 24, theme.RED), (rect.x + 10, rect.y + 6))
            theme.text(
                target, label, (rect.x + 44, rect.centery), 20, theme.TEXT, "head", "midleft"
            )

    def _status(self, target: pygame.Surface) -> None:
        run = self.run
        middle = battlefield().centerx
        y = 104
        if run.battle.hazard and run.in_fight:
            surface = theme.render(HAZARD_TEXT[run.battle.hazard], 21, theme.ACCENT, "head")
            rect = surface.get_rect(midtop=(middle, y))
            theme.panel(target, rect.inflate(32, 10), theme.INK, theme.ACCENT, 225, 8)
            target.blit(surface, rect)
            y += 44
            if run.battle.hazard_warning > 0 and math.sin(self.player_view.time * 12) > 0:
                theme.text(target, "ACHTUNG!", (middle, y), 32, theme.RED, "title", "midtop", True)
                y += 36
        for message, _, color in self.toasts:
            surface = theme.render(message, 23, color, "head")
            rect = surface.get_rect(midtop=(middle, y))
            theme.panel(
                target, rect.inflate(36, 12), theme.INK, theme.mix(color, theme.LINE, 0.5), 225, 8
            )
            target.blit(surface, rect)
            y += 44
        sector = f"Sektor {run.sector_index}: {run.sector.name}"
        if run.sector.kind == "final" and not run.boss_active:
            jumps = run.boss_distance
            where = f"Endboss: noch {jumps} {'Sprung' if jumps == 1 else 'Sprünge'} entfernt"
            theme.text(target, where, (690, 94), 20, theme.RED, "head", "center", True)
        theme.text(target, sector, (690, 70), 20, theme.MUTED, "head", "center", True)
        if (
            self.paused
            and self.window is None
            and run.view is None
            and not run.over
            and self.warp <= 0
        ):
            theme.text(target, "PAUSE", (middle, 716), 44, theme.TEXT, "title", "midtop", True)
            theme.text(
                target,
                f"{self.pause_line} (Leertaste)",
                (middle, 764),
                21,
                theme.MUTED,
                "body",
                "midtop",
                True,
            )
        elif self.fast:
            theme.text(
                target,
                "ZEITRAFFER ×2 (F)",
                (middle, 764),
                21,
                theme.YELLOW,
                "title",
                "midtop",
                True,
            )

    def _draw_warp(self, target: pygame.Surface) -> None:
        share = self.warp / 0.9
        cx, cy = self.player_view.center
        rng = random.Random(7)
        layer_alpha = int(255 * min(1, share * 1.6))
        veil = pygame.Surface(target.get_size())
        veil.fill((8, 12, 34))
        veil.set_alpha(layer_alpha)
        target.blit(veil, (0, 0))
        for _ in range(150):
            angle = rng.uniform(0, math.tau)
            near = rng.uniform(30, theme.WIDTH * 0.75) * (1.1 - share * 0.5)
            stretch = 60 + 340 * share
            a = (cx + math.cos(angle) * near, cy + math.sin(angle) * near)
            b = (cx + math.cos(angle) * (near + stretch), cy + math.sin(angle) * (near + stretch))
            color = theme.mix(
                (30, 40, 90), rng.choice([(150, 210, 255), (255, 255, 255), (255, 190, 120)]), share
            )
            pygame.draw.line(target, color, a, b, 3)

    def _draw_ending(self, target: pygame.Surface) -> None:
        if self.run.over == "dead":
            if self.rng.random() < 0.3 and self.end_delay < 1.6:
                room = self.rng.choice(self.run.ship.layout.rooms)
                self.effects.explosion(self.player_view.to_screen(room.center), 1.2)
                self.app.audio.play("explosion", 0.7)
            self.player_view.fade = max(0.1, 1 - self.end_delay)
        elif self.rng.random() < 0.3:
            self.effects.confetti(
                (self.rng.uniform(300, theme.WIDTH - 320), self.rng.uniform(80, 500)), 12
            )
        veil = pygame.Surface(target.get_size())
        veil.set_alpha(int(min(1, self.end_delay / 2.2) * 255))
        target.blit(veil, (0, 0))

    # ----------------------------------------------------------------- commands
    def _commands(self, target: pygame.Surface, ui: UI) -> None:
        """Clicks on the ships and global shortcuts."""
        run = self.run
        if ui.pressed(pygame.K_SPACE):
            self.set_pause(not self.paused)
            ui.audio.play("click", 0.5)
        if ui.pressed(pygame.K_f) and not run.in_fight:
            self.fast = not self.fast
        if ui.pressed(pygame.K_ESCAPE):
            if self.mode or self.selected:
                self.mode, self.selected = "", []
            else:
                self.open("pause")
                return
        if self.mode:
            self._targeting(target, ui)
        else:
            self._ship_clicks(target, ui)

    def _targeting(self, target: pygame.Surface, ui: UI) -> None:
        run, enemy = self.run, self.enemy_view
        if enemy is None or not run.in_fight:
            self.mode = ""
            return
        color = theme.RED
        hint = {
            "teleporter": "Wohin beamen?",
            "hacking": "Welches System hacken?",
            "mind": "Wessen Gedanken übernehmen?",
        }.get(self.mode, "Ziel wählen")
        room = enemy.room_at(ui.mouse)
        if self.mode == "weapon":
            weapon = run.ship.weapons[self.weapon_slot]
            color = weapon.definition.color
            self._reach(target, enemy, weapon.definition)
            own = weapon.definition.id in ("bomb_heal", "bomb_repair")
            if weapon.definition.kind == "beam":
                hint = "Startpunkt wählen" if self.beam_start is None else "Richtung wählen"
                if self.beam_start is not None:
                    end = enemy.to_cell(ui.mouse)
                    path = run.battle.beam_path(weapon.definition, self.beam_start, end)
                    a, b = (enemy.to_screen(p) for p in path)
                    crossed = run.battle.beam_rooms(
                        weapon.definition, enemy.ship, self.beam_start, end
                    )
                    for room_id in crossed:
                        rect = enemy.room_rect(enemy.ship.layout.rooms[room_id])
                        pygame.draw.rect(target, color, rect.inflate(-4, -4), 3, border_radius=6)
                    hint = f"Trifft {len(crossed)} {'Raum' if len(crossed) == 1 else 'Räume'}"
                    pygame.draw.line(target, color, a, b, 4)
                    pygame.draw.circle(target, color, a, 8, 3)
            elif room:
                self._crosshair(target, enemy, weapon.definition, ui.mouse)
                point = enemy.to_cell(ui.mouse)
                near = run.battle.blast_rooms(weapon.definition, enemy.ship, point)
                for room_id in near:
                    rect = enemy.room_rect(enemy.ship.layout.rooms[room_id])
                    pygame.draw.rect(target, color, rect.inflate(-4, -4), 3, border_radius=6)
                if near:
                    hint = f"Druckwelle trifft {len(near) + 1} Räume"
            if own:
                hint = "Ziel wählen (dort, wo deine Leute stehen)"
        if self.mode != "weapon" or room is None:
            picture = icon("weapons" if self.mode == "weapon" else self.mode, 34, color)
            target.blit(picture, (ui.mouse[0] - 17, ui.mouse[1] - 17))
        theme.text(
            target, hint, (ui.mouse[0] + 24, ui.mouse[1] - 30), 20, color, "head", "topleft", True
        )
        if ui.right_clicked:
            ui.right_clicked = False
            self.mode, self.beam_start = "", None
            return
        if not ui.clicked:
            return
        if self.mode == "weapon":
            self._aim_click(enemy, room, ui)
        elif self.mode == "teleporter" and room:
            battle = run.battle
            mine = [
                c for c in enemy.ship.crew_in(room.id) if c.side == "player" and not c.from_drone
            ]
            moved = (
                battle.teleport_back("player", room.id)
                if mine
                else battle.teleport_out("player", room.id)
            )
            if not moved:
                self.toast(
                    "Im Teleporterraum steht niemand" if not mine else "Teleporter überfüllt"
                )
                ui.audio.play("error")
            self.mode = ""
        elif self.mode == "hacking" and room:
            problem = run.battle.launch_hack("player", room.system or "")
            if problem:
                self.toast(problem)
            self.mode = ""
        elif self.mode == "mind":
            victim = enemy.crew_at(ui.mouse) or self.player_view.crew_at(ui.mouse)
            seen = self.visible_rooms("enemy")
            if (
                victim
                and victim in enemy.ship.crew
                and enemy.ship.layout.cell_room[victim.cell] not in seen
                and not self.senses_life()
            ):
                victim = None
            if victim is None:
                self.toast("Dort ist niemand zu sehen")
            else:
                problem = run.battle.mind_control("player", victim)
                if problem:
                    self.toast(problem)
                self.mode = ""

    def _aim_click(self, enemy: ShipView, room, ui: UI) -> None:
        battle = self.run.battle
        weapon = self.run.ship.weapons[self.weapon_slot]
        if weapon.definition.kind == "beam":
            point = enemy.to_cell(ui.mouse)
            if self.beam_start is None:
                if room and not battle.in_reach(weapon.definition, enemy.ship, point):
                    self.toast("Der Strahl muss innerhalb der Reichweite beginnen")
                    ui.audio.play("error", 0.6)
                elif room:
                    self.beam_start = point
                    ui.audio.play("click", 0.6)
                return
            if math.dist(point, self.beam_start) > 0.2:
                battle.aim("player", self.weapon_slot, beam=(self.beam_start, point))
                self.mode, self.beam_start = "", None
                ui.audio.play("click", 0.6)
            return
        if room:
            problem = battle.aim("player", self.weapon_slot, spot=enemy.to_cell(ui.mouse))
            if problem:
                self.toast(problem)
                ui.audio.play("error", 0.6)
                return
            self.mode = ""
            ui.audio.play("click", 0.6)

    def _ship_clicks(self, target: pygame.Surface, ui: UI) -> None:
        run = self.run
        view = self.player_view
        self._drag_select(target, ui)
        room = view.room_at(ui.mouse)
        door = view.door_at(ui.mouse)
        member = view.crew_at(ui.mouse)
        if ui.right_clicked and self.selected:
            other = self.enemy_view.room_at(ui.mouse) if self.enemy_view else None
            for chosen in self.selected:
                ship = run.ship if chosen in run.ship.crew else run.battle.enemy
                goal = room if ship is run.ship else other
                if ship and goal and not ship.order_move(chosen, goal.id):
                    self.toast("Dieser Raum ist voll. Stapeln geht erst nach dem Tod.")
            ui.audio.play("click", 0.5)
            ui.right_clicked = False
            return
        if door and not member and ui.over(battlefield()):
            ui.tooltip(
                "Luftschleuse" if door.airlock else "Tür",
                [
                    "Klicken zum Öffnen oder Schließen."
                    + (" Ohne Luft kein Feuer. Und keine Atmung." if door.airlock else "")
                ],
            )
            if ui.clicked:
                ui.clicked = False
                if run.ship.toggle_door(door):
                    ui.audio.play("door", 0.7)
                else:
                    self.toast("Die Türsteuerung ist ausgefallen")
                return
        if ui.clicked and ui.over(battlefield()):
            pick = member if member and member.side == "player" and not member.from_drone else None
            if pick is None and self.enemy_view:
                other = self.enemy_view.crew_at(ui.mouse)
                pick = other if other and other.side == "player" and not other.from_drone else None
            if pick:
                self.select(pick, bool(pygame.key.get_mods() & pygame.KMOD_SHIFT))
            else:
                self.selected = []
            ui.clicked = False
        elif member and ui.over(battlefield()):
            ui.tooltip(
                f"{member.name}, {member.species.name}",
                self.hud.crew_lines(member),
                theme.GREEN if member.fights_for == "player" else theme.RED,
            )
        elif room and not door and not self.selected and ui.over(battlefield()):
            self._room_tooltip(ui, room, run.ship)
        elif (
            self.enemy_view
            and self.enemy_view.fade > 0.5
            and (spot := self.enemy_view.room_at(ui.mouse))
            and ui.enabled
        ):
            self._room_tooltip(ui, spot, self.enemy_view.ship)

    @staticmethod
    def _room_tooltip(ui: UI, room, ship) -> None:
        system = ship.system_in(room)
        if system is None:
            title = "Leerer Raum"
            lines = ["Hier hat mal jemand geschlafen. Die Decke liegt noch da."]
        else:
            title = system.definition.name
            lines = (
                [f"!Beschädigt: {system.damage} / {system.level}"]
                if system.damage
                else [f"Stufe {system.level}"]
            )
            if system.id == "shields" and ship.side == "player":
                lines += ["+" + SHIELD_HINT, "+" + ODD_BAR_HINT]
            if system.id == "weapons" and ship.side == "player":
                lines.append("+" + GUN_CREW_HINT)
                if ship.gun_crew_bonus:
                    lines.append(
                        f"+Helfer laden gerade {ship.gun_crew_bonus * 100:.0f} % schneller"
                    )
        if ship.side == "player":
            lines.append(f"Sauerstoff: {room.oxygen:.0f} %")
        if room.fires:
            lines.append("!Feuer!")
        if room.breaches:
            lines.append("!Hüllenbruch!")
        ui.tooltip(title, lines)

    def _drag_select(self, target: pygame.Surface, ui: UI) -> None:
        """Rubber band selection on the own ship."""
        if ui.clicked and ui.over(battlefield()):
            self.drag_from = ui.mouse
        if self.drag_from is None:
            return
        rect = pygame.Rect(
            self.drag_from, (ui.mouse[0] - self.drag_from[0], ui.mouse[1] - self.drag_from[1])
        )
        rect.normalize()
        if rect.width > 18 or rect.height > 18:
            pygame.draw.rect(target, theme.GREEN, rect, 2)
            if not ui.held:
                members = [
                    c
                    for c in self.run.ship.crew
                    if c.side == "player" and not c.from_drone and c.fights_for == "player"
                ]
                self.selected = [
                    c for c in members if rect.collidepoint(self.player_view.crew_center(c))
                ]
        if not ui.held:
            self.drag_from = None
