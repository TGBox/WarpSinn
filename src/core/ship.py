"""Ship simulation: power, atmosphere, fire, repairs, crew work and melee."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from src.core.crew import BASE_SPEED, Crew, hire
from src.core.defs import DroneDef, ShipDef, SystemDef, WeaponDef
from src.core.layout import Cell, Door, Layout, Room
from src.data.gear import AUGMENTS, DRONES
from src.data.species import SITUATION_BARKS
from src.data.systems import EVASION, SYSTEMS
from src.data.weapons import WEAPONS

ION_SECONDS = 5.0
SHIELD_SECONDS = 2.0
REPAIR_SECONDS = 9.0
MELEE_DPS = 7.0
FIRE_DPS = 2.2
SUFFOCATION_DPS = 6.4
MEDBAY_HPS = (0.0, 6.0, 12.0, 18.0)
BATTERY_SECONDS = 30.0
ODD_BAR_BONUS = 0.2  # shield recharge from a bar that is not enough for a layer
GUN_CREW_BONUS = 0.1  # weapon charging per helper
MAX_GUN_HELPERS = 3
MANNABLE = ("pilot", "engines", "shields", "weapons")


@dataclass
class System:
    """Runtime state of an installed system."""

    id: str
    level: int
    power: int = 0  # reactor bars
    damage: int = 0
    repair: float = 0.0  # progress of the current repair, 0..1
    sabotage: float = 0.0  # progress of damage dealt by intruders or fire, 0..1
    ion: int = 0
    ion_timer: float = 0.0
    hacked: float = 0.0  # seconds of active disruption
    probe: bool = False  # an enemy hacking probe sits on the hull
    cooldown: float = 0.0
    active: float = 0.0  # remaining duration of an activated ability
    bonus: int = 0  # power supplied by Lumenauts
    lost: int = 0  # bars cut by damage that return after the repair

    @property
    def definition(self) -> SystemDef:
        return SYSTEMS.get(self.id) or ARTILLERY

    @property
    def subsystem(self) -> bool:
        return self.definition.subsystem

    @property
    def usable(self) -> int:
        """Bars that are neither damaged nor ionised."""
        return max(0, self.level - self.damage - self.ion)

    @property
    def effective(self) -> int:
        """Bars that actually do something right now."""
        if self.hacked > 0:
            return 0
        if self.subsystem:
            return self.usable
        return min(self.usable, self.power + self.bonus)

    @property
    def locked(self) -> bool:
        return self.ion > 0

    def add_ion(self, amount: int) -> None:
        self.ion = min(self.ion + amount, 9)
        self.ion_timer = ION_SECONDS


ARTILLERY = SystemDef(
    "artillery",
    "Artillerie",
    "Hier wird die Rechnung geschrieben.",
    4,
    (0, 0, 0),
    subsystem=True,
    levels=("", "", "", ""),
)


@dataclass
class Weapon:
    """A mounted weapon."""

    definition: WeaponDef
    powered: bool = False
    charge: float = 0.0
    stored: int = 0
    autofire: bool = True  # fires whenever loaded, otherwise waits for the command
    target_room: int | None = None
    target_point: tuple[float, float] | None = None  # exact spot, None aims at the room center
    beam: tuple[tuple[float, float], tuple[float, float]] | None = None
    chain: int = 0
    recoil: float = 0.0
    room: str | None = None  # boss artillery room that must be intact
    cut: bool = False  # switched off by damage, returns after the repair

    @property
    def id(self) -> str:
        return self.definition.id

    @property
    def ready(self) -> bool:
        return self.stored > 0

    def clear_aim(self) -> None:
        self.target_room, self.target_point, self.beam = None, None, None

    @property
    def cooldown(self) -> float:
        base = self.definition.cooldown
        return max(6.0, base - 2.5 * self.chain) if self.id == "chain" else base


@dataclass
class Drone:
    """A drone schematic in a slot plus its state in the current battle."""

    definition: DroneDef
    powered: bool = False
    deployed: bool = False
    charge: float = 0.0
    angle: float = 0.0
    dead: float = 0.0  # seconds until it may be deployed again
    uses: int = 3
    body: Crew | None = None
    flash: float = 0.0
    cut: bool = False  # switched off by damage, returns after the repair

    @property
    def id(self) -> str:
        return self.definition.id


@dataclass
class Notice:
    """Something the user interface may want to show or play."""

    kind: str
    side: str = "player"
    text: str = ""
    pos: tuple[float, float] | None = None  # in cell units on ``side``'s ship
    value: float = 0.0


@dataclass
class Resources:
    scrap: int = 0
    fuel: int = 0
    missiles: int = 0
    drone_parts: int = 0


class Ship:
    """A ship with everything on board."""

    def __init__(
        self, definition: ShipDef, side: str, rng: random.Random, crew: list[Crew] | None = None
    ) -> None:
        self.definition = definition
        self.side = side
        self.rng = rng
        self.name = definition.name
        self.layout = Layout(definition.layout, definition.rooms, definition.airlocks)
        self.hull = self.hull_max = definition.hull
        self.reactor = definition.reactor
        self.systems = {sid: System(sid, level) for sid, level in definition.systems.items()}
        self.weapons: list[Weapon] = [Weapon(WEAPONS[w]) for w in definition.weapons]
        self.drones: list[Drone] = [Drone(DRONES[d]) for d in definition.drones]
        self.augments: list[str] = list(definition.augments)
        self.res = Resources(missiles=definition.missiles, drone_parts=definition.drone_parts)
        self.crew: list[Crew] = []  # everyone standing on this ship, friend or foe
        self.shields = 0
        self.shield_timer = 0.0
        self.supershield = 0
        self.cloaked = 0.0
        self.jump_charge = 0.0
        self.battery_power = 0
        self.power_limit: int | None = None  # ion storms halve the reactor
        self.notices: list[Notice] = []
        self.shake = 0.0
        self.air_supply = True
        taken: set[str] = set()
        if crew is None:
            crew = []
            for species in definition.crew:
                member = hire(species, rng, taken, side)
                taken.add(member.name)
                crew.append(member)
            self.crew = crew
            self.assign_stations()
        else:
            self.crew = crew
        if not crew and side == "enemy":  # automated ship: no crew, no air
            self.air_supply = False
            for room in self.layout.rooms:
                room.oxygen = 0.0
        self.default_power()
        self.shields = self.shield_max

    # ------------------------------------------------------------------ helpers
    def notify(
        self, kind: str, text: str = "", pos: tuple[float, float] | None = None, value: float = 0.0
    ) -> None:
        self.notices.append(Notice(kind, self.side, text, pos, value))

    def augment(self, effect: str) -> float:
        """Sum of an augment effect over all installed augments."""
        return sum(AUGMENTS[a].effects.get(effect, 0.0) for a in self.augments)

    def level(self, system: str) -> int:
        return self.systems[system].level if system in self.systems else 0

    def effective(self, system: str) -> int:
        return self.systems[system].effective if system in self.systems else 0

    @property
    def own_crew(self) -> list[Crew]:
        return [c for c in self.crew if c.side == self.side and not c.dead]

    @property
    def intruders(self) -> list[Crew]:
        return [c for c in self.crew if c.fights_for != self.side and not c.dead]

    @property
    def automated(self) -> bool:
        return not self.definition.crew

    def room_at(self, cell: Cell) -> Room:
        return self.layout.rooms[self.layout.cell_room[cell]]

    def crew_in(self, room_id: int, side: str | None = None) -> list[Crew]:
        return [
            c
            for c in self.crew
            if not c.dead
            and self.layout.cell_room[c.cell] == room_id
            and (side is None or c.fights_for == side)
        ]

    def system_in(self, room: Room) -> System | None:
        return self.systems.get(room.system) if room.system else None

    # ------------------------------------------------------------------- power
    @property
    def reactor_total(self) -> int:
        total = self.reactor
        if self.power_limit is not None:
            total = min(total, self.power_limit)
        return total + self.battery_power

    @property
    def power_used(self) -> int:
        return sum(s.power for s in self.systems.values() if not s.subsystem)

    @property
    def power_free(self) -> int:
        return self.reactor_total - self.power_used

    def add_power(self, system_id: str, whole: bool = False) -> bool:
        """Raises a system by one step. Shields take a whole layer (two bars) when it fits."""
        system = self.systems.get(system_id)
        if system is None or system.subsystem or system.locked:
            return False
        if system_id == "weapons":
            return self._power_next_weapon()
        if system_id == "drones":
            return self._power_next_drone()
        step = 1
        room = min(system.usable - system.power - system.bonus, self.power_free)
        if system_id == "shields" and (system.power + system.bonus) % 2 == 0:
            step = 2 if room >= 2 or whole else 1
        if room < step:
            return False
        system.power += step
        system.lost = max(0, system.lost - step)
        return True

    def remove_power(self, system_id: str) -> bool:
        system = self.systems.get(system_id)
        if system is None or system.subsystem or system.locked or system.power <= 0:
            return False
        if system_id == "weapons":
            for weapon in reversed(self.weapons):
                if weapon.powered:
                    self.toggle_weapon(weapon)
                    return True
            system.power = 0
            return True
        if system_id == "drones":
            for drone in reversed(self.drones):
                if drone.powered:
                    self.toggle_drone(drone)
                    return True
            system.power = 0
            return True
        step = 1
        if system_id == "shields":
            step = 2 if (system.power + system.bonus) % 2 == 0 else 1
        system.power = max(0, system.power - step)
        system.lost = 0
        return True

    def _power_next_weapon(self) -> bool:
        return any(not w.powered and self.toggle_weapon(w) for w in self.weapons)

    def _power_next_drone(self) -> bool:
        return any(not d.powered and self.toggle_drone(d) for d in self.drones)

    def _slot_power(self, items: list[Weapon] | list[Drone]) -> int:
        return sum(i.definition.power for i in items if i.powered)

    def toggle_weapon(self, weapon: Weapon) -> bool:
        """Switches a weapon on or off. Returns False when there is not enough power."""
        return self._toggle(self.systems.get("weapons"), self.weapons, weapon)

    def toggle_drone(self, drone: Drone) -> bool:
        """Powers a drone. Deployment itself happens in the battle."""
        return self._toggle(self.systems.get("drones"), self.drones, drone)

    def _toggle(self, system: System | None, items: list, item: Weapon | Drone) -> bool:
        if system is None or system.locked:
            return False
        item.cut = False
        if item.powered:
            item.powered = False
            system.power = max(0, self._slot_power(items) - system.bonus)
            return True
        need = self._slot_power(items) + item.definition.power
        if need > system.usable:
            return False
        extra = max(0, need - system.bonus) - system.power
        if extra > self.power_free:
            return False
        item.powered = True
        system.power += max(0, extra)
        return True

    def enforce_power(self) -> None:
        """Drops power that no longer fits after damage, ion or reactor loss."""
        for system in self.systems.values():
            if system.subsystem:
                continue
            limit = max(0, system.level - system.damage - system.bonus)
            if system.id not in ("weapons", "drones"):
                system.lost += max(0, system.power - limit)
                system.power = min(system.power, limit)
        for system_id, items in (("weapons", self.weapons), ("drones", self.drones)):
            system = self.systems.get(system_id)
            if system is None:
                continue
            capacity = max(0, system.level - system.damage)
            for item in reversed(items):
                if self._slot_power(items) <= capacity:
                    break
                item.cut |= item.powered
                item.powered = False
            system.power = min(max(0, self._slot_power(items) - system.bonus), capacity)
        order = (
            "mind",
            "hacking",
            "cloaking",
            "teleporter",
            "drones",
            "medbay",
            "engines",
            "weapons",
            "shields",
            "oxygen",
        )
        for system_id in order:
            while (
                self.power_free < 0
                and self.systems.get(system_id)
                and self.systems[system_id].power > 0
            ):
                system = self.systems[system_id]
                items = {"weapons": self.weapons, "drones": self.drones}.get(system_id)
                if items is None:
                    system.power -= 1
                    system.lost += 1
                    continue
                powered = [i for i in items if i.powered]
                if not powered:
                    system.power = 0
                    break
                powered[-1].powered = False
                powered[-1].cut = True
                system.power = max(0, self._slot_power(items) - system.bonus)

    def restore_power(self) -> None:
        """Gives repaired systems back the power they had before the damage."""
        for system in self.systems.values():
            if system.lost > 0 and not system.locked:
                room = system.level - system.damage - system.power - system.bonus
                bars = max(0, min(system.lost, room, self.power_free))
                system.power += bars
                system.lost -= bars
        for items, toggle in ((self.weapons, self.toggle_weapon), (self.drones, self.toggle_drone)):
            for item in items:
                if item.cut and not item.powered and not toggle(item):  # type: ignore[operator]
                    item.cut = True

    def default_power(self) -> None:
        """Sensible power distribution for a fresh ship."""
        self.update_bonus()
        self.enforce_power()
        for system_id in (
            "shields",
            "oxygen",
            "weapons",
            "engines",
            "teleporter",
            "cloaking",
            "hacking",
            "mind",
            "drones",
            "medbay",
        ):
            if system_id == "drones" and self.side == "player":
                continue
            while self.add_power(system_id, whole=True):
                pass
        self.add_power("shields")  # a spare bar still speeds up the recharge

    def update_bonus(self) -> None:
        for system in self.systems.values():
            system.bonus = 0
        for member in self.own_crew:
            if member.species.power and not member.moving and member.charmed <= 0:
                system = self.system_in(self.room_at(member.cell))
                if system and not system.subsystem:
                    system.bonus = (
                        min(system.level - system.damage, system.bonus + 1)
                        if system.level > system.damage
                        else 0
                    )
        for system in self.systems.values():
            if (
                not system.subsystem
                and system.bonus
                and system.power + system.bonus > system.level - system.damage
            ):
                system.power = max(0, system.level - system.damage - system.bonus)

    # ----------------------------------------------------------------- manning
    def operator(self, system_id: str) -> Crew | None:
        """Best crew member working at a system."""
        room = self.layout.room_of(system_id)
        system = self.systems.get(system_id)
        if room is None or system is None or system.damage >= system.level:
            return None
        staff = [c for c in self.crew_in(room.id, self.side) if self._works(c)]
        return (
            max(staff, key=lambda c: c.level(system_id), default=None)
            if system_id in MANNABLE
            else None
        )

    def staff(self, system_id: str) -> int:
        """Number of crew members working at a system."""
        if self.operator(system_id) is None:
            return 0
        room = self.layout.room_of(system_id)
        return sum(self._works(c) for c in self.crew_in(room.id, self.side)) if room else 0

    @staticmethod
    def _works(member: Crew) -> bool:
        return (
            not member.moving
            and member.stun <= 0
            and member.action in ("idle", "man")
            and not member.from_drone
        )

    def skill_bonus(self, system_id: str) -> float:
        """Bonus from the operator: 10 %, 15 % or 20 %."""
        worker = self.operator(system_id)
        return 0.0 if worker is None else 0.10 + 0.05 * worker.level(system_id)

    @property
    def gun_crew_bonus(self) -> float:
        """Faster charging for every helper beside the gunner."""
        return GUN_CREW_BONUS * min(MAX_GUN_HELPERS, max(0, self.staff("weapons") - 1))

    def train(self, system_id: str, amount: float = 1.0) -> None:
        worker = self.operator(system_id)
        if worker and worker.side == self.side and worker.learn(system_id, amount):
            self.notify("levelup", worker.name, worker.pos)

    @property
    def piloted(self) -> float:
        """Share of the evasion the cockpit delivers."""
        pilot = self.systems.get("pilot")
        if pilot is None or pilot.hacked > 0 or pilot.usable <= 0:
            return 0.0
        if self.operator("pilot") or self.automated:
            return 1.0
        return (0.0, 0.0, 0.5, 0.8)[pilot.usable]

    @property
    def evasion(self) -> int:
        engines = self.effective("engines")
        value = EVASION[engines] * self.piloted if engines else 0.0
        if engines and self.piloted:
            value += 50 * (self.skill_bonus("pilot") + self.skill_bonus("engines"))
        if self.cloaked > 0:
            value += 60
        return min(100, round(value))

    @property
    def shield_max(self) -> int:
        """Two bars make one layer. Every helper beside the operator adds one, up to one per bar."""
        bars = self.effective("shields")
        layers = bars // 2
        return min(bars, layers + max(0, self.staff("shields") - 1)) if layers else 0

    @property
    def oxygen_average(self) -> float:
        rooms = self.layout.rooms
        cells = sum(r.w * r.h for r in rooms)
        return sum(r.oxygen * r.w * r.h for r in rooms) / cells

    # ---------------------------------------------------------------- movement
    def free_cell(self, room_id: int, side: str, ignore: Crew | None = None) -> Cell | None:
        """First cell of a room not claimed by someone of the same allegiance."""
        taken = {
            (c.target or c.cell)
            for c in self.crew
            if c.side == side and c is not ignore and not c.dead
        }
        return next((cell for cell in self.layout.rooms[room_id].cells if cell not in taken), None)

    def order_move(self, member: Crew, room_id: int) -> bool:
        """Sends someone to a room. Returns False when it is full."""
        current = member.target or member.cell
        if self.layout.cell_room[current] == room_id:
            return True
        cell = self.free_cell(room_id, member.side, member)
        if cell is None:
            return False
        start = member.path[0] if member.path else member.cell
        path = self.layout.path(start, cell)
        member.path = ([start] if member.path else []) + path
        member.target = cell
        return True

    def place(self, member: Crew, room_id: int) -> bool:
        """Puts someone into a room instantly."""
        cell = self.free_cell(room_id, member.side, member)
        if cell is None:
            return False
        member.cell = cell
        member.pos = (float(cell[0]), float(cell[1]))
        member.path, member.target = [], None
        member.aboard = self.side
        if member not in self.crew:
            self.crew.append(member)
        return True

    def assign_stations(self) -> None:
        """Distributes the crew to the most useful rooms."""
        order = [s for s in ("pilot", "weapons", "engines", "shields") if s in self.systems]
        order += [s for s in ("doors", "sensors", "oxygen", "medbay") if s in self.systems]
        rooms = [self.layout.room_of(s) for s in order]
        for i, member in enumerate(self.own_crew):
            room = rooms[i % len(rooms)]
            if room is not None and not self.place(member, room.id):
                next((r for r in self.layout.rooms if self.place(member, r.id)), None)
        self.save_stations()

    def save_stations(self) -> None:
        for member in self.own_crew:
            member.station = member.target or member.cell
            member.station_room = self.layout.cell_room[member.station]

    def return_to_stations(self) -> None:
        for member in self.own_crew:
            if member.station and not member.from_drone:
                self.order_move(member, self.layout.cell_room[member.station])

    # ------------------------------------------------------------------ damage
    def damage_hull(self, amount: int) -> None:
        if amount <= 0:
            return
        if self.rng.random() < self.augment("plating"):
            self.notify("plating", "Sargdeckel hält!")
            return
        self.hull = max(0, self.hull - amount)
        self.shake = min(1.0, self.shake + 0.35 * amount)

    def damage_system(self, room: Room, amount: int) -> None:
        system = self.system_in(room)
        if system is None or amount == 0:
            return
        if amount < 0:
            system.damage = max(0, system.damage + amount)
            return
        before = system.damage
        system.damage = min(system.level, system.damage + amount)
        system.repair = 0.0
        if system.damage >= system.level > before:
            self.notify("system_down", system.definition.name, room.center)
        self.enforce_power()

    def ion_system(self, room: Room, amount: int) -> None:
        system = self.system_in(room)
        if system is None or amount <= 0:
            return
        if self.rng.random() < self.augment("ion_resist"):
            self.notify("resist", "Gummistiefel!", room.center)
            return
        system.add_ion(amount)
        if system.id in ("weapons", "drones"):
            items = self.weapons if system.id == "weapons" else self.drones
            for item in reversed(items):
                if self._slot_power(items) <= system.usable:
                    break
                item.powered = False

    def start_fire(self, room: Room, cell: Cell | None = None) -> None:
        cell = cell or self.rng.choice(room.cells)
        if room.oxygen > 5:
            room.fires.setdefault(cell, 60.0)
            self.situation_bark("fire", 0.4)

    def start_breach(self, room: Room, cell: Cell | None = None) -> None:
        room.breaches.setdefault(cell or self.rng.choice(room.cells), 100.0)
        self.situation_bark("breach", 0.5)

    def hurt(self, member: Crew, amount: float) -> None:
        """Applies damage (or healing when negative) and handles death."""
        if member.dead:
            return
        if member.hp - amount < member.max_hp * 0.3 <= member.hp and amount > 0:
            member.say(self.rng.choice(SITUATION_BARKS["hurt"]))
        member.hp = min(member.max_hp, member.hp - amount)
        if amount > 1:
            member.hurt_flash = 0.25
        if member.hp <= 0:
            member.dead = True
            self.crew.remove(member)
            self.notify(
                "drone_lost" if member.from_drone else "death",
                member.name,
                member.pos,
                1.0 if member.side == "player" else 0.0,
            )

    def situation_bark(self, situation: str, chance: float = 1.0) -> None:
        """Lets a random crew member comment on what is going on."""
        speakers = [
            c for c in self.own_crew if c.bark_time <= 0 and c.stun <= 0 and not c.from_drone
        ]
        if speakers and self.rng.random() < chance:
            self.rng.choice(speakers).say(self.rng.choice(SITUATION_BARKS[situation]))

    # -------------------------------------------------------------------- tick
    def tick(self, dt: float) -> None:
        """Advances everything happening inside the ship."""
        self.shake = max(0.0, self.shake - dt * 1.6)
        self.update_bonus()
        self._tick_systems(dt)
        self._tick_shields(dt)
        self._tick_air(dt)
        self._tick_fire(dt)
        for member in list(self.crew):
            self._tick_crew(member, dt)
        for door in self.layout.doors:
            door.passing = max(0.0, door.passing - dt)
            if door.hp < 100 and not self.intruders:
                door.hp = min(100.0, door.hp + 20 * dt)
        self.enforce_power()

    def _tick_systems(self, dt: float) -> None:
        for system in self.systems.values():
            if system.ion > 0:
                system.ion_timer -= dt
                if system.ion_timer <= 0:
                    system.ion -= 1
                    system.ion_timer = ION_SECONDS
            system.hacked = max(0.0, system.hacked - dt)
            if system.active > 0:
                system.active -= dt
                if system.active <= 0:
                    self._ability_ended(system)
            elif system.cooldown > 0 and (system.effective > 0 or system.subsystem):
                system.cooldown = max(0.0, system.cooldown - dt)
        self.cloaked = max(0.0, self.cloaked - dt)
        self.restore_power()

    def _ability_ended(self, system: System) -> None:
        system.active = 0.0
        if system.id == "battery":
            self.battery_power = 0
            system.cooldown = 20.0
            self.enforce_power()

    def _tick_shields(self, dt: float) -> None:
        system = self.systems.get("shields")
        if system is None:
            self.shields = 0
            return
        maximum = self.shield_max
        if system.hacked > 0:
            self.shield_timer += dt
            if self.shield_timer > 1.0 and self.shields > 0:
                self.shields -= 1
                self.shield_timer = 0.0
            return
        if self.shields > maximum:
            self.shields = maximum
        elif self.shields < maximum:
            speed = 1 + self.skill_bonus("shields") + self.augment("shield_recharge")
            speed += ODD_BAR_BONUS * (self.effective("shields") % 2)
            self.shield_timer += dt * speed
            if self.shield_timer >= SHIELD_SECONDS:
                self.shields += 1
                self.shield_timer = 0.0
                self.notify("shield_up")
        else:
            self.shield_timer = 0.0

    def _tick_air(self, dt: float) -> None:
        rooms = self.layout.rooms
        flow = [0.0] * len(rooms)
        for door in self.layout.doors:
            if not door.open:
                continue
            if door.room_b is None:
                flow[door.room_a] -= 22.0
            else:
                a, b = rooms[door.room_a], rooms[door.room_b]
                delta = (a.oxygen - b.oxygen) * 0.9
                flow[a.id] -= delta * 4 / (a.w * a.h) * 0.8
                flow[b.id] += delta * 4 / (b.w * b.h) * 0.8
        level = self.effective("oxygen") if self.air_supply else 0
        system = self.systems.get("oxygen")
        refill = (-1.0, 1.6, 4.8, 9.6)[level] if self.air_supply else 0.0
        if system and system.hacked > 0:
            refill = -5.0
        for room in rooms:
            change = flow[room.id] + refill - 7.0 * len(room.breaches) - 1.2 * len(room.fires)
            suckers = sum(
                1
                for c in self.crew
                if c.species.drains_air and self.layout.cell_room[c.cell] == room.id
            )
            change -= 9.0 * suckers
            room.oxygen = max(0.0, min(100.0, room.oxygen + change * dt))

    def _tick_fire(self, dt: float) -> None:
        door_level = self.effective("doors")
        spread_through = (0.035, 0.02, 0.007, 0.002)[min(3, door_level)]
        sprinkler = self.augment("sprinkler") * 6
        for room in self.layout.rooms:
            if not room.fires:
                continue
            for cell in list(room.fires):
                room.fires[cell] += (9.0 if room.oxygen > 20 else -30.0) * dt - sprinkler * dt
                room.fires[cell] = min(100.0, room.fires[cell])
                if room.fires[cell] <= 0:
                    del room.fires[cell]
                    continue
                if room.fires[cell] > 70 and self.rng.random() < 0.06 * dt:
                    room.fires.setdefault(self.rng.choice(room.cells), 25.0)
                if self.rng.random() < spread_through * dt:
                    options = self.layout.neighbours(room.id)
                    if options:
                        self.start_fire(self.layout.rooms[self.rng.choice(options)])
            system = self.system_in(room)
            if system and room.fires and system.damage < system.level:
                system.sabotage += dt * 0.035 * len(room.fires)
                if system.sabotage >= 1:
                    system.sabotage = 0.0
                    self.damage_system(room, 1)
            for member in self.crew_in(room.id):
                if not member.species.fire_immune:
                    self.hurt(member, FIRE_DPS * len(room.fires) * dt)

    def _tick_crew(self, member: Crew, dt: float) -> None:
        if member.dead:
            return
        member.anim += dt
        member.bark_time = max(0.0, member.bark_time - dt)
        member.hurt_flash = max(0.0, member.hurt_flash - dt)
        was_charmed = member.charmed > 0
        member.charmed = max(0.0, member.charmed - dt)
        if was_charmed and member.charmed <= 0:
            member.path = member.path[:1]
            member.target = member.path[0] if member.path else None
        room = self.room_at(member.cell)
        if member.species.needs_air and room.oxygen < 6:
            self.hurt(
                member,
                SUFFOCATION_DPS
                * (1 - min(0.8, self.augment("masks") if member.side == self.side else 0))
                * dt,
            )
            if member.dead:
                self.notify(
                    "suffocated", member.name, member.pos, 1.0 if member.side == "player" else 0.0
                )
                return
            if self.rng.random() < 0.15 * dt:
                member.say(self.rng.choice(SITUATION_BARKS["no_air"]))
        if member.fights_for == self.side and not member.species.robot or member.side == self.side:
            self._heal(member, room, dt)
        if member.dead:
            return
        if member.stun > 0:
            member.stun -= dt
            member.action = "stun"
            return
        foes = [c for c in self.crew_in(room.id) if c.fights_for != member.fights_for]
        slowed = 0.6 if any(f.species.slows_enemies and f.stun <= 0 for f in foes) else 1.0
        if member.path:
            self._walk(member, dt * slowed)
            return
        if self.rng.random() < 0.0045 * dt and member.bark_time <= 0:
            member.say(self.rng.choice(member.species.barks))
        if foes:
            self._fight(member, foes, dt * slowed)
        elif member.fights_for != self.side:
            self._sabotage(member, room, dt)
        else:
            self._work(member, room, dt)

    def _heal(self, member: Crew, room: Room, dt: float) -> None:
        amount = self.augment("regen") if member.side == self.side else 0.0
        if room.system == "medbay":
            system = self.systems.get("medbay")
            if system and system.hacked > 0:
                amount -= 6.0
            elif system:
                amount += MEDBAY_HPS[min(3, system.effective)]
        if amount and (member.hp < member.max_hp or amount < 0):
            self.hurt(member, -amount * dt)

    def _walk(self, member: Crew, dt: float) -> None:
        goal = member.path[0]
        door = self.layout.door_between(member.cell, goal) if goal != member.cell else None
        if (
            door
            and not door.open
            and member.fights_for != self.side
            and self.effective("doors") >= 2
        ):
            door.hp -= (
                dt * 22 * member.species.combat / (1.0 if self.effective("doors") == 2 else 1.8)
            )
            member.action = "fight"
            if door.hp > 0:
                return
            door.hp, door.open = 40.0, True
        if door:
            door.passing = 0.35
        member.action = "walk"
        step = BASE_SPEED * member.species.speed * dt
        dx, dy = goal[0] - member.pos[0], goal[1] - member.pos[1]
        if dx:
            member.facing = 1 if dx > 0 else -1
        distance = abs(dx) + abs(dy)
        if distance <= step:
            member.pos = (float(goal[0]), float(goal[1]))
            member.cell = goal
            member.path.pop(0)
            if not member.path:
                member.target = None
        else:
            ratio = step / distance
            member.pos = (member.pos[0] + dx * ratio, member.pos[1] + dy * ratio)
            if distance < 0.5:
                member.cell = goal

    def _fight(self, member: Crew, foes: list[Crew], dt: float) -> None:
        member.action = "fight"
        foe = min(foes, key=lambda f: abs(f.pos[0] - member.pos[0]) + abs(f.pos[1] - member.pos[1]))
        member.facing = 1 if foe.pos[0] >= member.pos[0] else -1
        power = (
            member.species.combat
            * (1 + 0.1 * member.level("combat"))
            * (member.charm_power if member.charmed else 1)
        )
        self.hurt(foe, MELEE_DPS * power * dt)
        if foe.dead and not member.from_drone:
            if member.learn("combat"):
                self.notify("levelup", member.name, member.pos)
        elif self.rng.random() < 0.05 * dt and member.bark_time <= 0 and member.side == self.side:
            member.say(self.rng.choice(SITUATION_BARKS["fight"]))

    def _sabotage(self, member: Crew, room: Room, dt: float) -> None:
        system = self.system_in(room)
        if system and system.damage < system.level:
            member.action = "fight"
            system.sabotage += dt * 0.1 * member.species.combat
            if system.sabotage >= 1:
                system.sabotage = 0.0
                self.damage_system(room, 1)
        else:
            member.action = "idle"

    def _work(self, member: Crew, room: Room, dt: float) -> None:
        """Fire first, then the system, then holes, then manning the console."""
        speed = member.species.repair * (1 + 0.15 * member.level("repair"))
        if speed <= 0:
            member.action = "idle"
            return
        if room.fires:
            member.action = "extinguish"
            cell = min(
                room.fires, key=lambda c: abs(c[0] - member.pos[0]) + abs(c[1] - member.pos[1])
            )
            room.fires[cell] -= 32 * dt * max(0.8, speed)
            if room.fires[cell] <= 0:
                del room.fires[cell]
                self._train_repair(member, 0.5)
            return
        system = self.system_in(room)
        if system and system.damage > 0:
            member.action = "repair"
            system.repair += dt * speed / REPAIR_SECONDS
            if system.repair >= 1:
                system.repair = 0.0
                system.damage -= 1
                self._train_repair(member, 1.0)
                self.notify("repaired", system.definition.name, room.center)
            return
        if room.breaches:
            member.action = "repair"
            cell = next(iter(room.breaches))
            room.breaches[cell] -= 100 / 12 * speed * dt
            if room.breaches[cell] <= 0:
                del room.breaches[cell]
                self._train_repair(member, 1.0)
            return
        member.action = "man" if room.system in MANNABLE and room.system in self.systems else "idle"

    def _train_repair(self, member: Crew, amount: float) -> None:
        if not member.from_drone and member.learn("repair", amount):
            self.notify("levelup", member.name, member.pos)

    # ------------------------------------------------------------------- doors
    def toggle_door(self, door: Door) -> bool:
        system = self.systems.get("doors")
        if system is None or system.effective <= 0:
            return False
        door.open = not door.open
        return True

    def set_doors(self, opened: bool, airlocks: bool = False) -> None:
        if self.effective("doors") <= 0:
            return
        for door in self.layout.doors:
            if door.airlock == airlocks or not opened:
                door.open = opened

    @property
    def in_danger(self) -> bool:
        return any(r.fires or r.breaches for r in self.layout.rooms) or bool(self.intruders)


@dataclass
class Tally:
    """Counters for unlocks and the final score."""

    ships_destroyed: int = 0
    crews_killed: int = 0
    scrap_total: int = 0
    jumps: int = 0
    escapes: int = 0
    suffocated: int = 0
    crew_lost: int = 0
    nebula_sectors: int = 0
    events: int = 0
    crew_hired: int = 0
    extra: dict[str, int] = field(default_factory=dict)
