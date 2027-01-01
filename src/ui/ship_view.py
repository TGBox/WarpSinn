"""Draws a ship: hull, rooms, crew, hazards, weapons, drones and shields."""

from __future__ import annotations

import math

import pygame

from src.core.crew import Crew
from src.core.layout import Door, Room
from src.core.ship import Ship
from src.ui import theme
from src.ui.assets import Color, add_glow, crew_frame, icon, image, scaled
from src.ui.effects import Effects

MARGIN = 3  # hull sprites contain this many cells around the floor plan
FLOOR = (64, 72, 92)
FLOOR_DARK = (40, 46, 62)
WALL = (16, 20, 32)
WALL_LIGHT = (128, 142, 170)
BUBBLE = (244, 246, 250)


class ShipView:
    """Maps between ship cells and screen pixels and paints one ship."""

    def __init__(
        self, ship: Ship, center: tuple[int, int], cell: int, mirrored: bool = False
    ) -> None:
        self.ship = ship
        self.mirrored = mirrored
        self.width, self.height = ship.layout.width, ship.layout.height
        self.time = 0.0
        self.shield_flash = 0.0
        self.offset = (0.0, 0.0)
        self.fade = 1.0
        self._mounts: dict[int, tuple[float, float]] = {}
        self.place(center, cell)

    def place(self, center: tuple[int, int], cell: int) -> None:
        """Moves and scales the ship on the screen."""
        self.center, self.cell = center, cell
        self.left = center[0] - self.width * cell / 2
        self.top = center[1] - self.height * cell / 2
        self._floor = self._paint_floor()

    # ------------------------------------------------------------- coordinates
    def to_screen(self, pos: tuple[float, float]) -> tuple[float, float]:
        x = self.width - pos[0] if self.mirrored else pos[0]
        return self.left + x * self.cell + self.offset[0], self.top + pos[
            1
        ] * self.cell + self.offset[1]

    def to_cell(self, point: tuple[float, float]) -> tuple[float, float]:
        x = (point[0] - self.left - self.offset[0]) / self.cell
        y = (point[1] - self.top - self.offset[1]) / self.cell
        return (self.width - x if self.mirrored else x), y

    def room_rect(self, room: Room) -> pygame.Rect:
        x, y = self.to_screen((room.x + room.w if self.mirrored else room.x, room.y))
        return pygame.Rect(round(x), round(y), room.w * self.cell, room.h * self.cell)

    def room_at(self, point: tuple[float, float]) -> Room | None:
        x, y = self.to_cell(point)
        room_id = self.ship.layout.cell_room.get((math.floor(x), math.floor(y)))
        return None if room_id is None else self.ship.layout.rooms[room_id]

    def crew_center(self, member: Crew) -> tuple[float, float]:
        return self.to_screen((member.pos[0] + 0.5, member.pos[1] + 0.5))

    def crew_at(self, point: tuple[float, float]) -> Crew | None:
        reach = self.cell * 0.5
        found = [
            (math.dist(self.crew_center(c), point), i, c) for i, c in enumerate(self.ship.crew)
        ]
        best = min(found, default=None)
        return best[2] if best and best[0] < reach else None

    def door_rect(self, door: Door) -> pygame.Rect:
        x, y = self.to_screen(door.center)
        long, thin = self.cell * 0.56, self.cell * 0.2
        w, h = (thin, long) if door.vertical else (long, thin)
        return pygame.Rect(round(x - w / 2), round(y - h / 2), round(w), round(h))

    def door_at(self, point: tuple[float, float]) -> Door | None:
        for door in self.ship.layout.doors:
            if self.door_rect(door).inflate(12, 12).collidepoint(point):
                return door
        return None

    def mount(self, slot: int) -> tuple[float, float]:
        """Cell position of a weapon mount on the edge of the hull."""
        if slot not in self._mounts:
            x = self.width * (0.72, 0.72, 0.42, 0.42, 0.88, 0.88)[slot % 6]
            hull = image(f"ships/{self.ship.definition.sprite}.png")
            ratio = hull.get_width() / (self.width + 2 * MARGIN)
            column = int((x + MARGIN) * ratio)
            rows = [y for y in range(0, hull.get_height(), 2) if hull.get_at((column, y))[3] > 128]
            top, bottom = (rows[0], rows[-1]) if rows else (0, hull.get_height())
            edge = top / ratio - MARGIN - 0.12 if slot % 2 == 0 else bottom / ratio - MARGIN + 0.12
            self._mounts[slot] = (x, edge)
        return self._mounts[slot]

    @property
    def shield_radii(self) -> tuple[float, float]:
        return (self.width / 2 + 2.3) * self.cell, (self.height / 2 + 1.9) * self.cell

    def shield_share(self, start: tuple[float, float], end: tuple[float, float]) -> float:
        """Share of the way from start to end at which the shield bubble is crossed."""
        rx, ry = self.shield_radii
        cx, cy = self.to_screen((self.width / 2, self.height / 2))
        for i in range(1, 60):
            t = i / 60
            x, y = start[0] + (end[0] - start[0]) * t, start[1] + (end[1] - start[1]) * t
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                return t
        return 0.85

    # ---------------------------------------------------------------- painting
    def _paint_floor(self) -> pygame.Surface:
        """Static floor tiles and walls."""
        c = self.cell
        surface = pygame.Surface((self.width * c + 4, self.height * c + 4), pygame.SRCALPHA)
        for room in self.ship.layout.rooms:
            x = (self.width - room.x - room.w if self.mirrored else room.x) * c + 2
            rect = pygame.Rect(x, room.y * c + 2, room.w * c, room.h * c)
            pygame.draw.rect(surface, FLOOR, rect)
            for i in range(room.w):
                for j in range(room.h):
                    tile = pygame.Rect(rect.x + i * c, rect.y + j * c, c, c)
                    tone = theme.mix(FLOOR, (92, 102, 126), 0.55 if (i + j) % 2 else 0.25)
                    pygame.draw.rect(surface, tone, tile.inflate(-4, -4), border_radius=5)
                    pygame.draw.line(
                        surface,
                        theme.mix(tone, (255, 255, 255), 0.14),
                        (tile.x + 5, tile.y + 3),
                        (tile.right - 6, tile.y + 3),
                    )
            shade = pygame.Surface(rect.size, pygame.SRCALPHA)
            for i in range(9):
                pygame.draw.rect(
                    shade, (6, 8, 16, 90 - i * 10), shade.get_rect().inflate(-i * 2, -i * 2), 1
                )
            surface.blit(shade, rect)
            pygame.draw.rect(surface, WALL, rect.inflate(4, 4), 5)
            pygame.draw.rect(surface, WALL_LIGHT, rect.inflate(1, 1), 1)
        return surface

    def draw_hull(self, target: pygame.Surface, fire: bool = True) -> None:
        """Weapons, engine flames and the hull itself."""
        ship, c = self.ship, self.cell
        size = ((self.width + 2 * MARGIN) * c, (self.height + 2 * MARGIN) * c)
        x, y = self.left - MARGIN * c + self.offset[0], self.top - MARGIN * c + self.offset[1]
        if fire and ship.effective("engines"):
            self._flames(target)
        for slot, weapon in enumerate(ship.weapons):
            if not weapon.room:
                self._weapon(target, slot, weapon)
        hull = scaled(f"ships/{ship.definition.sprite}.png", *size, self.mirrored)
        if self.fade < 1:
            hull = hull.copy()
            hull.set_alpha(int(255 * self.fade))
        target.blit(hull, (x, y))
        for slot, weapon in enumerate(ship.weapons):
            if weapon.room:  # artillery of the flagship sits on top of the hull
                self._weapon(target, slot, weapon)

    def _flames(self, target: pygame.Surface) -> None:
        h = self.height
        offset = 1.1 if h >= 5 else 1.0
        rows = [offset, h - offset] + ([h / 2] if h >= 7 else [])
        power = self.ship.effective("engines") / 8
        hull = image(f"ships/{self.ship.definition.sprite}.png")
        ratio = hull.get_width() / (self.width + 2 * MARGIN)
        for i, row in enumerate(rows):
            line = int((row + MARGIN) * ratio)
            stern = (
                next(
                    (x for x in range(0, hull.get_width(), 3) if hull.get_at((x, line))[3] > 128), 0
                )
                / ratio
                - MARGIN
            )
            flicker = (
                0.85 + 0.15 * math.sin(self.time * 31 + i * 2) + 0.1 * math.sin(self.time * 17 + i)
            )
            length = (0.8 + power * 1.6) * flicker
            for k in range(5):
                share = k / 5
                pos = self.to_screen((stern - length * share, row))
                color = theme.mix((90, 190, 255), (40, 50, 190), round(share, 1))
                add_glow(target, pos, self.cell * (0.42 - share * 0.24), color)

    def _weapon(self, target: pygame.Surface, slot: int, weapon) -> None:
        if weapon.room:
            room = self.ship.layout.room_of(weapon.room)
            if room is None:
                return
            pos = (room.x + room.w + 0.6, room.center[1])
        else:
            pos = self.mount(slot)
        x, y = self.to_screen(pos)
        w, h = int(self.cell * 1.95), int(self.cell * 0.88)
        picture = scaled(f"weapons/{weapon.definition.kind}.png", w, h, self.mirrored)
        back = weapon.recoil * self.cell * 0.22 * (1 if self.mirrored else -1)
        if not weapon.powered:
            picture = picture.copy()
            picture.fill((120, 120, 136, 255), special_flags=pygame.BLEND_RGBA_MULT)
        target.blit(picture, (x - w / 2 + back, y - h / 2))
        if weapon.powered:
            share = 1.0 if weapon.ready else weapon.charge / weapon.cooldown
            muzzle = x + (w * 0.45 * (-1 if self.mirrored else 1)) + back
            if share > 0.35:
                pulse = 0.75 + 0.25 * math.sin(self.time * 9) if weapon.ready else 0.5
                add_glow(
                    target,
                    (muzzle, y),
                    self.cell * 0.3 * share,
                    theme.mix((0, 0, 0), weapon.definition.color, round(share * pulse, 1)),
                )

    def muzzle(self, slot: int) -> tuple[float, float]:
        weapon = self.ship.weapons[slot] if slot < len(self.ship.weapons) else None
        if weapon and weapon.room and (room := self.ship.layout.room_of(weapon.room)):
            return self.to_screen((room.x + room.w + 1.4, room.center[1]))
        x, y = self.mount(slot)
        return self.to_screen((x + 0.9, y))

    def draw_interior(
        self,
        target: pygame.Surface,
        visible: set[int],
        hover: Room | None = None,
        highlight: Color | None = None,
    ) -> None:
        """Floors, systems, atmosphere and hazards."""
        ship = self.ship
        target.blit(self._floor, (self.left - 2 + self.offset[0], self.top - 2 + self.offset[1]))
        for room in ship.layout.rooms:
            rect = self.room_rect(room)
            seen = room.id in visible
            if not seen:
                pygame.draw.rect(target, FLOOR_DARK, rect.inflate(-3, -3))
            elif room.oxygen < 95 and ship.air_supply:
                self._thin_air(target, rect, room)
            if hover is room:
                layer = pygame.Surface(rect.size, pygame.SRCALPHA)
                layer.fill((*(highlight or theme.CYAN), 60))
                target.blit(layer, rect)
                pygame.draw.rect(target, highlight or theme.CYAN, rect, 3)
            if room.system:
                self._system_icon(target, room, rect)
            if seen:
                for cell in room.breaches:
                    self._breach(target, cell)
                for cell, heat in room.fires.items():
                    self._fire(target, cell, heat)
        for door in ship.layout.doors:
            self._door(target, door)

    def _thin_air(self, target: pygame.Surface, rect: pygame.Rect, room: Room) -> None:
        layer = pygame.Surface(rect.size, pygame.SRCALPHA)
        lack = 1 - room.oxygen / 100
        layer.fill((255, 60, 80, int(lack * 105)))
        if room.oxygen < 6:
            for i in range(-rect.height, rect.width, 16):
                pygame.draw.line(
                    layer, (255, 90, 100, 110), (i, rect.height), (i + rect.height, 0), 4
                )
        target.blit(layer, rect)

    def _system_icon(self, target: pygame.Surface, room: Room, rect: pygame.Rect) -> None:
        system = self.ship.systems.get(room.system or "")
        if system is None:
            return
        name = "artillery" if system.id.startswith("artillery") else system.id
        color: Color = (176, 190, 218)
        if system.damage >= system.level:
            color = theme.RED if math.sin(self.time * 6) > -0.3 else (120, 40, 46)
        elif system.damage:
            color = theme.ACCENT
        elif system.hacked > 0:
            color = theme.VIOLET
        elif system.ion:
            color = theme.ION
        size = int(self.cell * 0.62)
        target.blit(icon(name, size, color), (rect.centerx - size // 2, rect.centery - size // 2))
        if system.probe:
            size = int(self.cell * 0.7)
            wobble = math.sin(self.time * 5) * 3
            target.blit(
                scaled("drones/probe.png", size, size),
                (rect.right - size + wobble, rect.y - size // 3),
            )
        if system.repair > 0 and system.damage:
            theme.bar(
                target,
                pygame.Rect(rect.x + 6, rect.bottom - 10, rect.width - 12, 5),
                system.repair,
                theme.GREEN,
            )

    def _fire(self, target: pygame.Surface, cell: tuple[int, int], heat: float) -> None:
        x, y = self.to_screen((cell[0] + 0.5, cell[1] + 0.8))
        size = self.cell * (0.35 + heat / 180)
        add_glow(target, (x, y - size * 0.4), int(size * 1.1) // 4 * 4, (120, 52, 14))
        for i in range(3):
            phase = self.time * (7 + i) + i * 2.1 + cell[0]
            height = size * (0.8 + 0.25 * math.sin(phase))
            sway = math.sin(phase * 0.7) * size * 0.13
            base = x + (i - 1) * size * 0.3
            width = size * 0.27
            for color, scale in (
                ((255, 98, 30), 1.0),
                ((255, 176, 50), 0.66),
                ((255, 244, 170), 0.34),
            ):
                points = [
                    (base - width * scale, y),
                    (base - width * 0.8 * scale, y - height * 0.4 * scale),
                    (base + sway * scale, y - height * scale),
                    (base + width * 0.8 * scale, y - height * 0.4 * scale),
                    (base + width * scale, y),
                ]
                pygame.draw.polygon(target, color, points)

    def _breach(self, target: pygame.Surface, cell: tuple[int, int]) -> None:
        x, y = self.to_screen((cell[0] + 0.5, cell[1] + 0.5))
        r = self.cell * 0.42
        points = []
        for i in range(14):
            radius = r * (1.0 if i % 2 else 0.62)
            angle = i / 14 * math.tau + cell[0]
            points.append((x + math.cos(angle) * radius, y + math.sin(angle) * radius))
        pygame.draw.polygon(target, (150, 160, 184), points)
        inner = [(x + (px - x) * 0.72, y + (py - y) * 0.72) for px, py in points]
        pygame.draw.polygon(target, (6, 8, 20), inner)
        for i in range(3):
            angle = self.time * 3 + i * 2.1
            pull = 1 - (self.time * 0.9 + i / 3) % 1
            pos = (x + math.cos(angle) * r * 1.5 * pull, y + math.sin(angle) * r * 1.5 * pull)
            pygame.draw.circle(target, (170, 210, 255), pos, 2)

    def _door(self, target: pygame.Surface, door: Door) -> None:
        rect = self.door_rect(door)
        opened = door.open or door.passing > 0
        strong = self.ship.effective("doors") >= 2
        color = (255, 176, 74) if not strong else (190, 200, 216)
        if door.airlock:
            color = (255, 110, 90)
        pygame.draw.rect(target, WALL, rect.inflate(4, 4), border_radius=3)
        if opened:
            if door.vertical:
                size = max(3, rect.height // 5)
                parts = [
                    pygame.Rect(rect.x, rect.y, rect.width, size),
                    pygame.Rect(rect.x, rect.bottom - size, rect.width, size),
                ]
            else:
                size = max(3, rect.width // 5)
                parts = [
                    pygame.Rect(rect.x, rect.y, size, rect.height),
                    pygame.Rect(rect.right - size, rect.y, size, rect.height),
                ]
            pygame.draw.rect(target, (20, 26, 40), rect)
            for part in parts:
                pygame.draw.rect(target, color, part, border_radius=2)
        else:
            pygame.draw.rect(target, color, rect, border_radius=2)
            middle = theme.mix(color, WALL, 0.6)
            if door.vertical:
                pygame.draw.line(
                    target, middle, (rect.x, rect.centery), (rect.right - 1, rect.centery), 2
                )
            else:
                pygame.draw.line(
                    target, middle, (rect.centerx, rect.y), (rect.centerx, rect.bottom - 1), 2
                )
            if door.hp < 100:
                theme.bar(
                    target,
                    pygame.Rect(rect.centerx - 16, rect.y - 8, 32, 4),
                    door.hp / 100,
                    theme.RED,
                )

    def draw_crew(
        self,
        target: pygame.Surface,
        visible: set[int],
        selected: list[Crew],
        show_all: bool = False,
    ) -> None:
        size = int(self.cell * 0.98)
        cells = self.ship.layout.cell_room
        for member in sorted(self.ship.crew, key=lambda m: m.pos[1]):
            if cells[member.cell] not in visible and member.side != "player":
                if show_all:
                    x, y = self.crew_center(member)
                    pygame.draw.circle(
                        target, (190, 120, 230), (x, y), 5 + int(2 * math.sin(self.time * 4)), 2
                    )
                continue
            self._crew(target, member, size, member in selected)

    def _crew(self, target: pygame.Surface, member: Crew, size: int, chosen: bool) -> None:
        x, y = self.crew_center(member)
        frame = {
            "walk": 2 + int(member.anim * 9) % 4,
            "repair": 6 + int(member.anim * 5) % 2,
            "extinguish": 6 + int(member.anim * 7) % 2,
            "fight": 8 + int(member.anim * 6) % 2,
        }.get(member.action, int(member.anim * 1.6) % 2)
        friendly = member.fights_for == "player"
        color = theme.GREEN if friendly else theme.RED
        if member.charmed > 0:
            color = theme.VIOLET
        base = pygame.Rect(0, 0, size * 0.66, size * 0.26)
        base.center = (round(x), round(y + size * 0.40))
        pygame.draw.ellipse(target, theme.mix((10, 12, 20), color, 0.45), base)
        pygame.draw.ellipse(target, (255, 255, 255) if chosen else color, base, 3 if chosen else 2)
        facing = member.facing * (-1 if self.mirrored else 1)
        picture = crew_frame(member.look, frame, size, facing < 0)
        if member.hurt_flash > 0:
            picture = picture.copy()
            picture.fill((130, 20, 20, 0), special_flags=pygame.BLEND_RGBA_ADD)
        if member.stun > 0:
            picture = pygame.transform.rotate(picture, 78)
        target.blit(
            picture, (x - picture.get_width() / 2, y - picture.get_height() / 2 - size * 0.04)
        )
        if member.hp < member.max_hp - 0.5:
            rect = pygame.Rect(0, 0, size * 0.7, 5)
            rect.midbottom = (round(x), round(y - size * 0.44))
            theme.bar(
                target,
                rect,
                member.hp / member.max_hp,
                theme.health_color(member.hp / member.max_hp),
                (24, 26, 38),
            )
        if member.stun > 0:
            theme.text(
                target,
                "z" * (1 + int(self.time * 2) % 3),
                (x + 8, y - size * 0.6),
                20,
                theme.CYAN,
                "bold",
                "center",
            )
        if member.charmed > 0:
            target.blit(icon("mind", 18, theme.VIOLET), (x - 9, y - size * 0.75))

    def draw_barks(self, target: pygame.Surface, visible: set[int]) -> None:
        """Speech bubbles on top of everything on board."""
        cells = self.ship.layout.cell_room
        for member in self.ship.crew:
            if (
                member.bark_time <= 0
                or not member.bark
                or (cells[member.cell] not in visible and member.side != "player")
            ):
                continue
            x, y = self.crew_center(member)
            lines = theme.wrap(member.bark, 19, 230, "bold")
            width = (
                max(theme.render(line, 19, theme.INK, "bold").get_width() for line in lines) + 22
            )
            height = len(lines) * 23 + 10
            rect = pygame.Rect(0, 0, width, height)
            rect.midbottom = (round(x), round(y - self.cell * 0.62))
            rect.clamp_ip(pygame.Rect(230, 96, theme.WIDTH - 240, 700))
            pygame.draw.rect(target, (20, 22, 34), rect.move(2, 3), border_radius=9)
            pygame.draw.rect(target, BUBBLE, rect, border_radius=9)
            tip = min(max(x, rect.x + 14), rect.right - 14)
            pygame.draw.polygon(
                target,
                BUBBLE,
                [(tip - 7, rect.bottom - 1), (tip + 7, rect.bottom - 1), (tip, rect.bottom + 9)],
            )
            for i, line in enumerate(lines):
                theme.text(
                    target,
                    line,
                    (rect.centerx, rect.y + 5 + i * 23),
                    19,
                    theme.INK,
                    "bold",
                    "midtop",
                )

    def draw_shields(self, target: pygame.Surface) -> None:
        ship = self.ship
        layers = ship.shields + (1 if ship.supershield else 0)
        if layers == 0 and self.shield_flash <= 0:
            return
        rx, ry = self.shield_radii
        cx, cy = self.to_screen((self.width / 2, self.height / 2))
        for i in range(max(1, layers)):
            super_layer = ship.supershield and i == layers - 1
            color = (130, 255, 160) if super_layer else (96, 176, 255)
            grow = i * self.cell * 0.13
            rect = pygame.Rect(0, 0, (rx + grow) * 2, (ry + grow) * 2)
            layer = _bubble(rect.width, rect.height, color)
            rect.center = (round(cx), round(cy))
            strength = 0.42 + 0.06 * math.sin(self.time * 1.7 + i) + self.shield_flash * 0.5
            layer.set_alpha(int(255 * min(1, strength if layers else self.shield_flash * 0.5)))
            target.blit(layer, rect)

    def draw_drones(self, target: pygame.Surface, orbit: ShipView | None) -> None:
        """Own drones circle the enemy (attack) or the own ship (defence)."""
        for i, drone in enumerate(self.ship.drones):
            if not drone.deployed or drone.body:
                continue
            attack = drone.definition.kind in ("combat", "beam", "ion")
            around = orbit if attack else self
            if around is None:
                continue
            x, y = self.drone_position(i, around)
            size = int(max(34, self.cell * 0.8))
            picture = scaled(
                f"drones/{drone.definition.kind}.png",
                size,
                size,
                math.cos(drone.angle) > 0 if attack else self.mirrored,
            )
            if not drone.powered:
                picture = picture.copy()
                picture.fill((110, 110, 120, 255), special_flags=pygame.BLEND_RGBA_MULT)
            if drone.flash > 0:
                add_glow(target, (x, y), size * 0.7, (120, 110, 60))
            target.blit(picture, (x - size / 2, y - size / 2 + math.sin(self.time * 6 + i) * 3))

    def drone_position(self, slot: int, around: ShipView) -> tuple[float, float]:
        drone = self.ship.drones[slot]
        rx, ry = around.shield_radii
        cx, cy = around.to_screen((around.width / 2, around.height / 2))
        angle = drone.angle + slot * 2.1
        return cx + math.cos(angle) * rx * 0.96, cy + math.sin(angle) * ry * 0.98

    def smoke(self, effects: Effects, dt: float) -> None:
        """Damaged ships leak smoke and sparks."""
        share = self.ship.hull / self.ship.hull_max
        if share < 0.5 and effects.rng.random() < dt * (7 if share < 0.25 else 3):
            room = effects.rng.choice(self.ship.layout.rooms)
            x, y = self.to_screen(room.center)
            drift = 26 if self.mirrored else -26
            effects.emit(
                x,
                y,
                drift + effects.rng.uniform(-12, 12),
                effects.rng.uniform(-22, 4),
                1.6,
                20,
                (70, 70, 80),
                "smoke",
            )
            if effects.rng.random() < 0.3:
                effects.burst((x, y), (255, 210, 130), 4, 120, 0.4, 3, "spark")

    def update(self, dt: float) -> None:
        self.time += dt
        self.shield_flash = max(0.0, self.shield_flash - dt * 3)
        jolt = self.ship.shake
        self.offset = (
            math.sin(self.time * 61) * 7 * jolt,
            math.sin(self.time * 0.8) * 3 + math.cos(self.time * 53) * 7 * jolt,
        )


_bubbles: dict[tuple[int, int, Color], pygame.Surface] = {}


def _bubble(width: int, height: int, color: Color) -> pygame.Surface:
    """Pre-rendered translucent ellipse with a bright rim."""
    key = (width, height, color)
    if key not in _bubbles:
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        rect = surface.get_rect()
        steps = 22
        for i in range(steps):
            share = 1 - i / steps
            alpha = int(150 * share**3 + 10)
            pygame.draw.ellipse(surface, (*color, alpha), rect.inflate(-i * 5, -i * 5))
        pygame.draw.ellipse(
            surface, (*theme.mix(color, (255, 255, 255), 0.5), 220), rect.inflate(-2, -2), 2
        )
        _bubbles[key] = surface
    return _bubbles[key]
