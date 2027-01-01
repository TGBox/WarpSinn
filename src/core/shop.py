"""Shops: stock generation, prices, buying and selling."""

from __future__ import annotations

import random
from typing import Any

from src.core.crew import Crew, hire
from src.core.ship import Drone, Ship, System, Weapon
from src.data.gear import AUGMENTS, DRONES, MAX_AUGMENTS
from src.data.species import PLAYABLE, SPECIES
from src.data.systems import (
    MAIN_SYSTEMS,
    MAX_MAIN_SYSTEMS,
    SUBSYSTEMS,
    SYSTEMS,
    reactor_cost,
    upgrade_cost,
)
from src.data.weapons import WEAPONS

SHOP_NAMES = (
    "Rudis Restposten-Welten",
    "Schrott & Söhne (Söhne verstorben)",
    "Alles Muss Weg, Bevor Der Stern Ausgeht",
    "Zum Rostigen Sarg",
    "Letzter Halt vor dem Nichts",
    "Nachlass & Niete",
    "Der Tote Händler (Selbstbedienung)",
    "Organe, Orden, Oxidation",
    "Umtausch Nur Zu Lebzeiten KG",
    "Trümmerfrau Sigma",
)
MAX_WEAPONS_CARGO = 4
MAX_CREW = 8
RARITY_WEIGHT = {1: 10, 2: 6, 3: 3, 4: 1.2}


def roll_item(kind: str, rng: random.Random, exclude: set[str] | None = None) -> str:
    """Rolls a weapon, drone or augment id weighted by rarity."""
    table: dict[str, Any] = {"weapon": WEAPONS, "drone": DRONES, "augment": AUGMENTS}[kind]
    options = [i for i in table.values() if i.rarity > 0 and i.id not in (exclude or set())]
    return rng.choices(options, [RARITY_WEIGHT[i.rarity] for i in options])[0].id


def make_shop(ship: Ship, sector: int, rng: random.Random) -> dict[str, Any]:
    """Creates a JSON friendly shop."""
    sections = ["drone", "augment", "system", "crew"]
    weights = [2 if ship.level("drones") else 1, 4, 4, 6]
    chosen = ["weapon"]  # every shop sells weapons, the other two shelves vary
    while len(chosen) < 3:
        pick = rng.choices(sections, weights)[0]
        if pick not in chosen:
            chosen.append(pick)
    items: list[dict[str, Any]] = []
    for section in chosen:
        seen: set[str] = set()
        for _ in range(3):
            if section == "system":
                missing = [
                    s
                    for s in SYSTEMS
                    if s not in ship.systems and s not in seen and SYSTEMS[s].price
                ]
                if not missing:
                    break
                item = rng.choice(missing)
            elif section == "crew":
                item = rng.choice(PLAYABLE)
            else:
                item = roll_item(
                    section, rng, seen | (set(ship.augments) if section == "augment" else set())
                )
            seen.add(item)
            entry: dict[str, Any] = {
                "kind": section,
                "id": item,
                "price": _price(section, item),
                "sold": False,
            }
            if section == "crew":
                entry["name"] = hire(item, rng, {c.name for c in ship.crew}).name
            items.append(entry)
    inflation = 1 + 0.04 * (sector - 1)
    return {
        "name": rng.choice(SHOP_NAMES),
        "items": items,
        "fuel": rng.randint(4, 8),
        "missiles": rng.randint(3, 8),
        "parts": rng.randint(2, 5),
        "fuel_price": round(3 * inflation),
        "missiles_price": round(6 * inflation),
        "parts_price": round(8 * inflation),
        "repair_price": 2 + (sector >= 4) + (sector >= 7),
    }


def _price(section: str, item: str) -> int:
    if section == "weapon":
        return WEAPONS[item].cost
    if section == "drone":
        return DRONES[item].cost
    if section == "augment":
        return AUGMENTS[item].cost
    if section == "system":
        return SYSTEMS[item].price
    return SPECIES[item].cost


def price(ship: Ship, base: int) -> int:
    return max(1, round(base * (1 - min(0.5, ship.augment("discount")))))


def buy_supply(ship: Ship, shop: dict[str, Any], kind: str) -> str | None:
    """Buys one unit of fuel, missiles or drone parts. Returns an error text."""
    cost = price(ship, shop[kind + "_price"])
    if shop[kind] <= 0:
        return "Ausverkauft"
    if ship.res.scrap < cost:
        return "Zu wenig Schrott"
    ship.res.scrap -= cost
    shop[kind] -= 1
    attribute = {"fuel": "fuel", "missiles": "missiles", "parts": "drone_parts"}[kind]
    setattr(ship.res, attribute, getattr(ship.res, attribute) + 1)
    return None


def repair(ship: Ship, shop: dict[str, Any], amount: int) -> str | None:
    amount = min(amount, ship.hull_max - ship.hull)
    cost = price(ship, shop["repair_price"])
    amount = min(amount, ship.res.scrap // cost)
    if ship.hull >= ship.hull_max:
        return "Die Hülle ist makellos. Na ja, fast."
    if amount <= 0:
        return "Zu wenig Schrott"
    ship.res.scrap -= amount * cost
    ship.hull += amount
    return None


def add_weapon(ship: Ship, cargo: list[str], weapon_id: str) -> bool:
    """Mounts a weapon or puts it into the cargo hold."""
    if len(ship.weapons) < ship.definition.weapon_slots:
        auto = not ship.weapons or any(w.autofire for w in ship.weapons)
        ship.weapons.append(Weapon(WEAPONS[weapon_id], autofire=auto))
        return True
    if len(cargo) < MAX_WEAPONS_CARGO:
        cargo.append(weapon_id)
        return True
    return False


def add_drone(ship: Ship, cargo: list[str], drone_id: str) -> bool:
    if "drones" in ship.systems and len(ship.drones) < ship.definition.drone_slots:
        ship.drones.append(Drone(DRONES[drone_id]))
        return True
    if len(cargo) < MAX_WEAPONS_CARGO:
        cargo.append(drone_id)
        return True
    return False


def add_augment(ship: Ship, augment_id: str) -> bool:
    if len(ship.augments) >= MAX_AUGMENTS:
        return False
    ship.augments.append(augment_id)
    return True


def install_system(ship: Ship, system_id: str) -> None:
    ship.systems[system_id] = System(system_id, 2 if system_id in ("shields", "drones") else 1)


def buy_item(
    ship: Ship, cargo: list[str], shop: dict[str, Any], index: int, rng: random.Random
) -> str | None:
    """Buys a listed item. Returns an error text or None."""
    item = shop["items"][index]
    cost = price(ship, item["price"])
    if item["sold"]:
        return "Schon verkauft"
    if ship.res.scrap < cost:
        return "Zu wenig Schrott"
    kind = item["kind"]
    if kind == "system":
        main = [s for s in ship.systems if s in MAIN_SYSTEMS]
        if item["id"] in MAIN_SYSTEMS and len(main) >= MAX_MAIN_SYSTEMS:
            return f"Mehr als {MAX_MAIN_SYSTEMS} Hauptsysteme passen nicht hinein"
        install_system(ship, item["id"])
    elif kind == "crew":
        if len(ship.own_crew) >= MAX_CREW:
            return "Kein Bett mehr frei"
        add_crew(ship, Crew(item["name"], item["id"], "player"))
    else:
        added = (
            add_weapon(ship, cargo, item["id"])
            if kind == "weapon"
            else add_drone(ship, cargo, item["id"])
            if kind == "drone"
            else add_augment(ship, item["id"])
        )
        if not added:
            return "Kein Platz mehr"
    ship.res.scrap -= cost
    item["sold"] = True
    return None


def add_crew(ship: Ship, member: Any) -> bool:
    """Places a new crew member in the first free room, preferring unmanned stations."""
    if len(ship.own_crew) >= MAX_CREW:
        return False
    preferred = [ship.layout.room_of(s) for s in ("pilot", "weapons", "engines", "shields")]
    rooms = [
        r for r in preferred if r and r.system in ship.systems and not ship.crew_in(r.id)
    ] + ship.layout.rooms
    for room in rooms:
        if ship.place(member, room.id):
            member.station = member.cell
            return True
    return False


def crew_value(member: Crew) -> int:
    """What a slave trader asks for somebody. He pays half of it."""
    return round(member.species.cost * 0.8) + 8 * sum(member.level(s) for s in member.xp)


def supply_value(ship: Ship, shop: dict[str, Any], kind: str) -> int:
    """Scrap the shop pays for one unit, half of its own price."""
    return max(1, price(ship, shop[kind + "_price"]) // 2)


def sell_supply(ship: Ship, shop: dict[str, Any], kind: str) -> str | None:
    """Sells one unit of fuel, missiles or drone parts. Returns an error text."""
    attribute = {"fuel": "fuel", "missiles": "missiles", "parts": "drone_parts"}[kind]
    stock = getattr(ship.res, attribute)
    if stock <= 0:
        return "Davon hast du nichts mehr"
    setattr(ship.res, attribute, stock - 1)
    ship.res.scrap += supply_value(ship, shop, kind)
    shop[kind] += 1
    return None


def sell_value(kind: str, item_id: str) -> int:
    return _price(kind, item_id) // 2


def upgrade_system(ship: Ship, system_id: str) -> str | None:
    """Raises a system level for scrap."""
    system = ship.systems[system_id]
    cost = upgrade_cost(system_id, system.level)
    if cost is None:
        return "Mehr geht nicht"
    if ship.res.scrap < cost:
        return "Zu wenig Schrott"
    ship.res.scrap -= cost
    system.level += 1
    return None


def upgrade_reactor(ship: Ship) -> str | None:
    cost = reactor_cost(ship.reactor)
    if cost is None:
        return "Mehr geht nicht"
    if ship.res.scrap < cost:
        return "Zu wenig Schrott"
    ship.res.scrap -= cost
    ship.reactor += 1
    return None


def upgradable(ship: Ship) -> list[str]:
    return [s for s in (*MAIN_SYSTEMS, *SUBSYSTEMS) if s in ship.systems]
