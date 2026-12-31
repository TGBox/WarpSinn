"""Draws white, tintable interface icons plus weapon and drone sprites.

Usage: uv run --with numpy --with scipy --with pillow python -m scripts.art.icons
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw

from scripts.art.crew import INK, Pen, shade

OUT = Path(__file__).resolve().parents[2] / "assets/sprites"
SIZE = 64
W = (255, 255, 255, 255)
CLEAR = (0, 0, 0, 0)


class Glyph:
    """Monochrome drawing on a 100x100 grid."""

    def __init__(self) -> None:
        self.image = Image.new("RGBA", (800, 800))
        self.draw = ImageDraw.Draw(self.image)

    def line(self, *points: tuple[float, float], width: float = 9, fill: tuple = W) -> None:
        pts = [(x * 8, y * 8) for x, y in points]
        self.draw.line(pts, fill=fill, width=int(width * 8), joint="curve")
        for x, y in (pts[0], pts[-1]):
            r = width * 4
            self.draw.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def poly(self, *points: tuple[float, float], fill: tuple = W) -> None:
        self.draw.polygon([(x * 8, y * 8) for x, y in points], fill=fill)

    def oval(self, x: float, y: float, rx: float, ry: float | None = None, fill: tuple = W) -> None:
        ry = rx if ry is None else ry
        self.draw.ellipse([(x - rx) * 8, (y - ry) * 8, (x + rx) * 8, (y + ry) * 8], fill=fill)

    def ring(
        self, x: float, y: float, r: float, width: float = 9, start: float = 0, end: float = 360
    ) -> None:
        self.draw.arc(
            [(x - r) * 8, (y - r) * 8, (x + r) * 8, (y + r) * 8],
            start,
            end,
            fill=W,
            width=int(width * 8),
        )

    def box(
        self, x0: float, y0: float, x1: float, y1: float, r: float = 0, fill: tuple = W
    ) -> None:
        self.draw.rounded_rectangle([x0 * 8, y0 * 8, x1 * 8, y1 * 8], r * 8, fill=fill)


def star(
    g: Glyph, x: float, y: float, outer: float, inner: float, count: int, fill: tuple = W
) -> None:
    points = []
    for i in range(count * 2):
        r = outer if i % 2 == 0 else inner
        a = math.pi * i / count - math.pi / 2
        points.append((x + math.cos(a) * r, y + math.sin(a) * r))
    g.poly(*points, fill=fill)


def shields(g: Glyph) -> None:
    g.poly((50, 8), (86, 22), (82, 60), (50, 93), (18, 60), (14, 22))
    g.poly((50, 21), (74, 31), (71, 57), (50, 78), fill=CLEAR)


def engines(g: Glyph) -> None:
    g.box(44, 26, 88, 74, 12)
    g.poly((40, 32), (40, 68), (24, 76), (24, 24))
    g.line((16, 36), (6, 36), width=7)
    g.line((16, 50), (2, 50), width=7)
    g.line((16, 64), (6, 64), width=7)


def oxygen(g: Glyph) -> None:
    g.ring(36, 44, 26, 10)
    g.ring(70, 66, 17, 8)
    g.oval(72, 26, 8)


def weapons(g: Glyph) -> None:
    g.ring(50, 50, 32, 8)
    for a, b in (
        ((50, 4), (50, 32)),
        ((50, 68), (50, 96)),
        ((4, 50), (32, 50)),
        ((68, 50), (96, 50)),
    ):
        g.line(a, b, width=8)
    g.oval(50, 50, 7)


def drones(g: Glyph) -> None:
    g.box(32, 38, 68, 66, 10)
    g.oval(50, 52, 8, fill=CLEAR)
    for x in (18, 82):
        g.line((x, 26), (50, 50), width=7)
        g.box(x - 17, 18, x + 17, 26, 4)
    g.line((38, 66), (30, 84), width=6)
    g.line((62, 66), (70, 84), width=6)


def medbay(g: Glyph) -> None:
    g.box(37, 10, 63, 90, 5)
    g.box(10, 37, 90, 63, 5)


def teleporter(g: Glyph) -> None:
    g.draw.ellipse([80, 600, 720, 760], outline=W, width=56)
    for x, y in ((28, 62), (50, 70), (72, 62)):
        g.line((x, y), (x, y - 42), width=8)
        g.poly((x - 13, y - 38), (x + 13, y - 38), (x, y - 56))


def cloaking(g: Glyph) -> None:
    g.draw.ellipse([32, 200, 768, 600], outline=W, width=64)
    g.oval(50, 50, 13)
    g.line((16, 88), (84, 12), width=20, fill=CLEAR)
    g.line((16, 88), (84, 12), width=8)


def hacking(g: Glyph) -> None:
    g.box(6, 14, 94, 76, 8)
    g.box(14, 22, 86, 68, 3, fill=CLEAR)
    g.line((26, 34), (40, 45), (26, 56), width=7)
    g.line((48, 58), (68, 58), width=7)
    g.box(30, 82, 70, 91, 4)


def mind(g: Glyph) -> None:
    g.oval(36, 72, 14, 11)
    g.oval(76, 62, 14, 11)
    g.line((46, 70), (46, 20), width=8)
    g.line((86, 60), (86, 10), width=8)
    g.poly((42, 16), (90, 6), (90, 22), (42, 32))


def pilot(g: Glyph) -> None:
    g.ring(50, 50, 42, 11)
    g.oval(50, 50, 12)
    g.line((50, 50), (14, 44), width=9)
    g.line((50, 50), (86, 44), width=9)
    g.line((50, 50), (50, 88), width=9)


def sensors(g: Glyph) -> None:
    g.poly((14, 34), (62, 82), (46, 90), (22, 76), (8, 54))
    g.line((40, 56), (60, 36), width=7)
    g.oval(63, 33, 8)
    g.ring(60, 36, 24, 7, 270, 360)
    g.ring(60, 36, 38, 7, 270, 360)


def doors(g: Glyph) -> None:
    g.box(14, 8, 86, 92, 6)
    g.box(24, 18, 47, 92, 0, fill=CLEAR)
    g.box(53, 18, 76, 92, 0, fill=CLEAR)
    g.poly((44, 55), (30, 45), (30, 65))
    g.poly((56, 55), (70, 45), (70, 65))


def battery(g: Glyph) -> None:
    g.box(10, 26, 82, 78, 8)
    g.box(84, 42, 94, 62, 3)
    g.poly((52, 30), (30, 56), (44, 56), (38, 74), (62, 48), (48, 48), fill=CLEAR)


def scrap(g: Glyph) -> None:
    points = []
    for i in range(32):
        r = 44 if i % 4 in (1, 2) else 33
        a = i / 32 * math.tau
        points.append((50 + math.cos(a) * r, 50 + math.sin(a) * r))
    g.poly(*points)
    g.oval(50, 50, 15, fill=CLEAR)


def fuel(g: Glyph) -> None:
    g.box(16, 42, 70, 82, 14)
    g.box(16, 42, 70, 56, 0)
    g.ring(72, 58, 15, 8)
    g.box(8, 87, 80, 94, 3)
    for x in (30, 45, 60):
        g.line((x, 34), (x + 5, 25), (x - 3, 17), (x + 2, 8), width=5)


def missiles(g: Glyph) -> None:
    g.poly((92, 8), (84, 40), (46, 78), (22, 54), (60, 16))
    g.poly((26, 46), (6, 52), (20, 62))
    g.poly((54, 74), (48, 94), (38, 80))
    g.line((22, 78), (8, 92), width=8)
    g.oval(67, 33, 8, fill=CLEAR)


def drone_parts(g: Glyph) -> None:
    g.line((24, 24), (76, 76), width=15)
    g.oval(22, 22, 18)
    g.poly((22, 22), (2, 10), (10, 2), fill=CLEAR)
    g.oval(78, 78, 18)
    g.poly((78, 78), (98, 90), (90, 98), fill=CLEAR)


def hull(g: Glyph) -> None:
    g.poly(
        (94, 50),
        (62, 28),
        (20, 24),
        (8, 6),
        (4, 42),
        (16, 50),
        (4, 58),
        (8, 94),
        (20, 76),
        (62, 72),
    )
    g.oval(62, 50, 9, fill=CLEAR)


def evasion(g: Glyph) -> None:
    g.line((8, 74), (34, 74), (50, 28), (78, 28), width=11)
    g.poly((72, 8), (98, 28), (72, 48))


def crew_icon(g: Glyph) -> None:
    g.oval(50, 28, 20)
    g.box(18, 54, 82, 110, 26)


def fire(g: Glyph) -> None:
    g.poly((50, 4), (72, 30), (84, 58), (74, 84), (50, 96), (26, 84), (16, 60), (26, 38), (36, 48))
    g.poly((52, 48), (64, 68), (58, 86), (42, 86), (36, 70), fill=CLEAR)


def breach(g: Glyph) -> None:
    star(g, 50, 50, 46, 22, 9)
    star(g, 50, 50, 24, 12, 7, fill=CLEAR)


def shop(g: Glyph) -> None:
    g.line((6, 14), (22, 14), (34, 62), (80, 62), width=8)
    g.poly((26, 24), (94, 24), (82, 54), (33, 54))
    g.oval(40, 80, 9)
    g.oval(74, 80, 9)


def lock(g: Glyph) -> None:
    g.ring(50, 36, 24, 10, 180, 360)
    g.line((31, 36), (31, 50), width=10)
    g.line((69, 36), (69, 50), width=10)
    g.box(16, 46, 84, 92, 9)
    g.oval(50, 66, 8, fill=CLEAR)


def quest(g: Glyph) -> None:
    star(g, 50, 52, 48, 21, 5)


def skull(g: Glyph) -> None:
    g.oval(50, 42, 38, 34)
    g.box(32, 60, 68, 90, 6)
    for x in (35, 65):
        g.oval(x, 44, 10, fill=CLEAR)
    for x in (43, 57):
        g.box(x - 2, 74, x + 2, 92, fill=CLEAR)


def wrench(g: Glyph) -> None:
    g.line((22, 80), (66, 34), width=16)
    g.oval(70, 28, 22)
    g.poly((70, 28), (74, 0), (100, 26), fill=CLEAR)


def fist(g: Glyph) -> None:
    g.box(18, 34, 82, 76, 14)
    for x in (22, 38, 54, 70):
        g.box(x - 3, 20, x + 11, 50, 6)
    g.box(30, 72, 70, 94, 4)


def jump(g: Glyph) -> None:
    for x in (6, 34, 62):
        g.poly((x, 16), (x + 14, 16), (x + 36, 50), (x + 14, 84), (x, 84), (x + 20, 50))


ICONS = {
    "shields": shields,
    "engines": engines,
    "oxygen": oxygen,
    "weapons": weapons,
    "drones": drones,
    "medbay": medbay,
    "teleporter": teleporter,
    "cloaking": cloaking,
    "hacking": hacking,
    "mind": mind,
    "pilot": pilot,
    "sensors": sensors,
    "doors": doors,
    "battery": battery,
    "scrap": scrap,
    "fuel": fuel,
    "missiles": missiles,
    "drone_parts": drone_parts,
    "hull": hull,
    "evasion": evasion,
    "crew": crew_icon,
    "fire": fire,
    "breach": breach,
    "shop": shop,
    "lock": lock,
    "quest": quest,
    "skull": skull,
    "repair": wrench,
    "combat": fist,
    "jump": jump,
    "artillery": weapons,
}


def gun(kind: str) -> Image.Image:
    """Weapon barrels pointing right, drawn on a wide strip."""
    pen = Pen()
    steel, dark = (150, 160, 176, 255), (86, 94, 110, 255)
    pen.box(26, 50, 20, 15, 6, dark)
    if kind == "laser":
        pen.box(58, 43, 32, 4.6, 2, steel)
        pen.box(58, 57, 32, 4.6, 2, steel)
        pen.box(88, 43, 4, 6, 1, (255, 92, 92, 255))
        pen.box(88, 57, 4, 6, 1, (255, 92, 92, 255))
        pen.box(26, 50, 9, 6, 2, (255, 92, 92, 255), 1)
    elif kind == "ion":
        pen.box(56, 50, 28, 6, 3, steel)
        for x in (48, 60, 72):
            pen.box(x, 50, 3, 12, 2, (92, 206, 255, 255))
        pen.oval(88, 50, 8, 8, (170, 235, 255, 255))
    elif kind == "beam":
        pen.poly([(40, 40), (74, 44), (74, 56), (40, 60)], steel)
        pen.box(78, 50, 6, 12, 2, dark)
        pen.oval(87, 50, 7, 9, (255, 220, 110, 255))
    elif kind == "missile":
        pen.box(58, 50, 26, 14, 3, dark)
        pen.box(60, 50, 24, 7, 3, (226, 230, 236, 255))
        pen.poly([(84, 43), (97, 50), (84, 57)], (255, 130, 60, 255))
    elif kind == "bomb":
        pen.box(52, 50, 16, 9, 2, steel)
        pen.oval(78, 50, 15, 15, (70, 74, 92, 255))
        pen.oval(73, 44, 4, 3, (200, 206, 220, 255), 0)
        pen.box(26, 50, 9, 6, 2, (255, 230, 100, 255), 1)
    else:
        pen.poly([(40, 44), (90, 34), (90, 66), (40, 56)], steel)
        for y in (40, 50, 60):
            pen.oval(90, y, 4, 4, (190, 130, 255, 255), 1)
    image = shade(pen.image)
    return image.crop((0, 140, 512, 372)).resize((106, 48), Image.LANCZOS)


def drone_sprite(kind: str) -> Image.Image:
    pen = Pen()
    colors = {
        "combat": (240, 190, 60, 255),
        "beam": (150, 226, 110, 255),
        "ion": (100, 200, 250, 255),
        "defense": (120, 130, 220, 255),
        "hull": (226, 200, 170, 255),
        "shield": (120, 220, 230, 255),
        "probe": (230, 90, 150, 255),
    }
    color = colors[kind]
    if kind == "probe":
        for a in range(4):
            x, y = 50 + math.cos(a * 1.57 + 0.8) * 36, 50 + math.sin(a * 1.57 + 0.8) * 36
            pen.limb((50, 50), (x, y), 5, (110, 118, 134, 255))
        pen.oval(50, 50, 22, 22, color)
        pen.oval(56, 48, 8, 8, (30, 26, 40, 255))
        pen.oval(58, 45, 3, 3, W, 0)
        return shade(pen.image).resize((44, 44), Image.LANCZOS)
    for side in (-1, 1):
        pen.poly(
            [
                (40, 50 + side * 12),
                (28, 50 + side * 42),
                (52, 50 + side * 38),
                (62, 50 + side * 12),
            ],
            (206, 226, 240, 255),
        )
    pen.oval(50, 50, 30, 18, color)
    if kind == "combat":
        for x in (34, 46):
            pen.box(x, 50, 3.4, 15, 1, INK, 0)
    if kind == "defense":
        pen.box(62, 38, 12, 3, 1, INK, 0)
        pen.box(62, 62, 12, 3, 1, INK, 0)
    if kind == "hull":
        pen.box(40, 50, 8, 8, 2, (190, 90, 60, 255))
    pen.limb((78, 50), (94, 50), 5, (110, 118, 134, 255))
    for y in (43, 57):
        pen.oval(68, y, 6, 6, (255, 255, 252, 255), 1.2)
        pen.oval(70, y, 3, 3, (26, 20, 30, 255), 0)
    return shade(pen.image).resize((44, 44), Image.LANCZOS)


def main() -> None:
    for folder in ("icons", "weapons", "drones"):
        (OUT / folder).mkdir(parents=True, exist_ok=True)
    for name, paint in ICONS.items():
        glyph = Glyph()
        paint(glyph)
        glyph.image.resize((SIZE, SIZE), Image.LANCZOS).save(
            OUT / f"icons/{name}.png", optimize=True
        )
    for kind in ("laser", "ion", "beam", "missile", "bomb", "flak"):
        gun(kind).save(OUT / f"weapons/{kind}.png", optimize=True)
    for kind in ("combat", "beam", "ion", "defense", "hull", "shield", "probe"):
        drone_sprite(kind).save(OUT / f"drones/{kind}.png", optimize=True)


if __name__ == "__main__":
    main()
