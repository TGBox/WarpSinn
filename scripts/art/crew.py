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
    """Builds one look, the style names hair, beard and glasses."""
    feminine = style in ("bob", "bun", "curls", "long", "ponytail", "pixie")
    blush = (*(int(c * 0.86) for c in skin[:3]), 255)

    def paint(pen: Pen, pose: Pose) -> None:
        b = pose.bob
        legs(pen, pose, (46, 60, 92, 255), (74, 50, 40, 255))
        if style == "long":
            pen.box(48 + pose.lean, 44 + b, 23, 28, 13, hair)
        back = (50 + pose.hand_back[0], 58 + b + pose.hand_back[1])
        pen.limb((38, 60 + b), back, 7, suit)
        pen.oval(*back, 4.4, 4.4, skin)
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
        elif style == "ponytail":
            pen.oval(x - 21, y - 10, 6, 6, hair)
            pen.poly([(x - 25, y - 9), (x - 17, y - 7), (x - 22, y + 20), (x - 30, y + 14)], hair)
        pen.oval(x, y, 20, 20, skin)
        if style == "beard":
            pen.poly(
                [
                    (x - 15, y + 5),
                    (x - 4, y + 8),
                    (x + 5, y + 6),
                    (x + 14, y + 8),
                    (x + 19, y + 4),
                    (x + 15, y + 18),
                    (x + 4, y + 24),
                    (x - 9, y + 19),
                ],
                hair,
                1,
            )
        if style == "pixie":
            pen.poly(
                [
                    (x - 21, y + 3),
                    (x - 21, y - 12),
                    (x - 10, y - 23),
                    (x + 8, y - 23),
                    (x + 20, y - 12),
                    (x + 19, y - 3),
                    (x + 9, y - 6),
                    (x - 8, y - 14),
                    (x - 15, y - 3),
                ],
                hair,
                1.2,
            )
        elif style == "quiff":
            pen.poly(
                [
                    (x - 20, y - 1),
                    (x - 20, y - 14),
                    (x - 8, y - 20),
                    (x + 2, y - 31),
                    (x + 19, y - 27),
                    (x + 20, y - 12),
                    (x + 8, y - 14),
                    (x - 12, y - 10),
                ],
                hair,
                1.2,
            )
        elif style != "bald":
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
        if feminine:  # lashes
            for side, out in ((-5, -1), (11, 1)):
                for dy in (-4.6, -2.4):
                    pen.draw.line(
                        [
                            (x + side + out * 3.6) * pen.k,
                            (y + 1 + dy) * pen.k,
                            (x + side + out * 7.4) * pen.k,
                            (y - 1.6 + dy) * pen.k,
                        ],
                        fill=INK,
                        width=int(1.3 * pen.k),
                    )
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
            pen.arc(x + 4, y + 9, 6, 5, 20, 160, fill=(168, 52, 62, 255) if feminine else INK)
        front = (50 + pose.hand_front[0], 58 + b + pose.hand_front[1])
        pen.limb((62, 60 + b), front, 7, suit)
        pen.oval(*front, 4.4, 4.4, skin)
        tool(pen, pose, *front)

    return paint


def toast(pen: Pen, pose: Pose) -> None:
    """Scrapling: an android welded together from mismatched wreck parts."""
    b, steel, rust = pose.bob, (150, 160, 174, 255), (178, 96, 56, 255)
    dark, hazard = (70, 74, 86, 255), (228, 182, 62, 255)
    legs(pen, pose, dark, (52, 54, 64, 255), 9, 78, 6)
    back = (50 + pose.hand_back[0] * 1.15, 58 + b + pose.hand_back[1])
    pen.limb((32, 58 + b), back, 5, rust)
    pen.oval(*back, 4.6, 4.6, dark)
    cx = 50 + pose.lean * 0.4
    pen.poly([(cx - 19, 50 + b), (cx + 18, 47 + b), (cx + 14, 79 + b), (cx - 14, 79 + b)], steel)
    pen.poly([(cx - 17, 52 + b), (cx - 2, 51 + b), (cx - 4, 65 + b), (cx - 15, 64 + b)], rust, 0.8)
    pen.oval(cx + 7, 61 + b, 5.4, 5.4, (40, 44, 54, 255), 1)
    pen.oval(cx + 7, 61 + b, 3.2, 3.2, (110, 230, 210, 255), 0)
    pen.box(cx, 74 + b, 12, 2, 1, hazard, 0.6)
    x, y = 52 + pose.lean, 31 + b
    pen.limb((x - 3, 47 + b), (x - 1, 42 + b), 7, dark)
    pen.limb((x - 13, y - 12), (x - 17, y - 24), 2.4, dark)
    pen.oval(x - 17, y - 25, 3, 3, (255, 92, 70, 255), 1)
    pen.poly(
        [
            (x - 19, y - 9),
            (x - 9, y - 17),
            (x + 13, y - 15),
            (x + 19, y - 5),
            (x + 16, y + 13),
            (x - 14, y + 14),
        ],
        steel,
    )
    pen.poly([(x + 4, y - 15), (x + 13, y - 15), (x + 19, y - 5), (x + 6, y - 6)], rust, 0.8)
    pen.poly([(x - 15, y - 5), (x + 18, y - 4), (x + 16, y + 6), (x - 13, y + 5)], dark, 0.6)
    pen.oval(x - 4, y, 5.6, 5.6, (255, 176, 66, 255), 1)
    pen.oval(x - 3, y - 1, 2, 2, (255, 246, 210, 255), 0)
    pen.oval(x + 10, y + 1, 3.2, 3.2, (255, 92, 70, 255) if pose.angry else hazard, 1)
    for i in range(5):  # riveted jaw
        pen.box(x - 8 + i * 5, y + 10, 1.5, 2.2, 0.4, (222, 226, 232, 255), 0.7)
    front = (53 + pose.hand_front[0] * 1.15, 58 + b + pose.hand_front[1])
    pen.limb((69, 57 + b), front, 6, steel)
    pen.oval(69, 56 + b, 6, 6, hazard)
    pen.oval(*front, 4.6, 4.6, dark)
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
    """Basaltling: a walking boulder with glowing cracks."""
    b, rock, light = pose.bob, (98, 92, 104, 255), (128, 120, 132, 255)
    dark, lava = (66, 62, 74, 255), (255, 142, 48, 255)
    legs(pen, pose, dark, (54, 50, 62, 255), 13, 80, 12)
    hand = (46 + pose.hand_back[0] * 1.35, 64 + b + pose.hand_back[1] * 0.7)
    pen.limb((24, 56 + b), hand, 10, dark)
    pen.oval(*hand, 7, 7, rock)
    cx = 50 + pose.lean * 0.4
    pen.poly(
        [
            (cx - 32, 56 + b),
            (cx - 25, 34 + b),
            (cx - 10, 20 + b),
            (cx + 12, 17 + b),
            (cx + 27, 32 + b),
            (cx + 32, 56 + b),
            (cx + 22, 80 + b),
            (cx - 20, 81 + b),
        ],
        rock,
    )
    facets = (
        [(-25, 34), (-10, 20), (-6, 32), (-20, 44)],
        [(12, 17), (27, 32), (14, 34), (4, 24)],
        [(-32, 56), (-22, 52), (-16, 70), (-20, 81)],
    )
    for facet in facets:
        pen.poly([(cx + x, y + b) for x, y in facet], light, 0)
    cracks = (
        [(-8, 20), (-4, 28), (-10, 34)],
        [(26, 58), (18, 64), (21, 73), (13, 80)],
        [(-28, 60), (-20, 63), (-14, 74), (-5, 78)],
    )
    for crack in cracks:
        for width, color in ((4.4, (190, 58, 32, 255)), (2.2, lava)):
            pen.draw.line(
                [((cx + x) * pen.k, (y + b) * pen.k) for x, y in crack],
                fill=color,
                width=int(width * pen.k),
                joint="curve",
            )
    for x, y, r in ((-20, 31, 4.5), (-15, 25, 5), (-25, 38, 3.6)):  # moss
        pen.oval(cx + x, y + b, r * 1.3, r, (104, 142, 74, 255), 0)
    x, y = 54 + pose.lean, 48 + b
    pen.poly([(x - 20, y - 7), (x + 20, y - 7), (x + 17, y - 1), (x - 17, y - 1)], dark, 0.8)
    for side in (-1, 1):
        pen.oval(x + side * 9.5, y + 4, 5, 3.6 if not pose.angry else 2.6, (60, 24, 24, 255), 1)
        pen.oval(x + side * 9.5 + 1, y + 4, 3.4, 2.4 if not pose.angry else 1.8, lava, 0)
    pen.poly([(x - 9, y + 15), (x + 9, y + 14), (x + 7, y + 18), (x - 6, y + 19)], dark, 0.8)
    front = (55 + pose.hand_front[0] * 1.35, 64 + b + pose.hand_front[1] * 0.7)
    pen.limb((78, 57 + b), front, 10, rock)
    pen.oval(*front, 7.4, 7.4, light)
    tool(pen, pose, *front)


def lumen(pen: Pen, pose: Pose) -> None:
    """Lumenaut: a flame of plasma behind the visor of a containment suit."""
    b, suit, trim = pose.bob, (62, 70, 104, 255), (232, 190, 88, 255)
    legs(pen, pose, suit, (40, 44, 66, 255), 7, 78, 7)
    back = (50 + pose.hand_back[0], 60 + b + pose.hand_back[1] * 0.8)
    pen.limb((38, 60 + b), back, 6, suit)
    pen.oval(*back, 4.4, 4.4, trim)
    pen.box(34 + pose.lean * 0.3, 60 + b, 5, 13, 3, (46, 50, 76, 255))
    cx = 50 + pose.lean * 0.4
    pen.box(cx, 66 + b, 14, 14, 6, suit)
    pen.box(cx + 1, 65 + b, 6, 8, 3, (40, 30, 40, 255), 1)
    pen.oval(cx + 1, 66 + b, 3.6, 5.4, (255, 176, 60, 255), 0)
    pen.oval(cx + 1, 67 + b, 1.8, 3, (255, 250, 210, 255), 0)
    x, y = 51 + pose.lean, 33 + b
    pen.box(x, y + 18, 13, 3, 2, trim)
    pen.oval(x, y, 23, 22, trim)
    pen.oval(x + 1, y, 19, 18.4, (66, 30, 52, 255), 1)
    flick = (pose.step % 2) * 2.5
    for size, color in (
        (1.0, (255, 112, 44, 255)),
        (0.78, (255, 186, 66, 255)),
        (0.52, (255, 244, 186, 255)),
    ):
        base = y + 15
        pen.poly(
            [
                (x + 1 - 15 * size, base - 6 * size),
                (x + 1 - 13 * size, base - 17 * size),
                (x + 1 - 6 * size, base - 14 * size),
                (x + 1 - (3 - flick) * size, base - 31 * size),
                (x + 1 + 6 * size, base - 17 * size),
                (x + 1 + (12 + flick * 0.6) * size, base - 22 * size),
                (x + 1 + 15 * size, base - 6 * size),
                (x + 1 + 6 * size, base),
                (x + 1 - 6 * size, base),
            ],
            color,
            0,
        )
    for side in (-1, 1):
        tall = 2.6 if pose.angry else 3.8
        pen.oval(x + 3 + side * 5.6, y + 4, 2.3, tall, (70, 20, 34, 255), 0)
    pen.arc(x, y, 15, 14, 190, 250, 2.2, (255, 255, 255, 220))
    front = (50 + pose.hand_front[0], 60 + b + pose.hand_front[1] * 0.8)
    pen.limb((62, 60 + b), front, 6, suit)
    pen.oval(*front, 4.4, 4.4, trim)
    tool(pen, pose, *front)


def slime(pen: Pen, pose: Pose) -> None:
    b, goo, dark = pose.bob * 1.6, (150, 222, 120, 255), (104, 178, 92, 255)
    w = 27 + b * 0.8 + abs(pose.leg_a) * 0.3
    pen.oval(50 + pose.leg_a * 0.4, 86, w + 5, 8, dark)
    back = (43 + pose.hand_back[0] * 1.25, 62 + b + pose.hand_back[1] * 0.7)
    pen.limb((30, 66 + b), back, 7, dark)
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
    """Hollow: an abandoned space suit with nothing but darkness inside."""
    b, suit, shadow = pose.bob * 1.6 - 3, (206, 208, 200, 255), (150, 154, 152, 255)
    void, glow = (14, 10, 26, 255), (150, 120, 255, 255)
    for x, swing in ((42, pose.leg_b), (58, pose.leg_a)):  # floats, feet dangle
        foot = (x + swing * 0.5 - 1, 90 + b * 0.5)
        pen.limb((x, 74 + b), foot, 8, shadow)
        pen.box(foot[0] + 2, foot[1] + 1, 6, 3.4, 2, (104, 108, 114, 255))
    back = (50 + pose.hand_back[0] * 0.95, 61 + b + pose.hand_back[1])
    pen.limb((37, 58 + b), back, 7, shadow)
    pen.oval(*back, 4.8, 4.8, (104, 108, 114, 255))
    cx = 50 + pose.lean * 0.4
    pen.box(cx - 13, 60 + b, 7, 15, 4, (122, 126, 132, 255))
    pen.box(cx, 64 + b, 15, 15, 7, suit)
    pen.poly([(cx + 3, 57 + b), (cx + 11, 60 + b), (cx + 7, 70 + b), (cx + 1, 66 + b)], void, 1)
    for x, y in ((5, 61), (8, 64), (4, 66)):  # stars inside the tear
        pen.oval(cx + x, y + b, 0.8, 0.8, (255, 255, 255, 255), 0)
    pen.box(cx - 7, 61 + b, 4, 3, 1, (206, 74, 66, 255), 0.8)
    x, y = 52 + pose.lean, 32 + b
    pen.oval(x, y, 23, 22, suit)
    pen.oval(x + 3, y + 1, 18, 17, (112, 116, 124, 255), 1)
    pen.oval(x + 3, y + 1, 16, 15, void, 0)
    for sx, sy, r in ((-8, -7, 0.9), (12, -5, 0.8), (-6, 9, 0.7), (10, 9, 1), (2, -11, 0.7)):
        pen.oval(x + 3 + sx, y + 1 + sy, r, r, (226, 222, 255, 255), 0)
    for side in (-1, 1):
        wide = 3.4 if pose.angry else 2.6
        pen.oval(x + 4 + side * 6, y + 1, wide + 1, wide * 0.9 + 1, (72, 50, 140, 255), 0)
        pen.oval(x + 4 + side * 6, y + 1, wide * 0.8, wide * 0.7, glow, 0)
    pen.draw.line(  # cracked visor
        [((x + a) * pen.k, (y + c) * pen.k) for a, c in ((15, -10), (10, -5), (13, -1), (7, 5))],
        fill=(190, 200, 224, 255),
        width=int(1.1 * pen.k),
    )
    front = (51 + pose.hand_front[0] * 0.95, 61 + b + pose.hand_front[1])
    pen.limb((63, 58 + b), front, 7, suit)
    pen.oval(*front, 4.8, 4.8, (104, 108, 114, 255))
    tool(pen, pose, *front)


def clerk(pen: Pen, pose: Pose) -> None:
    """Paragrafian: a hooded probate officer with a very final stamp."""
    b, robe, fold = pose.bob, (62, 56, 78, 255), (84, 76, 104, 255)
    bone, red = (226, 220, 200, 255), (196, 48, 48, 255)
    sway = pose.leg_a * 0.4
    back = (50 + pose.hand_back[0] * 1.25, 58 + b + pose.hand_back[1])
    pen.limb((34, 56 + b), back, 8, robe)
    pen.oval(*back, 4, 4, bone)
    cx = 50 + pose.lean * 0.4
    pen.poly(
        [
            (cx - 13, 46 + b),
            (cx + 13, 46 + b),
            (cx + 20, 70 + b),
            (cx + 24 + sway, 94),
            (cx + 12 + sway, 91),
            (cx + 3 + sway, 95),
            (cx - 8 + sway, 91),
            (cx - 23 + sway, 94),
            (cx - 19, 70 + b),
        ],
        robe,
    )
    pen.poly(
        [(cx - 8, 60 + b), (cx - 4, 60 + b), (cx - 8 + sway, 90), (cx - 15 + sway, 91)], fold, 0
    )
    pen.poly([(cx - 4, 50 + b), (cx + 6, 50 + b), (cx + 9, 74 + b), (cx + 1, 78 + b)], bone, 0.8)
    for i in range(4):
        pen.box(cx + 2 + i * 0.8, 57 + b + i * 4.4, 3, 0.7, 0.3, (110, 104, 100, 255), 0)
    x, y = 51 + pose.lean, 32 + b
    pen.poly(
        [
            (x - 21, y + 17),
            (x - 23, y - 2),
            (x - 14, y - 19),
            (x + 1, y - 27),
            (x + 15, y - 18),
            (x + 22, y),
            (x + 19, y + 17),
        ],
        robe,
    )
    pen.oval(x + 2, y + 2, 15.4, 16, (22, 16, 30, 255), 1)
    pen.oval(x + 3, y + 3, 11.6, 12.4, bone, 0)
    for side in (-1, 1):
        pen.oval(x + 4 + side * 5.2, y + 1, 4, 4.4, (30, 20, 34, 255), 0)
        pen.oval(x + 4.8 + side * 5.2, y + 1.2, 1.7, 1.7, (255, 84, 72, 255), 0)
        pen.arc(x + 4 + side * 5.4, y + 1, 5.6, 5.6, 0, 360, 1.2, (214, 176, 86, 255))
    pen.poly([(x + 3, y + 6), (x + 5, y + 6), (x + 4, y + 9)], (30, 20, 34, 255), 0)
    for i in range(4):
        pen.box(x - 0.6 + i * 3.1, y + 12, 0.5, 1.7, 0.1, (90, 78, 74, 255), 0)
    front = (53 + pose.hand_front[0] * 1.1, 58 + b + pose.hand_front[1])
    pen.limb((66, 56 + b), front, 8, robe)
    pen.oval(*front, 4, 4, bone)
    if pose.name == "work":
        tool(pen, pose, *front)
    else:  # the final stamp
        pen.box(front[0], front[1] - 5, 2.6, 5, 1, (120, 74, 46, 255), 1.2)
        pen.box(front[0], front[1] + 3, 7, 3.4, 1, red, 1.2)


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
        joint, grip = (110, 116, 130, 255), (70, 76, 90, 255)
        back = (48 + pose.hand_back[0] * 1.2, 58 + b + pose.hand_back[1])
        pen.limb((30, 60 + b), back, 5, joint)
        pen.oval(*back, 4.2, 4.2, grip)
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
        pen.limb((70, 60 + b), front, 5, joint)
        pen.oval(*front, 4.2, 4.2, grip)
        tool(pen, pose, *front)

    return paint


FIGURES: dict[str, Callable[[Pen, Pose], None]] = {
    "human": human((64, 122, 196, 255), (246, 200, 164, 255), (112, 70, 44, 255), "moustache"),
    "human_2": human((70, 156, 116, 255), (250, 214, 184, 255), (228, 176, 74, 255), "bob"),
    "human_3": human((196, 92, 78, 255), (150, 100, 70, 255), (40, 32, 34, 255), "curls"),
    "human_4": human((132, 100, 178, 255), (240, 196, 158, 255), (150, 150, 162, 255), "bald"),
    "human_5": human((214, 148, 60, 255), (206, 152, 112, 255), (52, 40, 40, 255), "bun"),
    "human_6": human((72, 92, 112, 255), (248, 206, 172, 255), (196, 88, 44, 255), "glasses"),
    "human_7": human((92, 84, 176, 255), (244, 196, 160, 255), (150, 52, 40, 255), "long"),
    "human_8": human((88, 120, 84, 255), (126, 84, 60, 255), (36, 28, 30, 255), "beard"),
    "human_9": human((60, 148, 160, 255), (232, 184, 142, 255), (74, 48, 40, 255), "ponytail"),
    "human_10": human((164, 74, 70, 255), (224, 172, 130, 255), (34, 30, 38, 255), "quiff"),
    "human_11": human((188, 96, 140, 255), (246, 212, 188, 255), (198, 200, 210, 255), "pixie"),
    "human_12": human((110, 112, 120, 255), (236, 190, 154, 255), (188, 150, 84, 255), "plain"),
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
