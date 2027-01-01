"""Enemy behaviour: targeting, crew work, boarding and special systems."""

from __future__ import annotations

import math
import random

from src.core.battle import Battle, steer_intruder
from src.core.crew import Crew
from src.core.defs import WeaponDef
from src.core.layout import Room
from src.core.ship import Ship

STATIONS = ("pilot", "weapons", "shields", "engines")


class EnemyAI:
    """Controls the enemy ship. Decisions are made a few times per second."""

    def __init__(self, battle: Battle, rng: random.Random, skill: float = 0.5) -> None:
        self.battle = battle
        self.rng = rng
        self.skill = skill  # 0 = random shots, 1 = always picks good targets
        self.timer = 0.0
        self.delays: dict[int, float] = {}
        self.board_timer = rng.uniform(6, 12)
        self.hack_timer = rng.uniform(5, 10)
        self.mind_timer = rng.uniform(8, 16)
        self.drone_timer = 3.0

    def tick(self, dt: float) -> None:
        battle, ship = self.battle, self.battle.enemy
        if ship is None or not battle.active:
            return
        self.board_timer -= dt
        self.hack_timer -= dt
        self.mind_timer -= dt
        self.drone_timer -= dt
        for slot in self.delays:
            self.delays[slot] -= dt
        self.timer -= dt
        if self.timer > 0:
            return
        self.timer = 0.25
        self._power(ship)
        self._weapons(ship)
        self._crew(ship)
        self._intruders()
        self._specials(ship)

    def _power(self, ship: Ship) -> None:
        for system_id in ship.systems:
            if system_id != "drones":
                while ship.add_power(system_id):
                    pass

    def pick_room(self, target: Ship, weapon: WeaponDef | None = None) -> Room:
        """Weighted target choice; skilled captains prefer important rooms."""
        rooms = [
            r
            for r in target.layout.rooms
            if weapon is None or self.battle.in_reach(weapon, target, r.center)
        ]
        if self.rng.random() > self.skill:
            return self.rng.choice(rooms)
        weights = {
            "weapons": 5,
            "shields": 5,
            "engines": 2,
            "pilot": 3,
            "oxygen": 2,
            "medbay": 2,
            "drones": 2,
        }
        values = [
            weights.get(r.system or "", 1) if r.system in target.systems else 1 for r in rooms
        ]
        return self.rng.choices(rooms, values)[0]

    def _weapons(self, ship: Ship) -> None:
        target = self.battle.player
        if target.cloaked > 0:
            return
        for slot, weapon in enumerate(ship.weapons):
            if not weapon.ready:
                self.delays[slot] = self.rng.uniform(0.2, 1.8)
                continue
            if self.delays.get(slot, 0) > 0 or weapon.stored < weapon.definition.charges:
                continue
            if weapon.definition.kind == "beam":
                if target.shields >= weapon.definition.damage > 0 and self.rng.random() < 0.9:
                    self.delays[slot] = 1.0  # wait until shields drop
                    if weapon.charge < weapon.cooldown * 2:
                        weapon.charge += 1.0
                        continue
                a = self.pick_room(target, weapon.definition)
                b = max(
                    target.layout.rooms,
                    key=lambda r: math.dist(r.center, a.center) * self.rng.uniform(0.6, 1),
                )
                weapon.beam = (a.center, b.center)
            else:
                weapon.target_room = self.pick_room(target, weapon.definition).id

    def _crew(self, ship: Ship) -> None:
        """Assigns every idle crew member to the most urgent job."""
        members = [c for c in ship.own_crew if not c.from_drone and c.charmed <= 0]
        jobs: list[tuple[float, Room, int]] = []
        for room in ship.layout.rooms:
            intruders = ship.crew_in(room.id, "player")
            system = ship.system_in(room)
            if intruders:
                jobs.append((9, room, len(intruders) + 1))
            if room.fires:
                jobs.append((6 + (2 if system else 0), room, 2))
            if system and system.damage:
                urgent = {"shields": 8, "weapons": 7.5, "oxygen": 7, "pilot": 7, "engines": 6}.get(
                    system.id, 4
                )
                jobs.append((urgent, room, 2))
            if room.breaches:
                jobs.append((3 + (1 if system else 0), room, 1))
        for i, station in enumerate(STATIONS):
            room = ship.layout.room_of(station)
            if room and station in ship.systems:
                jobs.append((5 - i * 0.5, room, 1))
        pad = ship.layout.room_of("teleporter")
        if pad and self._wants_boarding(ship) and not ship.crew_in(pad.id, "player"):
            jobs.append((8.5, pad, 2))
        medbay = ship.layout.room_of("medbay") if ship.effective("medbay") else None
        free = members[:]
        if medbay:
            for member in members:
                hurt = member.hp / member.max_hp
                if hurt < 0.35 or (hurt < 0.95 and ship.layout.cell_room[member.cell] == medbay.id):
                    ship.order_move(member, medbay.id)
                    free.remove(member)
        for _, room, slots in sorted(jobs, key=lambda j: -j[0]):
            for _ in range(slots):
                if not free:
                    return
                member = min(free, key=lambda c: math.dist(c.pos, room.center) / c.species.speed)
                if not ship.order_move(member, room.id):
                    break
                free.remove(member)

    def _intruders(self) -> None:
        """Steers hostile boarders and mind controlled crew."""
        battle = self.battle
        for ship in filter(None, (battle.player, battle.enemy)):
            for member in list(ship.crew):
                if member not in ship.crew or member.path or member.stun > 0 or member.from_drone:
                    continue
                if ship.side == "player" and member.side == "enemy" and member.charmed <= 0:
                    self._boarder(ship, member)
                elif member.charmed > 0 and member.fights_for != ship.side:
                    steer_intruder(ship, member, self.rng)

    def _boarder(self, ship: Ship, member: Crew) -> None:
        enemy = self.battle.enemy
        if (
            member.hp < member.max_hp * 0.3
            and enemy
            and not self.battle.can_use("enemy", "teleporter")
        ):
            room = ship.layout.cell_room[member.cell]
            if self.battle.teleport_back("enemy", room):
                self.board_timer = self.rng.uniform(12, 20)
                return
        steer_intruder(ship, member, self.rng)

    def _specials(self, ship: Ship) -> None:
        battle, player = self.battle, self.battle.player
        if ship.level("cloaking") and not battle.can_use("enemy", "cloaking"):
            incoming = sum(1 for p in battle.projectiles if p.side == "player" and p.progress < 0.7)
            if incoming >= 2 or (incoming and self.rng.random() < 0.3):
                battle.use_cloak("enemy")
        if self.drone_timer <= 0 and ship.level("drones"):
            self.drone_timer = 4.0
            for slot, drone in enumerate(ship.drones):
                if not drone.powered:
                    battle.deploy_drone("enemy", slot)
        if self.hack_timer <= 0 and ship.level("hacking"):
            self.hack_timer = 2.0
            if battle.hacks["enemy"] is None:
                options = [
                    s
                    for s in ("weapons", "shields", "engines", "medbay", "oxygen", "drones")
                    if s in player.systems
                ]
                battle.launch_hack("enemy", self.rng.choice(options))
            elif not battle.pulse_hack("enemy"):
                self.hack_timer = self.rng.uniform(10, 18)
        if self.mind_timer <= 0 and ship.level("mind"):
            victims = [
                c
                for c in player.own_crew
                if not c.species.telepathic and not c.from_drone and c.charmed <= 0
            ]
            if victims and not battle.mind_control("enemy", self.rng.choice(victims)):
                self.mind_timer = self.rng.uniform(18, 28)
        if self._wants_boarding(ship):
            self._board(ship)

    def _wants_boarding(self, ship: Ship) -> bool:
        return (
            ship.definition.boards
            and self.board_timer <= 0
            and len(ship.own_crew) >= 3
            and not self.battle.can_use("enemy", "teleporter")
        )

    def _board(self, ship: Ship) -> None:
        pad = ship.layout.room_of("teleporter")
        if pad is None or ship.crew_in(pad.id, "player"):
            return
        ready = [c for c in ship.crew_in(pad.id, "enemy") if not c.path and not c.from_drone]
        if len(ready) >= 2 and self.battle.teleport_out(
            "enemy", self.pick_room(self.battle.player).id
        ):
            self.board_timer = self.rng.uniform(18, 28)
