"""Crew members: stats, skills and movement state."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Any

from src.core.defs import SpeciesDef
from src.core.layout import Cell
from src.data.species import FACES, FEMININE_NAMES, HUMAN_FACES, SKILL_XP, SKILLS, SPECIES

BASE_SPEED = 1.9  # cells per second


def matching_look(species_id: str, name: str) -> str:
    """Sprite name. Humans come in several looks, known names have one that suits them."""
    if species_id != "human":
        return species_id
    fallback = FACES[sum(map(ord, name)) % len(FACES)]
    return HUMAN_FACES.get(name.split(" ")[0], fallback)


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
    look: str = ""  # sprite name, stays the same when the member gets a new name

    def __post_init__(self) -> None:
        if self.hp <= 0:
            self.hp = float(self.species.hp)
        if not self.look:
            self.look = matching_look(self.species_id, self.name)

    @property
    def species(self) -> SpeciesDef:
        return SPECIES[self.species_id]

    def next_look(self) -> None:
        """Switches a human to the next face."""
        if self.look in FACES:
            self.look = FACES[(FACES.index(self.look) + 1) % len(FACES)]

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

    def summary(self) -> str:
        """Species, health and skills in one line, to compare people at a glance."""
        skills = [f"{label} {n}" for key, label in SKILLS.items() if (n := self.level(key))]
        parts = [self.species.name, f"{self.hp:.0f}/{self.max_hp:.0f} Leben"]
        return ", ".join(parts + (skills or ["ungelernt"]))

    def say(self, text: str, seconds: float = 3.0) -> None:
        self.bark, self.bark_time = text, seconds

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "look": self.look,
            "species": self.species_id,
            "hp": self.hp,
            "xp": self.xp,
            "cell": list(self.cell),
            "station": list(self.station) if self.station else None,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Crew:
        crew = cls(data["name"], data["species"], "player", data["hp"], dict(data["xp"]))
        crew.look = data.get("look") or crew.look
        crew.cell = tuple(data["cell"])
        crew.pos = (float(crew.cell[0]), float(crew.cell[1]))
        crew.station = tuple(data["station"]) if data.get("station") else None
        return crew


def random_name(
    species_id: str, rng: random.Random, taken: set[str] | None = None, masculine: bool = False
) -> str:
    """Picks an unused name, falling back to numbered names."""
    names = [
        n
        for n in SPECIES[species_id].names
        if n not in (taken or set()) and not (masculine and n in FEMININE_NAMES)
    ]
    if names:
        return rng.choice(names)
    return f"{rng.choice(SPECIES[species_id].names)} {rng.randint(2, 99)}"


def hire(
    species_id: str,
    rng: random.Random,
    taken: set[str] | None = None,
    side: str = "player",
    masculine: bool = False,
) -> Crew:
    """Creates a fresh crew member."""
    crew = Crew(random_name(species_id, rng, taken, masculine), species_id, side)
    crew.aboard = side
    return crew
