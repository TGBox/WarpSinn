"""Creates enemy ships that fit the sector and the difficulty."""

from __future__ import annotations

import random

from src.core.crew import hire
from src.core.defs import ShipDef
from src.core.ship import Drone, Ship, Weapon
from src.data.gear import DRONES
from src.data.ships import ENEMIES
from src.data.systems import SYSTEMS
from src.data.weapons import WEAPONS

DIFFICULTIES = ("easy", "normal", "hard")


def pick_enemy(factions: tuple[str, ...], sector: int, rng: random.Random) -> ShipDef:
    """Selects an enemy blueprint for a sector (1 based)."""
    options = [
        e for e in ENEMIES.values() if e.faction in factions and e.tier[0] <= sector <= e.tier[1]
    ]
    if not options:
        options = [e for e in ENEMIES.values() if e.tier[0] <= sector <= e.tier[1]]
    weights = [2 if e.tier[0] >= sector - 2 else 1 for e in options]
    return rng.choices(options, weights)[0]


def build_guard(definition: ShipDef, difficulty: int, rng: random.Random) -> Ship:
    """A guardian keeps its fixed equipment, only hull and reserves follow the difficulty."""
    ship = Ship(definition, "enemy", rng)
    step = 2 if definition.tier[0] < 4 else 3
    ship.hull = ship.hull_max = definition.hull + step * (difficulty - 1)
    ship.res.missiles, ship.res.drone_parts = 40, 6
    ship.default_power()
    ship.shields = ship.shield_max
    return ship


def build_enemy(definition: ShipDef, sector: int, difficulty: int, rng: random.Random) -> Ship:
    """Scales a blueprint. ``difficulty`` is 0 (easy), 1 or 2."""
    ship = Ship(definition, "enemy", rng)
    threat = sector + (-0.7, -0.1, 0.8)[difficulty]
    ship.hull = ship.hull_max = round(definition.hull + (threat - 1) * 0.9)

    def raise_to(system: str, level: float) -> None:
        if system in ship.systems:
            cap = SYSTEMS[system].max_level
            ship.systems[system].level = max(ship.systems[system].level, min(cap, round(level)))

    base = definition.systems
    raise_to("shields", base["shields"] + max(0, 2 * int((threat + rng.uniform(-0.6, 0.6)) / 2.9)))
    raise_to("engines", base["engines"] + threat * 0.45)
    raise_to("oxygen", 1 + threat // 4)
    raise_to("doors", 1 + threat // 4)
    raise_to("drones", base.get("drones", 0) + threat // 3)
    ship.systems["shields"].level = min(8, ship.systems["shields"].level)

    # Weapons: power budget grows with the sector.
    budget = max(2, round(1.4 + threat * 0.6 + rng.uniform(-0.4, 0.5)))
    raise_to("weapons", budget)
    budget = ship.systems["weapons"].level = max(2, min(8, budget))
    pool = [WEAPONS[w] for w in definition.weapon_pool]
    ship.weapons = []
    mounts = 2 if threat < 3 else 3 if threat < 6 else 4
    while budget > 0 and len(ship.weapons) < mounts:
        affordable = [w for w in pool if w.power <= budget]
        fitting = [w for w in affordable if w.power * 4 >= budget] or affordable
        if not fitting:
            break
        has_harmless = any(w.definition.damage == 0 for w in ship.weapons)
        useful = [
            w for w in fitting if w.damage > 0 and not (w.kind == "beam" and not ship.weapons)
        ]
        choice = rng.choice(useful if useful and (has_harmless or not ship.weapons) else fitting)
        if sum(w.definition.ammo > 0 for w in ship.weapons) >= 2 and choice.ammo:
            fitting = [w for w in fitting if not w.ammo]
            if not fitting:
                break
            choice = rng.choice(fitting)
        ship.weapons.append(Weapon(choice))
        budget -= choice.power
    ship.res.missiles = 6 + sector
    ship.res.drone_parts = 1 + sector // 2
    if definition.drone_pool and "drones" in ship.systems:
        fitting_drones = [
            d for d in definition.drone_pool if DRONES[d].power <= ship.systems["drones"].level
        ]
        if fitting_drones:
            ship.drones = [Drone(DRONES[rng.choice(fitting_drones)])]
    if not ship.automated and threat > 5 and rng.random() < 0.5:
        extra = hire(rng.choice(definition.crew), rng, {c.name for c in ship.crew}, "enemy")
        for room in ship.layout.rooms:
            if ship.place(extra, room.id):
                break
        for member in ship.own_crew:
            for skill in ("pilot", "engines", "weapons", "shields", "combat"):
                member.xp[skill] = rng.uniform(0, 10) * threat
    ship.default_power()
    ship.shields = ship.shield_max
    return ship
