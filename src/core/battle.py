"""Everything that happens between two ships: shots, drones, boarding and hacking."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

from src.core.crew import Crew, hire
from src.core.defs import DroneDef, WeaponDef
from src.core.layout import Room
from src.core.ship import BATTERY_SECONDS, Drone, Ship, Weapon
from src.data.species import SITUATION_BARKS

Point = tuple[float, float]

SHIELD_POINT = 0.8  # flight progress at which shields are hit
CLOAK_SECONDS = (0, 5, 10, 15)
CLOAK_COOLDOWN = 20.0
TELEPORT_COOLDOWN = (0, 20, 15, 10)
HACK_SECONDS = (0, 4, 7, 10)
HACK_COOLDOWN = 20.0
MIND_SECONDS = (0, 14, 20, 28)
MIND_POWER = (1.0, 1.0, 1.25, 2.0)
MIND_COOLDOWN = 20.0
JUMP_SECONDS = 68.0


@dataclass(eq=False)
class Projectile:
    """A shot travelling towards a room."""

    definition: WeaponDef
    side: str  # side that fired
    target: Point  # in cell units of the target ship
    room: int | None  # None lands outside the hull
    travel: float
    delay: float = 0.0
    progress: float = 0.0
    slot: int = 0  # weapon slot or drone index it came from
    source: str = "weapon"  # weapon, drone, hazard
    missed: bool | None = None
    done: bool = False
    seed: float = 0.0
    launched: bool = False


@dataclass(eq=False)
class BeamShot:
    """An active beam sweeping over the target."""

    definition: WeaponDef
    side: str
    start: Point
    end: Point
    duration: float
    slot: int = 0
    source: str = "weapon"
    time: float = 0.0
    hit: set[int] = field(default_factory=set)

    @property
    def point(self) -> Point:
        t = min(1.0, self.time / self.duration)
        return (
            self.start[0] + (self.end[0] - self.start[0]) * t,
            self.start[1] + (self.end[1] - self.start[1]) * t,
        )


@dataclass
class Effect:
    """A visual or audible event for the user interface."""

    kind: str
    side: str  # ship on which it happens
    pos: Point = (0.0, 0.0)
    text: str = ""
    value: float = 0.0
    color: tuple[int, int, int] = (255, 255, 255)


HAZARD_ROCK = WeaponDef(
    "rock",
    "Asteroid",
    "laser",
    0,
    1,
    0,
    "Ein Stein. Hat vier Milliarden Jahre auf dich gewartet.",
    damage=1,
    fire=0.1,
    breach=0.1,
    color=(170, 150, 130),
    rarity=0,
)
DRONE_SHOTS = {
    "combat": WeaponDef(
        "d_laser",
        "Drohnenlaser",
        "laser",
        0,
        1,
        0,
        "",
        damage=1,
        fire=0.05,
        color=(255, 120, 120),
        rarity=0,
    ),
    "beam": WeaponDef(
        "d_beam",
        "Drohnenstrahl",
        "beam",
        0,
        1,
        0,
        "",
        damage=1,
        length=2,
        color=(255, 190, 90),
        rarity=0,
    ),
    "ion": WeaponDef(
        "d_ion", "Drohnenion", "ion", 0, 1, 0, "", damage=0, ion=1, color=(90, 210, 255), rarity=0
    ),
}


class Battle:
    """Runs one encounter. ``enemy`` may be None while travelling peacefully."""

    def __init__(
        self, player: Ship, enemy: Ship | None, rng: random.Random, hazard: str | None = None
    ) -> None:
        self.player = player
        self.enemy = enemy
        self.rng = rng
        self.hazard = hazard  # asteroids, sun, ion_storm, nebula, pulsar
        self.projectiles: list[Projectile] = []
        self.beams: list[BeamShot] = []
        self.effects: list[Effect] = []
        self.time = 0.0
        self.hazard_timer = 9.0
        self.hazard_warning = 0.0
        self.result: str | None = None  # destroyed, crew_dead, escaped, player_dead
        self.enemy_jump: float | None = None  # seconds until the enemy escapes
        self.hostile = enemy is not None
        self.hacks: dict[str, str | None] = {
            "player": None,
            "enemy": None,
        }  # attacker side -> system
        self.hack_flight: dict[str, float] = {}
        self.drone_parts_used = 0
        player.jump_charge = 0.0 if self.hostile else 1.0
        self._prepare(player)
        if enemy:
            self._prepare(enemy)
        limit = hazard == "ion_storm"
        for ship in filter(None, (player, enemy)):
            ship.power_limit = ship.reactor // 2 if limit else None
            ship.enforce_power()

    def _prepare(self, ship: Ship) -> None:
        for weapon in ship.weapons:
            weapon.charge, weapon.stored, weapon.chain = 0.0, 0, 0
            weapon.clear_aim()
            if self.hostile and ship.augment("preload") and weapon.powered:
                weapon.stored = weapon.definition.charges
        for system in ship.systems.values():
            system.hacked, system.probe, system.cooldown, system.active = 0.0, False, 0.0, 0.0
        ship.cloaked = 0.0
        ship.battery_power = 0
        ship.supershield = int(ship.augment("supershield")) if self.hostile else 0
        for drone in ship.drones:
            drone.deployed, drone.charge, drone.dead, drone.uses, drone.body = (
                False,
                0.0,
                0.0,
                3,
                None,
            )
            if ship.side == "player" and drone.powered:
                ship.toggle_drone(drone)

    # ------------------------------------------------------------------ access
    def ship(self, side: str) -> Ship:
        ship = self.player if side == "player" else self.enemy
        if ship is None:
            raise ValueError("no enemy present")
        return ship

    def other(self, side: str) -> Ship | None:
        return self.enemy if side == "player" else self.player

    @property
    def active(self) -> bool:
        return self.hostile and self.enemy is not None and self.result is None

    def emit(
        self,
        kind: str,
        side: str,
        pos: Point = (0.0, 0.0),
        text: str = "",
        value: float = 0.0,
        color: tuple[int, int, int] = (255, 255, 255),
    ) -> None:
        self.effects.append(Effect(kind, side, pos, text, value, color))

    # -------------------------------------------------------------------- tick
    def tick(self, dt: float) -> None:
        self.time += dt
        ships = [self.player] + ([self.enemy] if self.enemy else [])
        for ship in ships:
            ship.tick(dt)
        if self.active or self.projectiles or self.beams:
            self._tick_projectiles(dt)
            self._tick_beams(dt)
        if self.active:
            for ship in ships:
                self._tick_weapons(ship, dt)
                self._tick_drones(ship, dt)
            self._tick_hacks(dt)
        self._tick_jump(dt)
        self._tick_hazard(dt)
        self._check_end()

    def _tick_jump(self, dt: float) -> None:
        ship = self.player
        if ship.jump_charge < 1.0 and ship.piloted > 0:
            engines = ship.effective("engines")
            if engines:
                speed = (0.55 + 0.45 * engines) * (1 + ship.augment("jump"))
                ship.jump_charge = min(1.0, ship.jump_charge + dt * speed / JUMP_SECONDS)
                if ship.jump_charge >= 1.0:
                    self.emit("jump_ready", "player")
        if self.active and self.enemy_jump is not None and self.enemy:
            if self.enemy.piloted > 0 and self.enemy.effective("engines"):
                self.enemy_jump -= dt
            if self.enemy_jump <= 0:
                self.result = "escaped"

    def _tick_hazard(self, dt: float) -> None:
        if self.hazard not in ("asteroids", "sun", "pulsar") or not self.active:
            self.hazard_warning = 0.0
            return
        self.hazard_timer -= dt
        self.hazard_warning = (
            max(0.0, 3.0 - self.hazard_timer) if self.hazard != "asteroids" else 0.0
        )
        if self.hazard_timer > 0:
            return
        ships = [s for s in (self.player, self.enemy) if s]
        if self.hazard == "asteroids":
            self.hazard_timer = self.rng.uniform(1.6, 4.2)
            ship = self.rng.choice(ships)
            room = self.rng.choice(ship.layout.rooms)
            attacker = "enemy" if ship is self.player else "player"
            self._launch(HAZARD_ROCK, attacker, room.center, 2.4, 0.0, 0, "hazard")
        elif self.hazard == "sun":
            self.hazard_timer = self.rng.uniform(22, 30)
            for ship in ships:
                for room in self.rng.sample(ship.layout.rooms, 3 if ship.shields == 0 else 2):
                    ship.start_fire(room)
                self.emit("flare", ship.side)
        else:
            self.hazard_timer = self.rng.uniform(18, 25)
            for ship in ships:
                rooms = [r for r in ship.layout.rooms if r.system in ship.systems]
                if ship.shields:
                    rooms = [r for r in rooms if r.system == "shields"] or rooms
                ship.ion_system(self.rng.choice(rooms), 2)
                self.emit("pulse", ship.side)

    # ----------------------------------------------------------------- weapons
    def _tick_weapons(self, ship: Ship, dt: float) -> None:
        system = ship.systems.get("weapons")
        hacked = system is not None and system.hacked > 0
        speed = 1 + ship.skill_bonus("weapons") + ship.gun_crew_bonus + ship.augment("reload")
        for slot, weapon in enumerate(ship.weapons):
            weapon.recoil = max(0.0, weapon.recoil - dt * 4)
            if weapon.room:  # boss artillery works as long as its room does
                artillery = ship.systems[weapon.room]
                weapon.powered = artillery.usable > 0
                hacked = artillery.hacked > 0
            if not weapon.powered or hacked:
                weapon.charge = max(0.0, weapon.charge - dt * 3)
                if weapon.charge == 0 and weapon.stored:
                    weapon.stored -= 1
                    weapon.charge = weapon.cooldown * 0.99
                continue
            other = self.other(ship.side)
            charges = weapon.definition.charges
            # only the enemy loses sight of a cloaked ship, own guns keep charging
            blind = ship.side == "enemy" and other is not None and other.cloaked > 0
            if weapon.stored < charges and not blind:
                weapon.charge += dt * speed
                if weapon.charge >= weapon.cooldown:
                    weapon.stored += 1
                    weapon.charge = 0.0 if weapon.stored < charges else weapon.cooldown
                    if weapon.stored == charges:
                        self.emit("weapon_ready", ship.side, value=slot)
            if ship.side == "enemy":
                waiting = weapon.stored < 1
            else:
                hidden = other is not None and other.cloaked > 0  # do not waste shots
                waiting = not weapon.autofire or weapon.stored < charges or hidden
            if not waiting and self.has_target(weapon):
                self.fire(ship.side, slot)

    def salvo(self, side: str) -> int:
        """Fires every loaded weapon that has a target. Returns the number of weapons."""
        return sum(self.fire(side, slot) for slot in range(len(self.ship(side).weapons)))

    @staticmethod
    def in_reach(definition: WeaponDef, target: Ship, point: Point) -> bool:
        """Weapons reach the target from its bow. Only missiles and bombs get everywhere."""
        layout = target.layout
        bow = (layout.width, layout.height / 2)
        return not definition.reach or math.dist(point, bow) <= definition.reach * layout.width

    @staticmethod
    def beam_path(definition: WeaponDef, start: Point, end: Point) -> tuple[Point, Point]:
        """Cuts or extends a beam to its fixed length."""
        share = definition.length / (math.dist(start, end) or 1.0)
        return start, (
            start[0] + (end[0] - start[0]) * share,
            start[1] + (end[1] - start[1]) * share,
        )

    @classmethod
    def beam_rooms(cls, definition: WeaponDef, target: Ship, start: Point, end: Point) -> list[int]:
        """Rooms a beam would cross, in order."""
        (x0, y0), (x1, y1) = cls.beam_path(definition, start, end)
        steps = definition.length * 20
        rooms: dict[int, None] = {}
        for i in range(steps + 1):
            x, y = x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps
            room_id = target.layout.cell_room.get((math.floor(x), math.floor(y)))
            if room_id is not None:
                rooms[room_id] = None
        return list(rooms)

    def aim(
        self,
        side: str,
        slot: int,
        room: Room | None = None,
        beam: tuple[Point, Point] | None = None,
        spot: Point | None = None,
    ) -> str | None:
        """Aims at a room, at an exact spot or along a beam. Returns an error when out of reach."""
        weapon, target = self.ship(side).weapons[slot], self.other(side)
        if target and spot:
            room_id = self.room_id_at(target, spot)
            room = None if room_id is None else target.layout.rooms[room_id]
        point = beam[0] if beam else spot if room and spot else room.center if room else None
        if target is None or point is None:
            return "Kein Gegner in Reichweite"
        if not self.in_reach(weapon.definition, target, point):
            return "Außer Reichweite. Raketen und Bomben kommen überall hin."
        weapon.clear_aim()
        if beam:
            weapon.beam = beam
        elif room:
            weapon.target_room, weapon.target_point = room.id, point
        return None

    @staticmethod
    def room_id_at(target: Ship, point: Point) -> int | None:
        return target.layout.cell_room.get((math.floor(point[0]), math.floor(point[1])))

    @classmethod
    def blast_rooms(cls, definition: WeaponDef, target: Ship, point: Point) -> list[int]:
        """Neighbouring rooms an explosion at this point also reaches."""
        if not definition.blast:
            return []
        own = cls.room_id_at(target, point)
        return [
            room.id
            for room in target.layout.rooms
            if room.id != own
            and math.dist(
                point,
                (
                    min(max(point[0], room.x), room.x + room.w),
                    min(max(point[1], room.y), room.y + room.h),
                ),
            )
            < definition.blast
        ]

    @staticmethod
    def has_target(weapon: Weapon) -> bool:
        return (
            weapon.beam is not None
            if weapon.definition.kind == "beam"
            else weapon.target_room is not None
        )

    def fire(self, side: str, slot: int) -> bool:
        """Fires every stored volley of a weapon at its current target."""
        ship, target = self.ship(side), self.other(side)
        weapon = ship.weapons[slot]
        definition = weapon.definition
        if target is None or not weapon.ready or not self.has_target(weapon):
            return False
        volleys = weapon.stored
        if definition.ammo:
            if ship.res.missiles < definition.ammo:
                self.emit("no_ammo", side, value=slot)
                weapon.autofire = False  # keeps the target, but stops asking for more
                return False
            if self.rng.random() >= ship.augment("missile_save"):
                ship.res.missiles -= definition.ammo
        weapon.stored = 0
        weapon.charge = 0.0
        weapon.recoil = 1.0
        if definition.id == "chain":
            weapon.chain = min(4, weapon.chain + 1)
        if ship.cloaked > 0 and not ship.augment("silent"):
            ship.cloaked = max(0.0, ship.cloaked - 2.5)
        ship.train("weapons")
        self.emit("fire_" + definition.kind, side, value=slot, color=definition.color)
        if definition.kind == "beam":
            assert weapon.beam is not None
            self._launch_beam(definition, side, *weapon.beam, slot, "weapon")
        else:
            assert weapon.target_room is not None
            spot = weapon.target_point or target.layout.rooms[weapon.target_room].center
            travel = {"laser": 1.25, "ion": 1.5, "missile": 1.7, "bomb": 0.7, "flak": 1.5}[
                definition.kind
            ]
            for i in range(definition.shots * volleys):
                self._launch(definition, side, spot, travel, i * 0.22, slot, "weapon")
        if side == "enemy":  # the AI picks a new target, the player's stays until changed
            weapon.clear_aim()
        return True

    def _launch(
        self,
        definition: WeaponDef,
        side: str,
        spot: Point,
        travel: float,
        delay: float,
        slot: int,
        source: str,
    ) -> None:
        """Sends a shot to the spot. Scattering weapons land evenly in a circle around it."""
        angle = self.rng.uniform(0, math.tau)
        radius = definition.spread * math.sqrt(self.rng.random())
        x, y = spot[0] + math.cos(angle) * radius, spot[1] + math.sin(angle) * radius
        target = self.other(side)
        room_id = self.room_id_at(target, (x, y)) if target else None
        self.projectiles.append(
            Projectile(
                definition,
                side,
                (x, y),
                room_id,
                travel,
                delay,
                0.0,
                slot,
                source,
                seed=self.rng.random(),
            )
        )

    def _launch_beam(
        self, definition: WeaponDef, side: str, start: Point, end: Point, slot: int, source: str
    ) -> None:
        length = math.dist(start, end) or 1.0
        reach = min(definition.length, length) if source == "drone" else definition.length
        end = (
            start[0] + (end[0] - start[0]) / length * reach,
            start[1] + (end[1] - start[1]) / length * reach,
        )
        self.beams.append(
            BeamShot(definition, side, start, end, 0.5 + 0.2 * definition.length, slot, source)
        )

    def _tick_projectiles(self, dt: float) -> None:
        for shot in self.projectiles:
            if shot.delay > 0:
                shot.delay -= dt
                continue
            if not shot.launched:
                shot.launched = True
                self.emit(
                    "launch_" + shot.definition.kind,
                    shot.side,
                    value=shot.slot,
                    color=shot.definition.color,
                )
            before = shot.progress
            shot.progress += dt / shot.travel
            target = self.other(shot.side)
            if target is None:
                shot.done = True
                continue
            if shot.missed is None and shot.progress >= SHIELD_POINT > before:
                self._resolve_approach(shot, target)
            if shot.done:
                continue
            if shot.missed is False and shot.progress >= 1.0:
                if shot.room is None:  # scattered past the hull
                    shot.missed = True
                    self.emit("miss", target.side, shot.target, "Daneben!")
                    continue
                shot.done = True
                if self.result is None or shot.side == "enemy":
                    self.hit_room(target, shot.room, shot.definition, shot.target, shot.source)
                    for room_id in self.blast_rooms(shot.definition, target, shot.target):
                        self._shake(target, room_id, shot.definition)
            elif shot.progress >= 1.7:
                shot.done = True
        self.projectiles = [p for p in self.projectiles if not p.done]

    def _resolve_approach(self, shot: Projectile, target: Ship) -> None:
        definition = shot.definition
        if self.rng.random() * 100 < target.evasion:
            shot.missed = True
            if definition.kind == "bomb":
                shot.done = True
            target.train("pilot")
            target.train("engines")
            self.emit("miss", target.side, shot.target, "Daneben!")
            target.situation_bark("miss", 0.08)
            return
        shot.missed = False
        if definition.kind == "bomb":
            return
        if target.supershield > 0:
            loss = max(1, definition.damage + definition.ion)
            target.supershield = max(0, target.supershield - loss)
            shot.done = True
            self.emit("supershield_hit", target.side, shot.target, color=definition.color)
            return
        if target.shields > definition.pierce:
            target.shields -= 1
            shot.done = True
            target.train("shields")
            self.emit("shield_hit", target.side, shot.target, color=definition.color)
            if definition.ion:
                room = target.layout.room_of("shields")
                if room:
                    target.ion_system(room, definition.ion)

    def _shake(self, target: Ship, room_id: int, definition: WeaponDef) -> None:
        """Half the effect of an explosion for a neighbouring room, without extra hull damage."""
        room = target.layout.rooms[room_id]

        def half(value: float) -> int:
            return max(1, int(value) // 2) if value > 0 else 0

        target.damage_system(room, half(definition.damage + definition.system_damage))
        target.ion_system(room, half(definition.ion))
        hurt = definition.crew_damage
        hurt = definition.damage * 15 if hurt is None else hurt
        for member in list(target.crew_in(room_id)):
            if hurt > 0:
                target.hurt(member, hurt / 2)
            if definition.stun and not member.dead:
                member.stun = max(member.stun, definition.stun / 2)

    def hit_room(
        self,
        target: Ship,
        room_id: int,
        definition: WeaponDef,
        pos: Point,
        source: str = "weapon",
        damage: int | None = None,
    ) -> None:
        """Applies all effects of a hit to a room."""
        room = target.layout.rooms[room_id]
        amount = definition.damage if damage is None else damage
        system = target.system_in(room)
        hull = amount * 2 if definition.hull_bonus and system is None else amount
        target.damage_hull(hull)
        target.damage_system(room, amount + definition.system_damage)
        target.ion_system(room, definition.ion)
        crew_damage = definition.crew_damage if definition.crew_damage is not None else amount * 15
        if source == "beam" and definition.crew_damage is None:
            crew_damage = amount * 10
        for member in list(target.crew_in(room.id)):
            if definition.id == "bomb_heal" and member.side == target.side != "player":
                continue
            if crew_damage:
                target.hurt(member, crew_damage)
            if definition.stun and not member.dead:
                member.stun = max(member.stun, definition.stun)
                member.say(self.rng.choice(SITUATION_BARKS["stun"]))
        fires = int(definition.fire) + (1 if self.rng.random() < definition.fire % 1 else 0)
        for _ in range(fires):
            target.start_fire(room)
        if self.rng.random() < definition.breach:
            target.start_breach(room)
        self.emit("hit", target.side, pos, value=hull, color=definition.color)
        if hull:
            target.situation_bark("hit", 0.12)

    def _tick_beams(self, dt: float) -> None:
        for beam in self.beams:
            beam.time += dt
            target = self.other(beam.side)
            if target is None or (self.result and beam.side == "player"):
                beam.time = beam.duration + 1
                continue
            x, y = beam.point
            room_id = target.layout.cell_room.get((math.floor(x), math.floor(y)))
            if room_id is None or room_id in beam.hit:
                continue
            beam.hit.add(room_id)
            blocked = target.shields + (99 if target.supershield > 0 else 0)
            definition = beam.definition
            if target.supershield > 0:
                target.supershield = max(0, target.supershield - max(1, definition.damage))
            if definition.damage:
                damage = max(0, definition.damage - blocked)
                if damage:
                    self.hit_room(target, room_id, definition, (x, y), "beam", damage)
                else:
                    self.emit("beam_blocked", target.side, (x, y), color=definition.color)
            elif blocked == 0:
                self.hit_room(target, room_id, definition, (x, y), "beam", 0)
            else:
                self.emit("beam_blocked", target.side, (x, y), color=definition.color)
        self.beams = [b for b in self.beams if b.time < b.duration]

    # ------------------------------------------------------------------ drones
    def deploy_drone(self, side: str, slot: int) -> str | None:
        """Powers and launches a drone. Returns an error text or None."""
        ship = self.ship(side)
        drone = ship.drones[slot]
        if drone.powered:
            ship.toggle_drone(drone)
            return None
        if not drone.deployed:
            if drone.dead > 0:
                return f"Drohne wird noch aus Resten geschweißt ({drone.dead:.0f} s)"
            if drone.definition.kind in ("combat", "beam", "ion", "boarder") and not self.active:
                return "Kein Gegner in Reichweite"
            if ship.res.drone_parts < 1:
                return "Keine Drohnenteile mehr"
        if not ship.toggle_drone(drone):
            return "Nicht genug Energie"
        if not drone.deployed:
            ship.res.drone_parts -= 1
            drone.deployed = True
            drone.charge = 0.0
            drone.uses = 3
            self.emit("drone_launch", side)
            self._spawn_body(ship, drone)
        return None

    def _spawn_body(self, ship: Ship, drone: Drone) -> None:
        kind = drone.definition.kind
        if kind in ("repair", "guard"):
            body = hire("bot_" + kind, self.rng, side=ship.side)
            body.from_drone = True
            drone.body = body
            room = ship.layout.room_of("drones")
            if room is None or not ship.place(body, room.id):
                next((r for r in ship.layout.rooms if ship.place(body, r.id)), None)
        elif kind == "boarder":
            target = self.other(ship.side)
            if target is None:
                return
            body = hire("bot_boarder", self.rng, side=ship.side)
            body.from_drone = True
            drone.body = body
            rooms = target.layout.rooms[:]
            self.rng.shuffle(rooms)
            for room in rooms:
                if target.place(body, room.id):
                    target.start_breach(room)
                    self.emit("board", target.side, room.center)
                    break

    def _tick_drones(self, ship: Ship, dt: float) -> None:
        system = ship.systems.get("drones")
        jammed = system is not None and system.hacked > 0
        for slot, drone in enumerate(ship.drones):
            drone.dead = max(0.0, drone.dead - dt)
            drone.flash = max(0.0, drone.flash - dt)
            if not drone.deployed:
                continue
            if drone.body and drone.body.dead:
                drone.deployed, drone.body, drone.dead = False, None, 10.0
                if drone.powered:
                    ship.toggle_drone(drone)
                continue
            if drone.body:
                drone.body.stun = 0.5 if not drone.powered or jammed else 0.0
                if drone.powered and not jammed:
                    self._steer_body(ship, drone)
                continue
            if not drone.powered or jammed:
                continue
            drone.angle += dt * 0.7 * drone.definition.speed
            drone.charge += dt
            self._run_drone(ship, drone, slot, drone.definition)

    def _run_drone(self, ship: Ship, drone: Drone, slot: int, definition: DroneDef) -> None:
        target = self.other(ship.side)
        if target is None:
            return
        if definition.kind in DRONE_SHOTS and drone.charge >= definition.cooldown:
            if target.cloaked > 0:
                return
            drone.charge = 0.0
            drone.flash = 0.3
            room = self.rng.choice(target.layout.rooms)
            shot = DRONE_SHOTS[definition.kind]
            if definition.kind == "beam":
                other = target.layout.rooms[self.rng.choice(target.layout.neighbours(room.id))]
                self._launch_beam(shot, ship.side, room.center, other.center, slot, "drone")
            else:
                self._launch(shot, ship.side, room.center, 0.9, 0.0, slot, "drone")
            self.emit("fire_" + shot.kind, ship.side, value=slot, color=shot.color)
        elif definition.kind == "defense" and drone.charge >= definition.cooldown:
            kinds = (
                ("missile",)
                if definition.id == "defense_1"
                else ("missile", "laser", "ion", "flak")
            )
            for shot in self.projectiles:
                if (
                    shot.side != ship.side
                    and shot.definition.kind in kinds
                    and 0.45 < shot.progress < SHIELD_POINT
                ):
                    shot.done = True
                    drone.charge = 0.0
                    drone.flash = 0.3
                    self.emit(
                        "intercept",
                        ship.side,
                        shot.target,
                        "Abgefangen!",
                        shot.progress,
                    )
                    break
        elif definition.kind == "hull" and drone.charge >= definition.cooldown:
            drone.charge = 0.0
            if drone.uses > 0 and ship.hull < ship.hull_max:
                drone.uses -= 1
                ship.hull += 1
                drone.flash = 0.6
                self.emit("hull_repair", ship.side, text="+1 Hülle")
                if drone.uses == 0:
                    drone.deployed, drone.dead = False, 25.0
                    ship.toggle_drone(drone)
        elif definition.kind == "shield" and drone.charge >= definition.cooldown:
            drone.charge = 0.0
            if ship.supershield < 5:
                ship.supershield += 1
                drone.flash = 0.6

    def _steer_body(self, ship: Ship, drone: Drone) -> None:
        body = drone.body
        if body is None or body.path:
            return
        if drone.definition.kind == "boarder":
            target = self.other(ship.side)
            if target and body in target.crew:
                steer_intruder(target, body, self.rng)
            return
        here = ship.layout.cell_room[body.cell]
        if drone.definition.kind == "repair":
            broken = [
                r
                for r in ship.layout.rooms
                if r.fires or r.breaches or ((s := ship.system_in(r)) and s.damage > 0)
            ]
        else:
            broken = [ship.room_at(c.cell) for c in ship.intruders]
        if broken and here not in [r.id for r in broken]:
            ship.order_move(body, min(broken, key=lambda r: math.dist(r.center, body.pos)).id)

    # --------------------------------------------------------------- abilities
    def can_use(self, side: str, system_id: str) -> str | None:
        """Returns None when the ability is ready, else the reason why not."""
        ship = self.ship(side)
        system = ship.systems.get(system_id)
        if system is None:
            return "Nicht eingebaut"
        if system.effective <= 0:
            return "Keine Energie"
        if system.active > 0:
            return "Läuft gerade"
        if system.cooldown > 0:
            return f"Lädt noch {system.cooldown:.0f} s"
        if system.locked:
            return "Durch Ionen blockiert"
        if system_id != "battery" and not self.active:
            return "Kein Gegner in Reichweite"
        return None

    def use_cloak(self, side: str) -> bool:
        if self.can_use(side, "cloaking"):
            return False
        ship = self.ship(side)
        system = ship.systems["cloaking"]
        ship.cloaked = CLOAK_SECONDS[min(3, system.effective)]
        system.active = ship.cloaked
        system.cooldown = CLOAK_COOLDOWN
        ship.situation_bark("cloak")
        self.emit("cloak", side)
        return True

    def use_battery(self, side: str) -> bool:
        if self.can_use(side, "battery"):
            return False
        ship = self.ship(side)
        system = ship.systems["battery"]
        ship.battery_power = 2 * system.effective
        system.active = BATTERY_SECONDS
        self.emit("battery", side)
        return True

    def teleport_capacity(self, side: str) -> int:
        room = self.ship(side).layout.room_of("teleporter")
        return room.w * room.h if room else 0

    def teleport_out(self, side: str, room_id: int) -> int:
        """Beams everyone from the teleporter room to an enemy room. Returns how many went."""
        ship, target = self.ship(side), self.other(side)
        pad = ship.layout.room_of("teleporter")
        if self.can_use(side, "teleporter") or target is None or pad is None or not self.active:
            return 0
        if target.supershield > 0:
            self.emit("text", side, pad.center, "Zusatzschild blockiert!")
            return 0
        travellers = [
            c for c in ship.crew_in(pad.id) if c.side == side and not c.path and not c.from_drone
        ]
        moved = self._beam(ship, target, travellers, room_id)
        if moved:
            ship.systems["teleporter"].cooldown = TELEPORT_COOLDOWN[
                min(3, ship.systems["teleporter"].effective)
            ]
        return moved

    def teleport_back(self, side: str, room_id: int) -> int:
        """Beams own boarders standing in an enemy room back home."""
        ship, target = self.ship(side), self.other(side)
        pad = ship.layout.room_of("teleporter")
        if self.can_use(side, "teleporter") or target is None or pad is None:
            return 0
        travellers = [c for c in target.crew_in(room_id) if c.side == side and not c.from_drone]
        moved = self._beam(target, ship, travellers, pad.id)
        if moved:
            ship.systems["teleporter"].cooldown = TELEPORT_COOLDOWN[
                min(3, ship.systems["teleporter"].effective)
            ]
        return moved

    def _beam(self, source: Ship, target: Ship, travellers: list[Crew], room_id: int) -> int:
        moved = 0
        for member in travellers:
            old = member.pos
            source.crew.remove(member)
            rooms = [room_id, *target.layout.neighbours(room_id)]
            if not any(target.place(member, r) for r in rooms):
                source.crew.append(member)
                continue
            moved += 1
            owner = self.ship(member.side)
            if owner.augment("tele_heal"):
                target.hurt(member, -owner.augment("tele_heal"))
            self.emit("teleport", source.side, old)
            self.emit("teleport", target.side, member.pos)
        return moved

    def launch_hack(self, side: str, system_id: str) -> str | None:
        """Sends the probe to an enemy system."""
        problem = self.can_use(side, "hacking")
        if problem:
            return problem
        ship, target = self.ship(side), self.other(side)
        if self.hacks[side] or side in self.hack_flight:
            return "Die Sonde ist schon unterwegs"
        if target is None or system_id not in target.systems:
            return "Dort gibt es nichts zu hacken"
        if ship.res.drone_parts < 1:
            return "Keine Drohnenteile mehr"
        ship.res.drone_parts -= 1
        self.hacks[side] = system_id
        self.hack_flight[side] = 2.0
        self.emit("hack_launch", side)
        return None

    def pulse_hack(self, side: str) -> str | None:
        """Activates an attached probe."""
        problem = self.can_use(side, "hacking")
        if problem:
            return problem
        target, system_id = self.other(side), self.hacks[side]
        if target is None or system_id is None or side in self.hack_flight:
            return "Sonde noch nicht angedockt"
        system = self.ship(side).systems["hacking"]
        seconds = HACK_SECONDS[min(3, system.effective)]
        target.systems[system_id].hacked = seconds
        system.active = seconds
        system.cooldown = HACK_COOLDOWN
        room = target.layout.room_of(system_id)
        self.emit("hack", target.side, room.center if room else (0, 0), "Zweifel werden gesät …")
        if system_id == "mind":
            for member in [*self.player.crew, *(self.enemy.crew if self.enemy else [])]:
                if member.side == side:
                    member.charmed = 0.0
        return None

    def _tick_hacks(self, dt: float) -> None:
        for side in list(self.hack_flight):
            self.hack_flight[side] -= dt
            if self.hack_flight[side] > 0:
                continue
            del self.hack_flight[side]
            target, system_id = self.other(side), self.hacks[side]
            if target is None or system_id is None:
                continue
            if target.supershield > 0:
                self.hacks[side] = None
                self.emit("text", target.side, (2, 2), "Sonde abgeprallt!")
                continue
            target.systems[system_id].probe = True
            room = target.layout.room_of(system_id)
            self.emit(
                "hack_attached", target.side, room.center if room else (0, 0), "Sonde angedockt"
            )

    def mind_control(self, side: str, victim: Crew) -> str | None:
        problem = self.can_use(side, "mind")
        if problem:
            return problem
        if victim.species.telepathic:
            return "Glibberaner sind immun: In ihrem Kopf ist es schon voll"
        if victim.from_drone:
            return "Drohnen haben keine Gedanken"
        if victim.fights_for == side:
            return "Der ist schon auf unserer Seite"
        system = self.ship(side).systems["mind"]
        level = min(3, system.effective)
        victim.charmed = MIND_SECONDS[level]
        victim.charm_power = MIND_POWER[level]
        victim.path, victim.target = [], None
        victim.say(self.rng.choice(SITUATION_BARKS["charm"]), 4)
        system.active = MIND_SECONDS[level]
        system.cooldown = MIND_COOLDOWN
        self.emit("mind", victim.aboard, victim.pos)
        return None

    # --------------------------------------------------------------------- end
    def _check_end(self) -> None:
        if self.player.hull <= 0:
            self.result = "player_dead"
            return
        if not self.player.own_crew and not self._crew_away():
            self.result = "player_dead"
            return
        if not self.active or self.enemy is None:
            return
        if self.enemy.hull <= 0:
            self.result = "destroyed"
            self.emit(
                "explosion", "enemy", (self.enemy.layout.width / 2, self.enemy.layout.height / 2)
            )
        elif not self.enemy.automated and not self._enemy_alive():
            self.result = "crew_dead"

    def _enemy_alive(self) -> bool:
        crews = [*self.player.crew, *(self.enemy.crew if self.enemy else [])]
        return any(c.side == "enemy" and not c.from_drone for c in crews)

    def _crew_away(self) -> list[Crew]:
        return (
            [c for c in self.enemy.crew if c.side == "player" and not c.from_drone]
            if self.enemy
            else []
        )

    def finish(self) -> None:
        """Cleans up after the fight and brings boarders home when possible."""
        player = self.player
        if self.enemy and self.result == "crew_dead":
            for member in self._crew_away():
                self.enemy.crew.remove(member)
                for room in player.layout.rooms:
                    if player.place(member, room.id):
                        break
        for member in list(player.crew):
            if member.from_drone or member.side != "player":
                player.crew.remove(member)
            member.charmed = 0.0
            member.stun = 0.0
        for drone in player.drones:
            if drone.deployed and player.augment("drone_back"):
                player.res.drone_parts += 1
            if drone.powered:
                player.toggle_drone(drone)
            drone.deployed, drone.body, drone.charge = False, None, 0.0
        for system in player.systems.values():
            system.hacked, system.probe = 0.0, False
        for weapon in player.weapons:
            weapon.clear_aim()
        player.jump_charge = 1.0
        player.supershield = 0
        self.projectiles = [p for p in self.projectiles if p.side == "enemy" and p.launched]
        self.hostile = False
        if self.hazard == "ion_storm":
            return
        player.power_limit = None


def steer_intruder(ship: Ship, member: Crew, rng: random.Random) -> None:
    """Moves an intruder to the next worthwhile room."""
    room = ship.room_at(member.cell)
    if ship.crew_in(room.id, ship.side):
        return
    system = ship.system_in(room)
    if system and system.damage < system.level:
        return
    weights = {"weapons": 4, "shields": 5, "pilot": 3, "engines": 3, "oxygen": 2, "medbay": 2}
    options = [
        r
        for r in ship.layout.rooms
        if (s := ship.system_in(r)) and s.damage < s.level and r.id != room.id
    ]
    if options:
        goal = rng.choices(options, [weights.get(r.system or "", 1) for r in options])[0]
        ship.order_move(member, goal.id)
