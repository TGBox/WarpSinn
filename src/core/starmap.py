"""Generates the beacon map of a sector and moves the pursuing fleet."""

from __future__ import annotations

import math
import random
from collections import deque
from dataclasses import dataclass, field
from typing import Any

from src.data.sectors import SectorDef

COLUMNS = 6
ROWS = 4
LINK_RANGE = 0.27
FLEET_START = -0.17
FLEET_STEP = 0.088


@dataclass
class Beacon:
    """One stop on the map. Coordinates are in 0..1."""

    id: int
    x: float
    y: float
    kind: str = "neutral"  # start, exit, store, fight, neutral, distress, empty, hazard, quest, base, repair, boss
    links: list[int] = field(default_factory=list)
    visited: bool = False
    known: bool = False
    event: str = ""  # forced event id
    hazard: str = ""
    shop: dict[str, Any] | None = None
    guard: str = ""  # boss that has to be beaten before the exit opens

    def to_dict(self) -> dict[str, Any]:
        return dict(self.__dict__)


@dataclass
class StarMap:
    beacons: list[Beacon]
    current: int
    exit: int
    fleet: float = FLEET_START

    def beacon(self) -> Beacon:
        return self.beacons[self.current]

    def neighbours(self) -> list[Beacon]:
        return [self.beacons[i] for i in self.beacon().links]

    def overrun(self, beacon: Beacon) -> bool:
        return beacon.x < self.fleet

    def distance(self, start: int, goal: int) -> int:
        """Number of jumps between two beacons."""
        path = self.route(start, goal)
        return len(path) if path or start == goal else 99

    def route(self, start: int, goal: int) -> list[int]:
        previous = {start: start}
        queue = deque([start])
        while queue and goal not in previous:
            node = queue.popleft()
            for other in self.beacons[node].links:
                if other not in previous:
                    previous[other] = node
                    queue.append(other)
        if goal not in previous or start == goal:
            return []
        path = [goal]
        while previous[path[-1]] != start:
            path.append(previous[path[-1]])
        return path[::-1]

    def advance_fleet(self, sector: SectorDef, steps: float = 1.0) -> None:
        factor = 0.55 if sector.kind == "nebula" else 1.0
        self.fleet = max(FLEET_START, self.fleet + FLEET_STEP * factor * steps)

    def to_dict(self) -> dict[str, Any]:
        return {
            "beacons": [b.to_dict() for b in self.beacons],
            "current": self.current,
            "exit": self.exit,
            "fleet": self.fleet,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> StarMap:
        return cls(
            [Beacon(**b) for b in data["beacons"]], data["current"], data["exit"], data["fleet"]
        )


def generate(sector: SectorDef, rng: random.Random) -> StarMap:
    """Builds a connected map with a jittered grid of beacons."""
    beacons: list[Beacon] = []
    for col in range(COLUMNS):
        for row in range(ROWS):
            if rng.random() < 0.1 and 0 < col < COLUMNS - 1:
                continue
            x = (col + 0.5 + rng.uniform(-0.28, 0.28)) / COLUMNS
            y = (row + 0.5 + rng.uniform(-0.3, 0.3)) / ROWS
            beacons.append(Beacon(len(beacons), x, y))
    for a in beacons:
        for b in beacons[a.id + 1 :]:
            if math.dist((a.x, a.y * 0.72), (b.x, b.y * 0.72)) < LINK_RANGE:
                a.links.append(b.id)
                b.links.append(a.id)
    _join_islands(beacons)
    start = min(beacons, key=lambda b: b.x + abs(b.y - 0.5) * 0.05)
    exit_ = max(beacons, key=lambda b: b.x + rng.uniform(0, 0.06))
    star_map = StarMap(beacons, start.id, exit_.id)
    start.kind, exit_.kind = "start", "exit"
    start.visited = start.known = True
    exit_.known = True
    _assign_kinds(star_map, sector, rng)
    return star_map


def _join_islands(beacons: list[Beacon]) -> None:
    while True:
        seen = {0}
        queue = deque([0])
        while queue:
            for other in beacons[queue.popleft()].links:
                if other not in seen:
                    seen.add(other)
                    queue.append(other)
        rest = [b for b in beacons if b.id not in seen]
        if not rest:
            return
        a, b = min(
            ((beacons[i], r) for i in seen for r in rest),
            key=lambda pair: math.dist((pair[0].x, pair[0].y), (pair[1].x, pair[1].y)),
        )
        a.links.append(b.id)
        b.links.append(a.id)


def _assign_kinds(star_map: StarMap, sector: SectorDef, rng: random.Random) -> None:
    free = [b for b in star_map.beacons if b.kind == "neutral"]
    rng.shuffle(free)
    count = len(free)

    def take(kind: str, number: int) -> None:
        for _ in range(min(number, len(free))):
            free.pop().kind = kind

    # Shops prefer the middle of the map so that they are reachable.
    middle = sorted(free, key=lambda b: abs(b.x - 0.55) + rng.uniform(0, 0.25))
    for beacon in middle[: sector.stores]:
        beacon.kind = "store"
        free.remove(beacon)
    if sector.kind != "final":
        take("quest", 1)
        take("hazard", rng.randint(1, 2) + (2 if sector.kind == "nebula" else 0))
        take("distress", rng.randint(3, 4))
    take("fight", round(count * sector.fights))
    take("empty", rng.randint(1, 2))
    for beacon in star_map.beacons:
        if beacon.kind == "hazard":
            beacon.hazard = rng.choice(sector.hazards or ("asteroids",))


def open_with_fight(star_map: StarMap, rng: random.Random) -> None:
    """Puts a fight on every beacon next to the start by swapping kinds with distant fights."""
    near = [b for b in star_map.neighbours() if b.kind not in ("fight", "exit")]
    close = {b.id for b in star_map.neighbours()}
    distant = [b for b in star_map.beacons if b.kind == "fight" and b.id not in close]
    rng.shuffle(distant)
    for beacon in near:
        if distant:
            other = distant.pop()
            other.kind, other.hazard = beacon.kind, beacon.hazard
        beacon.kind, beacon.hazard = "fight", ""


def generate_final(sector: SectorDef, rng: random.Random) -> StarMap:
    """Final sector: the boss approaches the headquarters."""
    star_map = generate(sector, rng)
    base = max((b for b in star_map.beacons if b.kind != "start"), key=lambda b: b.x)
    star_map.beacons[star_map.exit].kind = "fight"
    base.kind, base.known = "base", True
    star_map.exit = base.id
    options = [b for b in star_map.beacons if b.kind not in ("start", "base", "store")]
    rng.shuffle(options)
    for i, beacon in enumerate(options[:5]):
        beacon.kind, beacon.known = "repair", True
        beacon.event = "final_repair" if i < 3 else "final_supply"
    for beacon in star_map.beacons:
        if beacon.kind == "store":
            beacon.known = True
    return star_map
