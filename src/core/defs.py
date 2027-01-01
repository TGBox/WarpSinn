"""Immutable content definitions shared by the data tables and the simulation."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class SystemDef:
    """A ship system that can be installed, powered and upgraded."""

    id: str
    name: str
    desc: str
    max_level: int
    upgrade_costs: tuple[int, ...]  # cost to reach level 2, 3, ...
    price: int = 0  # shop price; 0 means it is never sold
    subsystem: bool = False  # subsystems need no reactor power
    levels: tuple[str, ...] = ()  # what each level does


@dataclass(frozen=True)
class WeaponDef:
    """A ship weapon. Damage values follow the 'one bar' convention."""

    id: str
    name: str
    kind: str  # laser, ion, beam, missile, bomb, flak
    power: int
    cooldown: float
    cost: int
    desc: str
    damage: int = 1
    shots: int = 1
    ion: int = 0
    pierce: int = 0
    fire: float = 0.0
    breach: float = 0.0
    stun: float = 0.0
    system_damage: int = 0  # extra damage dealt to systems only
    crew_damage: float | None = None  # None derives the value from damage
    hull_bonus: bool = False  # doubles hull damage in rooms without a system
    ammo: int = 0
    length: int = 0  # beam length in cells
    charges: int = 1  # number of volleys that can be stored
    rarity: int = 1  # 0 never appears in shops or rewards
    color: tuple[int, int, int] = (255, 90, 90)

    @property
    def reach(self) -> float:
        """How far the weapon aims past the bow, as a share of the target's length. 0 is unlimited."""
        if self.kind in ("missile", "bomb"):
            return 0.0
        return 0.75 if self.kind == "flak" or self.damage >= 2 else 0.85

    @property
    def spread(self) -> float:
        """Radius in cells around the aimed point in which the shots land. 0 hits the spot."""
        if self.kind == "flak":
            return 1.6
        scatters = self.kind in ("laser", "ion", "missile") and self.shots * self.charges > 1
        return 0.45 if scatters else 0.0

    @property
    def blast(self) -> float:
        """Radius in cells in which an explosion also shakes the neighbouring rooms."""
        harm = (self.damage, self.system_damage, self.ion, self.stun, self.crew_damage or 0)
        return 0.45 if self.kind in ("missile", "bomb") and max(harm) > 0 else 0.0


@dataclass(frozen=True)
class DroneDef:
    """A drone schematic."""

    id: str
    name: str
    kind: str  # combat, beam, defense, repair, guard, boarder, hull, shield, ion
    power: int
    cost: int
    desc: str
    cooldown: float = 8.0
    damage: int = 1
    speed: float = 1.0
    rarity: int = 1


@dataclass(frozen=True)
class AugmentDef:
    """A passive ship upgrade."""

    id: str
    name: str
    cost: int
    desc: str
    effects: dict[str, float] = field(default_factory=dict)
    rarity: int = 1
    stackable: bool = False


@dataclass(frozen=True)
class SpeciesDef:
    """Crew species with multipliers relative to a human."""

    id: str
    name: str
    plural: str
    desc: str
    perks: tuple[str, ...]
    hp: int = 100
    speed: float = 1.0
    repair: float = 1.0
    combat: float = 1.0
    fire_immune: bool = False
    needs_air: bool = True
    power: int = 0
    telepathic: bool = False
    drains_air: bool = False
    slows_enemies: bool = False
    learn: float = 1.0
    cost: int = 45
    names: tuple[str, ...] = ()
    barks: tuple[str, ...] = ()
    robot: bool = False


@dataclass(frozen=True)
class ShipDef:
    """A ship blueprint: layout, systems and starting equipment."""

    id: str
    name: str
    style: str  # hull art family
    layout: tuple[str, ...]
    rooms: dict[str, str]  # room letter -> system id
    systems: dict[str, int]  # installed systems with their starting level
    hull: int = 30
    reactor: int = 8
    weapons: tuple[str, ...] = ()
    drones: tuple[str, ...] = ()
    augments: tuple[str, ...] = ()
    crew: tuple[str, ...] = ()
    weapon_slots: int = 4
    drone_slots: int = 2
    missiles: int = 8
    drone_parts: int = 2
    airlocks: tuple[str, ...] = ()
    desc: str = ""
    tagline: str = ""
    unlock: str = ""  # human readable unlock condition; empty means available
    sprite: str = ""
    faction: str = "player"
    tier: tuple[int, int] = (1, 8)  # sectors an enemy may appear in
    weapon_pool: tuple[str, ...] = ()
    drone_pool: tuple[str, ...] = ()
    boards: bool = False
