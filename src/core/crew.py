"""Crew members: stats, skills and movement state."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Any

from src.core.defs import SpeciesDef
from src.core.layout import Cell
from src.data.species import SKILL_XP, SKILLS, SPECIES

HUMAN_LOOKS = 6
BASE_SPEED = 1.9  # cells per second


@dataclass(eq=False)
class Crew:
    """One living (or battery powered) being on board."""

    name: str
    species_id: str
    side: str  # "player" or "enemy"
    hp: float = 0.0
    xp: dict[str, float] = field(default_factory=lambda: dict.fromkeys(SKILLS, 0.0))
    cell: Cell = (0, 0)
    pos: tuple[float, float] = (0.0, 0.0)  # smooth position in cell units
    path: list[Cell] = field(default_factory=list)
    target: Cell | None = None
    station: Cell | None = None  # saved post for "back to stations"
    station_room: int | None = None
    aboard: str = "player"  # side of the ship this member currently stands on
    action: str = "idle"
    stun: float = 0.0
    charmed: float = 0.0
    charm_power: float = 1.0
    facing: int = 1
    anim: float = 0.0
    bark: str = ""
    bark_time: float = 0.0
    from_drone: bool = False
    dead: bool = False
    hurt_flash: float = 0.0

    def __post_init__(self) -> None:
        if self.hp <= 0:
            self.hp = float(self.species.hp)

    @property
    def species(self) -> SpeciesDef:
        return SPECIES[self.species_id]

    @property
    def look(self) -> str:
        """Sprite name. Humans come in several looks that stay with the name."""
        if self.species_id != "human" or self.from_drone:
            return self.species_id
        variant = sum(map(ord, self.name)) % HUMAN_LOOKS
        return f"human_{variant + 1}" if variant else "human"

    @property
    def max_hp(self) -> float:
        return float(self.species.hp)

    @property
    def fights_for(self) -> str:
        """Side this member currently supports, taking mind control into account."""
        if self.charmed > 0:
            return "enemy" if self.side == "player" else "player"
        return self.side

    @property
    def moving(self) -> bool:
        return bool(self.path)

    def level(self, skill: str) -> int:
        xp = self.xp.get(skill, 0.0)
        need = SKILL_XP[skill]
        return 2 if xp >= need * 2 else 1 if xp >= need else 0

    def progress(self, skill: str) -> float:
        """Progress towards the next level between 0 and 1."""
        need = SKILL_XP[skill]
        return (
            min(1.0, self.xp.get(skill, 0.0) / need - min(1, self.level(skill)))
            if self.level(skill) < 2
            else 1.0
        )

    def learn(self, skill: str, amount: float = 1.0) -> bool:
        """Adds experience and returns True on a level up."""
        before = self.level(skill)
        self.xp[skill] = self.xp.get(skill, 0.0) + amount * self.species.learn
        return self.level(skill) > before

    def say(self, text: str, seconds: float = 3.0) -> None:
        self.bark, self.bark_time = text, seconds

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "species": self.species_id,
            "hp": self.hp,
            "xp": self.xp,
            "cell": list(self.cell),
            "station": list(self.station) if self.station else None,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Crew:
        crew = cls(data["name"], data["species"], "player", data["hp"], dict(data["xp"]))
        crew.cell = tuple(data["cell"])
        crew.pos = (float(crew.cell[0]), float(crew.cell[1]))
        crew.station = tuple(data["station"]) if data.get("station") else None
        return crew


def random_name(species_id: str, rng: random.Random, taken: set[str] | None = None) -> str:
    """Picks an unused name, falling back to numbered names."""
    names = [n for n in SPECIES[species_id].names if n not in (taken or set())]
    if names:
        return rng.choice(names)
    return f"{rng.choice(SPECIES[species_id].names)} {rng.randint(2, 99)}"


def hire(
    species_id: str, rng: random.Random, taken: set[str] | None = None, side: str = "player"
) -> Crew:
    """Creates a fresh crew member."""
    crew = Crew(random_name(species_id, rng, taken), species_id, side)
    crew.aboard = side
    return crew
