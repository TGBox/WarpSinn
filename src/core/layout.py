"""Turns ASCII floor plans into rooms, doors and a walkable cell graph."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

Cell = tuple[int, int]


@dataclass
class Room:
    """A rectangular room with its atmosphere and hazards."""

    id: int
    letter: str
    x: int
    y: int
    w: int
    h: int
    system: str | None = None
    oxygen: float = 100.0
    fires: dict[Cell, float] = field(default_factory=dict)
    breaches: dict[Cell, float] = field(default_factory=dict)
    lockdown: float = 0.0

    @property
    def cells(self) -> list[Cell]:
        return [(self.x + i, self.y + j) for j in range(self.h) for i in range(self.w)]

    @property
    def center(self) -> tuple[float, float]:
        return self.x + self.w / 2, self.y + self.h / 2


@dataclass
class Door:
    """Connects two rooms, or a room and space when ``room_b`` is None."""

    id: int
    room_a: int
    room_b: int | None
    cell_a: Cell
    cell_b: Cell
    open: bool = False
    hp: float = 100.0
    passing: float = 0.0  # seconds the door stays visually open for crew

    @property
    def airlock(self) -> bool:
        return self.room_b is None

    @property
    def center(self) -> tuple[float, float]:
        return (self.cell_a[0] + self.cell_b[0] + 1) / 2, (self.cell_a[1] + self.cell_b[1] + 1) / 2

    @property
    def vertical(self) -> bool:
        """True when the door leaf is a vertical line (left/right neighbours)."""
        return self.cell_a[1] == self.cell_b[1]


class Layout:
    """Rooms and doors of one ship instance."""

    def __init__(
        self, plan: tuple[str, ...], systems: dict[str, str], airlocks: tuple[str, ...] = ()
    ) -> None:
        self.width = max(len(row) for row in plan)
        self.height = len(plan)
        self.rooms: list[Room] = []
        self.doors: list[Door] = []
        self.cell_room: dict[Cell, int] = {}
        self._parse(plan, systems)
        self._connect()
        self._add_airlocks(airlocks)
        self.links: dict[Cell, list[tuple[Cell, Door | None]]] = {}
        self._build_links()

    def _parse(self, plan: tuple[str, ...], systems: dict[str, str]) -> None:
        found: dict[str, list[Cell]] = {}
        for y, row in enumerate(plan):
            for x, char in enumerate(row):
                if char != ".":
                    found.setdefault(char, []).append((x, y))
        for letter in sorted(found):
            cells = found[letter]
            xs, ys = [c[0] for c in cells], [c[1] for c in cells]
            x, y = min(xs), min(ys)
            w, h = max(xs) - x + 1, max(ys) - y + 1
            if w * h != len(cells):
                raise ValueError(f"room {letter} is not a rectangle")
            room = Room(len(self.rooms), letter, x, y, w, h, systems.get(letter))
            self.rooms.append(room)
            for cell in cells:
                self.cell_room[cell] = room.id

    def _connect(self) -> None:
        shared: dict[tuple[int, int], list[tuple[Cell, Cell]]] = {}
        for (x, y), room in self.cell_room.items():
            for other in ((x + 1, y), (x, y + 1)):
                neighbour = self.cell_room.get(other)
                if neighbour is not None and neighbour != room:
                    a, b, ca, cb = room, neighbour, (x, y), other
                    if a > b:
                        a, b, ca, cb = b, a, cb, ca
                    shared.setdefault((a, b), []).append((ca, cb))
        for (a, b), borders in sorted(shared.items()):
            ca, cb = sorted(borders)[(len(borders) - 1) // 2]
            self.doors.append(Door(len(self.doors), a, b, ca, cb))

    def _add_airlocks(self, letters: tuple[str, ...]) -> None:
        by_letter = {r.letter: r for r in self.rooms}
        for letter in letters:
            room = by_letter[letter]
            for x, y in room.cells:
                outside = next(
                    (c for c in ((x, y - 1), (x, y + 1), (x - 1, y)) if c not in self.cell_room),
                    None,
                )
                if outside is not None:
                    self.doors.append(Door(len(self.doors), room.id, None, (x, y), outside))
                    break
            else:
                raise ValueError(f"room {letter} has no outer wall for an airlock")

    def _build_links(self) -> None:
        for (x, y), room in self.cell_room.items():
            links: list[tuple[Cell, Door | None]] = []
            for other in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if self.cell_room.get(other) == room:
                    links.append((other, None))
            self.links[(x, y)] = links
        for door in self.doors:
            if not door.airlock:
                self.links[door.cell_a].append((door.cell_b, door))
                self.links[door.cell_b].append((door.cell_a, door))

    def room_of(self, system: str) -> Room | None:
        return next((r for r in self.rooms if r.system == system), None)

    def path(self, start: Cell, goal: Cell) -> list[Cell]:
        """Shortest walkable path excluding the start cell."""
        if start == goal:
            return []
        previous: dict[Cell, Cell] = {start: start}
        queue = deque([start])
        while queue:
            cell = queue.popleft()
            if cell == goal:
                break
            for other, _ in self.links[cell]:
                if other not in previous:
                    previous[other] = cell
                    queue.append(other)
        if goal not in previous:
            return []
        path = [goal]
        while previous[path[-1]] != start:
            path.append(previous[path[-1]])
        return path[::-1]

    def door_between(self, a: Cell, b: Cell) -> Door | None:
        return next((door for other, door in self.links[a] if other == b), None)

    def neighbours(self, room_id: int) -> list[int]:
        out = []
        for door in self.doors:
            if door.room_a == room_id and door.room_b is not None:
                out.append(door.room_b)
            elif door.room_b == room_id:
                out.append(door.room_a)
        return out
