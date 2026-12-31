"""Draws crew sprite sheets and portraits as shaded vector figures.

Usage: uv run --with numpy --with scipy --with pillow python -m scripts.art.crew
Frames: idle ×2, walk ×4, work ×2, fight ×2.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

OUT = Path(__file__).resolve().parents[2] / "assets/sprites/crew"
FRAME = 64
PORTRAIT = 256
BIG = 512  # drawing resolution
FRAMES = [
    ("idle", 0),
    ("idle", 1),
    ("walk", 0),
    ("walk", 1),
    ("walk", 2),
    ("walk", 3),
    ("work", 0),
    ("work", 1),
    ("fight", 0),
    ("fight", 1),
]
INK = (30, 24, 34, 255)


class Pen:
    """Draws on a 100x100 coordinate system."""

    def __init__(self) -> None:
        self.image = Image.new("RGBA", (BIG, BIG))
        self.draw = ImageDraw.Draw(self.image)
        self.k = BIG / 100

    def _box(self, x: float, y: float, rx: float, ry: float) -> list[float]:
        return [(x - rx) * self.k, (y - ry) * self.k, (x + rx) * self.k, (y + ry) * self.k]

    def oval(
        self, x: float, y: float, rx: float, ry: float, fill: tuple, line: float = 1.6
    ) -> None:
        if line:
            self.draw.ellipse(self._box(x, y, rx + line, ry + line), fill=INK)
        self.draw.ellipse(self._box(x, y, rx, ry), fill=fill)

    def box(
        self, x: float, y: float, rx: float, ry: float, r: float, fill: tuple, line: float = 1.6
    ) -> None:
        if line:
            self.draw.rounded_rectangle(
                self._box(x, y, rx + line, ry + line), (r + line) * self.k, fill=INK
            )
        self.draw.rounded_rectangle(self._box(x, y, rx, ry), r * self.k, fill=fill)

    def poly(self, points: list[tuple[float, float]], fill: tuple, line: float = 1.6) -> None:
        pts = [(x * self.k, y * self.k) for x, y in points]
        if line:
            self.draw.line(
                [*pts, pts[0], pts[1]], fill=INK, width=int(line * 2 * self.k), joint="curve"
            )
        self.draw.polygon(pts, fill=fill)

    def limb(
        self, a: tuple[float, float], b: tuple[float, float], width: float, fill: tuple
    ) -> None:
        for w, color in ((width + 3.2, INK), (width, fill)):
            self.draw.line(
                [a[0] * self.k, a[1] * self.k, b[0] * self.k, b[1] * self.k],
                fill=color,
                width=int(w * self.k),
            )
            for x, y in (a, b):
                self.draw.ellipse(self._box(x, y, w / 2, w / 2), fill=color)

    def arc(
        self,
        x: float,
        y: float,
        rx: float,
        ry: float,
        start: float,
        end: float,
        width: float = 1.8,
        fill: tuple = INK,
    ) -> None:
        self.draw.arc(self._box(x, y, rx, ry), start, end, fill=fill, width=int(width * self.k))

    def eyes(
        self,
        x: float,
        y: float,
        gap: float,
        r: float,
        look: float = 0.3,
        lid: tuple | None = None,
        angry: bool = False,
    ) -> None:
        for side in (-1, 1):
            cx = x + side * gap
            self.oval(cx, y, r, r * 1.12, (255, 255, 252, 255), 1.0)
            self.oval(cx + r * look, y + r * 0.1, r * 0.52, r * 0.62, (26, 20, 30, 255), 0)
            self.oval(
                cx + r * look + r * 0.16, y - r * 0.2, r * 0.18, r * 0.2, (255, 255, 255, 255), 0
            )
            if lid:
                self.draw.pieslice(self._box(cx, y, r + 0.6, r * 1.12 + 0.6), 180, 360, fill=lid)
            if angry:
                self.draw.line(
                    [
                        (cx - side * r * 1.1) * self.k,
                        (y - r * 0.6) * self.k,
                        (cx + side * r * 1.1) * self.k,
                        (y - r * 1.5) * self.k,
                    ],
                    fill=INK,
                    width=int(2 * self.k),
                )


class Pose:
    """Limb positions derived from an animation frame."""

    def __init__(self, name: str, step: int) -> None:
        self.name, self.step = name, step
        phase = step / 4 * math.tau if name == "walk" else 0.0
        self.bob = {
            "idle": 0.0 if step == 0 else 1.2,
            "walk": -2.4 * abs(math.sin(phase)),
            "work": step * 1.5,
            "fight": -step * 1.0,
        }[name]
        self.lean = {"fight": 5.0 * step, "work": 2.0}.get(name, 0.0)
        swing = math.cos(phase) * 8 if name == "walk" else 0.0
        self.leg_a, self.leg_b = swing, -swing
        self.lift_a = max(0.0, math.sin(phase)) * 5 if name == "walk" else 0.0
        self.lift_b = max(0.0, -math.sin(phase)) * 5 if name == "walk" else 0.0
        self.hand_front = {
            "idle": (22, 14),
            "walk": (18 - swing * 0.6, 13),
            "work": (25, 2 + step * 9),
            "fight": (24 + step * 11, 0 - step * 3),
        }[name]
        self.hand_back = {
            "idle": (-22, 14),
            "walk": (-18 + swing * 0.6, 13),
            "work": (-19, 9),
            "fight": (-15, 3),
        }[name]
        self.angry = name == "fight"


def legs(
    pen: Pen,
    pose: Pose,
    color: tuple,
    shoe: tuple,
    spread: float = 8,
    top: float = 76,
    width: float = 8,
) -> None:
    for x, swing, lift in (
        (50 - spread, pose.leg_b, pose.lift_b),
        (50 + spread, pose.leg_a, pose.lift_a),
    ):
        foot = (x + swing, 91 - lift)
        pen.limb((x, top), foot, width, color)
        pen.oval(foot[0] + 2.4, foot[1] + 2, 6.4, 3.8, shoe)


def tool(pen: Pen, pose: Pose, x: float, y: float) -> None:
    if pose.name == "work":  # wrench
        pen.limb((x, y), (x + 9, y - 9), 3.4, (190, 198, 210, 255))
        pen.oval(x + 10.5, y - 10.5, 4.6, 4.6, (190, 198, 210, 255))
        pen.oval(x + 13, y - 13, 2.6, 2.6, INK, 0)


def human(suit: tuple, skin: tuple, hair: tuple, style: str) -> Callable[[Pen, Pose], None]:
    """Builds one look: moustache, bob, glasses, bald, bun or curls."""
    blush = (*(int(c * 0.86) for c in skin[:3]), 255)

    def paint(pen: Pen, pose: Pose) -> None:
        b = pose.bob
        legs(pen, pose, (46, 60, 92, 255), (74, 50, 40, 255))
        back = (50 + pose.hand_back[0], 58 + b + pose.hand_back[1])
        pen.limb((38, 60 + b), back, 7, suit)
        pen.box(50 + pose.lean * 0.4, 66 + b, 15, 14, 7, suit)
        pen.poly(
            [(47, 54 + b), (55, 54 + b), (52.5, 72 + b), (50.5, 72 + b)], (238, 82, 64, 255), 0.8
        )
        pen.box(41, 66 + b, 4, 3, 1, (250, 250, 250, 255), 0.6)
        x, y = 50 + pose.lean, 34 + b
        if style == "bob":
            pen.box(x - 3, y + 2, 22, 21, 12, hair)
        elif style == "bun":
            pen.oval(x - 12, y - 21, 9, 8, hair)
        elif style == "curls":
            for i in range(7):
                pen.oval(x - 21 + i * 7, y - 12 - 7 * (1 - abs(i - 3) / 3), 7.5, 7.5, hair)
        pen.oval(x, y, 20, 20, skin)
        if style != "bald":
            pen.poly(
                [
                    (x - 20, y - 3),
                    (x - 19, y - 14),
                    (x - 8, y - 22),
                    (x + 6, y - 22),
                    (x + 18, y - 14),
                    (x + 19, y - 6),
                    (x + 10, y - 12),
                    (x - 6, y - 11),
                    (x - 14, y - 4),
                ],
                hair,
                1.2,
            )
        else:
            pen.poly([(x - 20, y + 2), (x - 19, y - 8), (x - 14, y - 6), (x - 15, y + 4)], hair, 1)
        pen.eyes(x + 3, y + 1, 8, 4.8, angry=pose.angry)
        if style in ("glasses", "bun"):
            for side in (-5, 11):
                pen.arc(x + side, y + 1, 7, 7, 0, 360)
        pen.oval(x + 5, y + 7, 3.2, 2.4, blush, 0)
        if style in ("moustache", "bald"):
            pen.poly(
                [
                    (x - 5, y + 11),
                    (x + 5, y + 9),
                    (x + 15, y + 11),
                    (x + 12, y + 14),
                    (x + 5, y + 12),
                    (x - 2, y + 14),
                ],
                hair,
                0,
            )
        elif pose.angry:
            pen.arc(x + 4, y + 15, 5, 3, 200, 340)
        else:
            pen.arc(x + 4, y + 9, 6, 5, 20, 160)
        front = (50 + pose.hand_front[0], 58 + b + pose.hand_front[1])
        pen.limb((62, 60 + b), front, 7, suit)
        pen.oval(*front, 4.4, 4.4, skin)
        tool(pen, pose, *front)

    return paint


def toast(pen: Pen, pose: Pose) -> None:
    b, chrome = pose.bob, (188, 198, 212, 255)
    legs(pen, pose, (92, 98, 110, 255), (60, 62, 72, 255), 10, 78, 6)
    pop = 0 if pose.name in ("idle", "walk") else 5
    for x in (42, 58):
        pen.box(x + pose.lean, 30 + b - pop, 8, 14, 5, (226, 168, 92, 255))
        pen.box(x + pose.lean, 31 + b - pop, 5.4, 11, 4, (248, 212, 146, 255), 0)
    pen.limb(
        (28, 62 + b),
        (50 + pose.hand_back[0] * 1.2, 60 + b + pose.hand_back[1]),
        5,
        (110, 118, 130, 255),
    )
    pen.box(50 + pose.lean * 0.5, 58 + b, 25, 22, 9, chrome)
    pen.box(50 + pose.lean * 0.5, 41 + b, 20, 2, 2, (44, 40, 46, 255), 0)
    pen.box(50 + pose.lean * 0.5, 76 + b, 21, 2.4, 2, (222, 122, 60, 255), 0)
    x, y = 53 + pose.lean, 55 + b
    pen.eyes(x, y, 9, 5.6, angry=pose.angry)
    if pose.angry:
        pen.arc(x, y + 15, 7, 5, 200, 340)
    else:
        pen.arc(x, y + 7, 7, 6, 20, 160)
    pen.oval(x - 16, y + 12, 3.4, 3.4, (238, 92, 70, 255), 1)
    front = (54 + pose.hand_front[0] * 1.25, 60 + b + pose.hand_front[1])
    pen.limb((75, 62 + b), front, 5, (110, 118, 130, 255))
    pen.oval(*front, 4.4, 4.4, (60, 62, 72, 255))
    tool(pen, pose, *front)


def claw(pen: Pen, x: float, y: float, size: float, side: int, wide: float) -> None:
    red = (232, 84, 60, 255)
    pen.poly(
        [
            (x, y + size),
            (x + side * size * 0.9, y + size * 0.3),
            (x + side * size * (0.9 + wide), y - size),
            (x + side * size * 0.35, y - size * 0.1),
        ],
        red,
    )
    pen.poly(
        [
            (x, y + size),
            (x - side * size * 0.75, y + size * 0.2),
            (x - side * size * wide, y - size * 1.05),
            (x + side * size * 0.15, y),
        ],
        red,
    )


def crab(pen: Pen, pose: Pose) -> None:
    b, red, dark = pose.bob, (218, 70, 52, 255), (164, 44, 42, 255)
    for i, x in enumerate((26, 38, 62, 74)):
        lift = pose.lift_a if i % 2 else pose.lift_b
        pen.limb(
            (50 + (x - 50) * 0.7, 72 + b),
            (x + (pose.leg_a if i % 2 else pose.leg_b) * 0.6, 92 - lift),
            5,
            dark,
        )
    for x in (40, 60):
        pen.limb((x + pose.lean, 50 + b), (x + (x - 50) * 0.3 + pose.lean, 28 + b), 4, dark)
    pen.limb((26, 62 + b), (17, 50 + b), 6, dark)
    pen.limb((74, 62 + b), (83 + pose.hand_front[0] * 0.1, 48 + b), 6, dark)
    pen.oval(50 + pose.lean * 0.5, 63 + b, 28, 18, red)
    for x, y in ((36, 56), (50, 52), (64, 56)):
        pen.oval(x + pose.lean * 0.5, y + b, 2.6, 2, (244, 130, 96, 255), 0)
    pen.eyes(51 + pose.lean, 24 + b, 13, 7.4, angry=pose.angry)
    pen.arc(53 + pose.lean, 64 + b, 9, 7, 20, 160, 2.2)
    snap = 0.15 if pose.step % 2 else 0.5
    claw(pen, 15, 38 + b, 12, -1, snap)
    claw(pen, 86 + pose.step * (3 if pose.angry else 0), 36 + b, 13, 1, snap)


def dumpling(pen: Pen, pose: Pose) -> None:
    b, dough = pose.bob, (240, 218, 172, 255)
    legs(pen, pose, (222, 190, 138, 255), (110, 74, 48, 255), 12, 80, 9)
    pen.limb(
        (24, 62 + b), (48 + pose.hand_back[0] * 1.35, 62 + b + pose.hand_back[1] * 0.7), 8, dough
    )
    pen.oval(50 + pose.lean * 0.4, 54 + b, 31, 30, dough)
    for x, y, r in (
        (30, 46, 2),
        (38, 70, 2.4),
        (66, 74, 2),
        (72, 44, 2.2),
        (55, 78, 1.8),
        (28, 62, 1.6),
    ):
        pen.oval(x, y + b, r * 1.4, r, (112, 152, 74, 255), 0)
    pen.box(50, 26 + b, 14, 3, 2, (250, 250, 250, 255))
    pen.oval(43, 16 + b, 8, 8, (250, 250, 250, 255))
    pen.oval(58, 16 + b, 8, 8, (250, 250, 250, 255))
    pen.oval(50, 13 + b, 9, 9, (250, 250, 250, 255), 0)
    x, y = 54 + pose.lean, 50 + b
    pen.eyes(x, y, 10, 5, lid=None if pose.angry else (226, 200, 150, 255), angry=pose.angry)
    pen.oval(x - 17, y + 8, 4, 2.6, (244, 160, 130, 255), 0)
    pen.oval(x + 17, y + 8, 4, 2.6, (244, 160, 130, 255), 0)
    pen.arc(x, y + 9, 6, 4, 20, 160)
    front = (55 + pose.hand_front[0] * 1.35, 62 + b + pose.hand_front[1] * 0.7)
    pen.limb((78, 62 + b), front, 8, dough)
    tool(pen, pose, *front)


def lumen(pen: Pen, pose: Pose) -> None:
    b, glass = pose.bob, (255, 238, 140, 255)
    legs(pen, pose, (96, 104, 118, 255), (58, 62, 74, 255), 6, 82, 5)
    pen.limb(
        (40, 72 + b),
        (50 + pose.hand_back[0], 66 + b + pose.hand_back[1] * 0.6),
        4.6,
        (120, 128, 142, 255),
    )
    pen.oval(50 + pose.lean, 36 + b, 26, 26, glass)
    pen.poly([(34, 52 + b), (66, 52 + b), (60, 68 + b), (40, 68 + b)], glass)
    pen.oval(50 + pose.lean, 38 + b, 23, 23, (255, 246, 180, 255), 0)
    pen.oval(41 + pose.lean, 24 + b, 6, 4, (255, 255, 255, 255), 0)
    zig = [(40, 60), (44, 50), (48, 58), (52, 50), (56, 58), (60, 50)]
    pen.draw.line(
        [((x) * pen.k, (y + b) * pen.k) for x, y in zig],
        fill=(255, 150, 50, 255),
        width=int(1.8 * pen.k),
    )
    for i, y in enumerate((70, 75, 80)):
        pen.box(50, y + b, 12 - i, 2.4, 2, (164, 172, 186, 255), 1.2)
    x, y = 54 + pose.lean, 36 + b
    pen.eyes(x, y, 9.5, 5.4, angry=pose.angry)
    pen.arc(x, y + 8, 5, 4, 10, 170)
    front = (50 + pose.hand_front[0], 66 + b + pose.hand_front[1] * 0.6)
    pen.limb((60, 72 + b), front, 4.6, (120, 128, 142, 255))
    pen.oval(*front, 3.6, 3.6, (58, 62, 74, 255))
    tool(pen, pose, *front)


def slime(pen: Pen, pose: Pose) -> None:
    b, goo, dark = pose.bob * 1.6, (150, 222, 120, 255), (104, 178, 92, 255)
    w = 27 + b * 0.8 + abs(pose.leg_a) * 0.3
    pen.oval(50 + pose.leg_a * 0.4, 86, w + 5, 8, dark)
    pen.oval(50 + pose.lean, 60 + b, w, 32 - b * 0.7, goo)
    pen.oval(50 + pose.leg_a * 0.3, 84, w + 2, 6.4, goo, 0)
    pen.limb((50 + pose.lean, 30 + b), (44 + pose.lean, 16 + b * 1.4), 3.4, goo)
    pen.oval(43 + pose.lean, 13 + b * 1.4, 5, 5, (255, 180, 230, 255))
    for x, y, r in ((34, 70, 4), (66, 76, 3), (62, 44, 2.6), (40, 52, 2)):
        pen.oval(x, y + b, r, r, (196, 246, 160, 255), 0)
    x, y = 54 + pose.lean, 52 + b
    pen.eyes(x - 1, y, 10, 6.4, angry=pose.angry)
    pen.oval(x - 1, y - 14, 4.6, 5, (255, 255, 252, 255), 1)
    pen.oval(x + 0.4, y - 14, 2.4, 2.8, (90, 30, 110, 255), 0)
    pen.oval(x, y + 14, 8, 4 + (3 if pose.angry else 0), (70, 110, 62, 255), 1)
    front = (56 + pose.hand_front[0] * 1.15, 64 + b + pose.hand_front[1] * 0.7)
    pen.limb((72, 68 + b), front, 7, goo)
    tool(pen, pose, *front)


def vacuum(pen: Pen, pose: Pose) -> None:
    b, body = pose.bob, (74, 146, 164, 255)
    pen.oval(32 + pose.leg_b * 0.3, 88, 8, 8, (50, 54, 66, 255))
    pen.oval(66 + pose.leg_a * 0.3, 88, 8, 8, (50, 54, 66, 255))
    for x in (32 + pose.leg_b * 0.3, 66 + pose.leg_a * 0.3):
        pen.oval(x, 88, 3, 3, (170, 178, 192, 255), 0)
    pen.oval(49, 58 + b, 29, 27, body)
    pen.box(49, 70 + b, 27, 4, 3, (236, 88, 76, 255), 0)
    pen.oval(36, 42 + b, 7, 4, (150, 208, 220, 255), 0)
    end = (62 + pose.hand_front[0] * 1.1, 60 + b + pose.hand_front[1] * 1.3)
    points = [(56, 34 + b), (66, 20 + b), (82, 24 + b), (88, 40 + b), end]
    for width, color in ((11, INK), (7.4, (92, 98, 114, 255))):
        pen.draw.line(
            [(x * pen.k, y * pen.k) for x, y in points],
            fill=color,
            width=int(width * pen.k),
            joint="curve",
        )
    pen.box(end[0], end[1] + 3, 11, 4, 2, (50, 54, 66, 255))
    x, y = 50 + pose.lean, 52 + b
    pen.eyes(x, y, 10, 6.2, angry=pose.angry)
    pen.box(x, y + 12, 7, 2.4, 2, (36, 60, 72, 255), 0.8)


def clerk(pen: Pen, pose: Pose) -> None:
    b, grey = pose.bob, (156, 164, 150, 255)
    legs(pen, pose, (74, 72, 70, 255), (44, 40, 42, 255), 10, 82, 7)
    pen.limb((30, 58 + b), (48 + pose.hand_back[0] * 1.2, 58 + b + pose.hand_back[1]), 6, grey)
    pen.poly([(33, 16 + b), (56, 10 + b), (62, 30 + b), (34, 30 + b)], (250, 248, 236, 255))
    pen.box(50 + pose.lean * 0.4, 53 + b, 23, 30, 3, grey)
    for y in (68, 78):
        pen.box(50 + pose.lean * 0.4, y + b, 19, 4, 1.6, (182, 190, 174, 255), 1)
        pen.box(50 + pose.lean * 0.4, y + b, 5, 1.2, 1, (70, 72, 72, 255), 0)
    x, y = 53 + pose.lean, 40 + b
    pen.eyes(x, y, 9, 5, lid=None if pose.angry else (130, 138, 126, 255), angry=pose.angry)
    for side in (-1, 1):
        pen.arc(x + side * 9, y, 7.4, 7.4, 0, 360, 1.6, (70, 48, 36, 255))
    pen.draw.line(
        [(x - 2) * pen.k, y * pen.k, (x + 2) * pen.k, y * pen.k],
        fill=(70, 48, 36, 255),
        width=int(1.6 * pen.k),
    )
    pen.arc(x, y + 17, 6, 4, 200, 340)
    pen.poly(
        [
            (x - 7, y + 20),
            (x, y + 23),
            (x + 7, y + 20),
            (x + 7, y + 26),
            (x, y + 23),
            (x - 7, y + 26),
        ],
        (188, 52, 48, 255),
        0.8,
    )
    front = (54 + pose.hand_front[0] * 1.2, 58 + b + pose.hand_front[1])
    pen.limb((72, 58 + b), front, 6, grey)
    if pose.name == "work":
        tool(pen, pose, *front)
    else:  # rubber stamp
        pen.box(front[0], front[1] - 4, 2.4, 5, 1, (150, 92, 52, 255), 1.2)
        pen.box(front[0], front[1] + 3, 6, 3, 1, (188, 52, 48, 255), 1.2)


def bot(shell: tuple, eye: tuple, kind: str) -> Callable[[Pen, Pose], None]:
    def paint(pen: Pen, pose: Pose) -> None:
        b = pose.bob
        if kind == "guard":
            for x, s in ((28, pose.leg_a), (40, pose.leg_b), (60, pose.leg_a), (72, pose.leg_b)):
                pen.limb((x, 72 + b), (x + s * 0.6, 91), 6, (82, 88, 100, 255))
            pen.limb((22, 60 + b), (12, 46 + b - pose.step * 3), 4, shell)
            pen.box(46, 64 + b, 26, 12, 7, shell)
            pen.box(72 + pose.lean, 48 + b, 16, 13, 5, shell)
            pen.poly([(60, 38 + b), (64, 22 + b), (72, 36 + b)], shell)
            pen.box(86 + pose.lean, 52 + b, 7, 6, 2, (82, 88, 100, 255))
            pen.oval(74 + pose.lean, 45 + b, 4.6, 4.6, eye)
            return
        legs(pen, pose, (82, 88, 100, 255), (50, 54, 64, 255), 9, 78, 6)
        pen.limb(
            (30, 60 + b),
            (48 + pose.hand_back[0] * 1.2, 58 + b + pose.hand_back[1]),
            5,
            (110, 116, 130, 255),
        )
        pen.box(50, 62 + b, 21, 17, 6, shell)
        pen.box(50 + pose.lean, 32 + b, 17, 14, 6, shell)
        pen.box(53 + pose.lean, 32 + b, 12, 5, 4, (24, 28, 38, 255), 0.8)
        pen.oval(57 + pose.lean, 32 + b, 3.4, 3.4, eye, 0)
        if kind == "repair":
            pen.box(50 + pose.lean, 16 + b, 19, 4, 3, (236, 176, 60, 255))
            pen.box(50 + pose.lean, 12 + b, 12, 5, 4, (236, 176, 60, 255))
        else:
            pen.box(50 + pose.lean, 17 + b, 17, 2, 1, (40, 34, 40, 255))
            pen.box(50 + pose.lean, 10 + b, 11, 7, 2, (40, 34, 40, 255))
            pen.poly([(46, 48 + b), (54, 48 + b), (50, 64 + b)], (222, 60, 60, 255), 0.8)
        front = (54 + pose.hand_front[0] * 1.1, 58 + b + pose.hand_front[1])
        pen.limb((70, 60 + b), front, 5, (110, 116, 130, 255))
        tool(pen, pose, *front)

    return paint


FIGURES: dict[str, Callable[[Pen, Pose], None]] = {
    "human": human((64, 122, 196, 255), (246, 200, 164, 255), (112, 70, 44, 255), "moustache"),
    "human_2": human((70, 156, 116, 255), (250, 214, 184, 255), (228, 176, 74, 255), "bob"),
    "human_3": human((196, 92, 78, 255), (150, 100, 70, 255), (40, 32, 34, 255), "curls"),
    "human_4": human((132, 100, 178, 255), (240, 196, 158, 255), (150, 150, 162, 255), "bald"),
    "human_5": human((214, 148, 60, 255), (206, 152, 112, 255), (52, 40, 40, 255), "bun"),
    "human_6": human((72, 92, 112, 255), (248, 206, 172, 255), (196, 88, 44, 255), "glasses"),
    "toast": toast,
    "crab": crab,
    "dumpling": dumpling,
    "lumen": lumen,
    "slime": slime,
    "vacuum": vacuum,
    "clerk": clerk,
    "bot_repair": bot((120, 156, 196, 255), (130, 240, 160, 255), "repair"),
    "bot_guard": bot((186, 192, 204, 255), (255, 90, 80, 255), "guard"),
    "bot_boarder": bot((128, 112, 146, 255), (255, 210, 90, 255), "boarder"),
}


def shade(image: Image.Image) -> Image.Image:
    """Adds soft volume, a highlight from the upper left and a rim light."""
    pixels = np.asarray(image, np.float32)
    alpha = pixels[..., 3] / 255
    inside = ndi.distance_transform_edt(alpha > 0.5) / BIG
    height = ndi.gaussian_filter(np.sqrt(np.clip(inside / 0.16, 0, 1)), 7) * BIG * 0.10
    gray = pixels[..., :3].mean(axis=2)
    height += ndi.gaussian_filter(gray, 3) * 0.05
    gy, gx = np.gradient(height)
    nz = 1 / np.sqrt(gx**2 + gy**2 + 1)
    light = np.clip((gx * 0.5 + gy * 0.72 + 0.62) * nz, 0, 1.4)
    rgb = pixels[..., :3] * (0.58 + light * 0.62)[..., None]
    rgb += (np.clip(light - 0.85, 0, 1) * 60)[..., None]
    out = np.dstack([np.clip(rgb, 0, 255), pixels[..., 3]]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, figure in FIGURES.items():
        sheet = Image.new("RGBA", (FRAME * len(FRAMES), FRAME))
        for i, (pose, step) in enumerate(FRAMES):
            pen = Pen()
            figure(pen, Pose(pose, step))
            image = shade(pen.image)
            sheet.alpha_composite(image.resize((FRAME, FRAME), Image.LANCZOS), (i * FRAME, 0))
            if i == 0:
                image.resize((PORTRAIT, PORTRAIT), Image.LANCZOS).save(
                    OUT / f"{name}_portrait.png", optimize=True
                )
        sheet.save(OUT / f"{name}.png", optimize=True)


if __name__ == "__main__":
    main()
