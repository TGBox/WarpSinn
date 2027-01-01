"""Renders ship hulls from the floor plans.

Usage: uv run --with numpy --with scipy --with pillow python -m scripts.art.ships [ship ids]
"""

from __future__ import annotations

import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

from src.core.layout import Layout
from src.data.ships import BOSS, ENEMIES, GUARDS, PLAYER_SHIPS, SLAVER

CELL = 56  # final pixels per cell
SS = 2  # supersampling
MARGIN = 3  # cells around the floor plan
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/sprites/ships"

Color = tuple[int, int, int]
# base, second tone, accent, bevel radius in cells, gloss
STYLES: dict[str, tuple[Color, Color, Color, float, float]] = {
    "feierabend": ((190, 194, 202), (146, 156, 172), (255, 138, 48), 0.8, 0.5),
    "toast": ((166, 174, 186), (122, 132, 146), (214, 128, 70), 0.55, 1.0),
    "crab": ((206, 66, 52), (150, 38, 40), (255, 176, 96), 0.75, 0.7),
    "dumpling": ((122, 114, 126), (96, 88, 102), (104, 140, 76), 1.3, 0.35),
    "lumen": ((104, 176, 122), (60, 118, 92), (255, 226, 110), 0.9, 0.7),
    "slime": ((158, 92, 206), (106, 56, 160), (128, 244, 168), 1.2, 1.1),
    "vacuum": ((66, 126, 140), (40, 78, 92), (255, 92, 92), 0.75, 0.8),
    "clerk": ((112, 104, 128), (82, 74, 98), (188, 52, 48), 0.45, 0.25),
    "stealth": ((58, 66, 84), (38, 44, 60), (84, 200, 255), 0.6, 0.6),
    "zob": ((122, 136, 158), (84, 96, 118), (244, 200, 60), 0.5, 0.4),
    "pirate": ((142, 104, 76), (100, 70, 54), (222, 70, 60), 0.6, 0.35),
    "slaver": ((96, 84, 92), (66, 56, 66), (196, 150, 60), 0.55, 0.35),
    "auto": ((92, 96, 112), (58, 60, 74), (255, 70, 70), 0.45, 0.8),
    "boss": ((104, 112, 134), (66, 72, 92), (226, 58, 66), 0.6, 0.5),
}


class Canvas:
    """Draws shapes given in cell units onto a boolean mask."""

    def __init__(self, width: int, height: int) -> None:
        self.w, self.h = width, height
        self.scale = CELL * SS
        self.size = ((width + 2 * MARGIN) * self.scale, (height + 2 * MARGIN) * self.scale)

    def px(self, points: list[tuple[float, float]]) -> list[tuple[float, float]]:
        return [((x + MARGIN) * self.scale, (y + MARGIN) * self.scale) for x, y in points]

    def shapes(self, items: list[tuple]) -> np.ndarray:
        image = Image.new("L", self.size, 0)
        draw = ImageDraw.Draw(image)
        for kind, data, value in items:
            pts = self.px(data)
            if kind == "poly":
                draw.polygon(pts, fill=value)
            elif kind == "oval":
                draw.ellipse([pts[0], pts[1]], fill=value)
            else:
                draw.rounded_rectangle([pts[0], pts[1]], self.scale * 0.25, fill=value)
        return np.asarray(image) > 0


def mirrored(points: list[tuple[float, float]], height: float) -> list[tuple[float, float]]:
    return [(x, height - y) for x, y in points]


def extras(style: str, w: float, h: float, rng: np.random.Generator) -> list[tuple]:
    """Style specific silhouettes in cell units."""
    c = h / 2
    items: list[tuple] = []

    def both(points: list[tuple[float, float]]) -> None:
        items.append(("poly", points, 255))
        items.append(("poly", mirrored(points, h), 255))

    def pods(y: float, length: float = 2.2) -> None:
        for yy in (y, h - y):
            items.append(("rect", [(-1.3, yy - 0.45), (length, yy + 0.45)], 255))

    if style == "feierabend":
        both([(w * 0.15, 0.6), (w * 0.05, -1.7), (w * 0.22, -1.7), (w * 0.55, 0.4)])
        items.append(
            (
                "poly",
                [(w - 1.6, c - 1.7), (w + 1.7, c - 0.35), (w + 1.7, c + 0.35), (w - 1.6, c + 1.7)],
                255,
            )
        )
        pods(1.2, 3)
    elif style == "toast":
        items.append(("rect", [(-0.7, -0.6), (w - 1.2, h + 0.6)], 255))
        items.append(("rect", [(w - 2, c - 1.6), (w + 0.9, c + 1.6)], 255))
        pods(0.9, 1)
    elif style == "crab":
        both(
            [
                (w * 0.45, 1.0),
                (w * 0.6, -1.5),
                (w * 0.86, -2.2),
                (w + 1.9, -1.2),
                (w + 2.2, 0.2),
                (w + 0.7, -0.7),
                (w + 1.6, 0.9),
                (w + 0.2, 1.1),
                (w * 0.8, 0.2),
                (w * 0.62, 1.4),
            ]
        )
        both([(w * 0.12, 1), (-0.8, -1.4), (-1.6, -1.6), (-0.4, 0.8), (w * 0.05, 2)])
        both([(w * 0.3, 1), (w * 0.2, -1.5), (w * 0.14, -1.9), (w * 0.17, 1)])
        items.append(("oval", [(-0.9, c - h * 0.42), (w + 0.6, c + h * 0.42)], 255))
    elif style == "dumpling":
        items.append(("oval", [(-1.2, -1.0), (w + 0.5, h + 1.0)], 255))
        for _ in range(9):
            a = rng.uniform(0, 6.28)
            r = rng.uniform(0.7, 1.3)
            x, y = w / 2 + np.cos(a) * w * 0.48, c + np.sin(a) * h * 0.5
            items.append(("oval", [(x - r, y - r), (x + r, y + r)], 255))
    elif style == "lumen":
        items.append(("oval", [(-1.1, c - h * 0.38), (w + 1.5, c + h * 0.38)], 255))
        both([(0, 1.6), (w * 0.25, -1.9), (w * 0.34, -1.9), (w * 0.5, 1.2)])
        both([(w * 0.55, 1.2), (w * 0.8, -0.9), (w * 0.86, -0.7), (w * 0.8, 1.6)])
        for x in (0.28, 0.8):
            for y in (-1.7, h + 1.7):
                items.append(("oval", [(w * x - 0.55, y - 0.55), (w * x + 0.55, y + 0.55)], 255))
    elif style == "slime":
        for _ in range(16):
            a = rng.uniform(0, 6.28)
            r = rng.uniform(0.7, 1.5)
            x, y = w / 2 + np.cos(a) * w * 0.47, c + np.sin(a) * h * 0.46
            items.append(("oval", [(x - r, y - r), (x + r, y + r)], 255))
        for x in (0.2, 0.42, 0.65):
            items.append(
                ("rect", [(w * x - 0.28, h - 1), (w * x + 0.28, h + rng.uniform(1.0, 2.1))], 255)
            )
    elif style == "vacuum":
        items.append(("rect", [(-1.0, c - h * 0.36), (w - 1, c + h * 0.36)], 255))
        items.append(
            (
                "poly",
                [
                    (w - 1.6, c - 0.9),
                    (w + 0.6, c - 0.9),
                    (w + 2.1, c - 2.3),
                    (w + 2.5, c - 2.3),
                    (w + 2.5, c + 2.3),
                    (w + 2.1, c + 2.3),
                    (w + 0.6, c + 0.9),
                    (w - 1.6, c + 0.9),
                ],
                255,
            )
        )
        items.append(("oval", [(-1.9, c - 1.9), (1.9, c + 1.9)], 255))
        pods(1.0, 2)
    elif style == "clerk":
        for i in range(4):
            x = w * (0.02 + 0.22 * i)
            items.append(("rect", [(x, -1.1 + 0.2 * i), (x + w * 0.17, 1)], 255))
            items.append(("rect", [(x, h - 1), (x + w * 0.17, h + 1.1 - 0.2 * i)], 255))
        items.append(("rect", [(-0.8, -0.35), (w - 1.6, h + 0.35)], 255))
        items.append(("rect", [(w - 2, c - 1.4), (w + 0.8, c + 1.4)], 255))
    elif style == "stealth":
        items.append(
            (
                "poly",
                [
                    (-1.4, -1.6),
                    (w * 0.45, -0.5),
                    (w + 2.4, c - 0.1),
                    (w + 2.4, c + 0.1),
                    (w * 0.45, h + 0.5),
                    (-1.4, h + 1.6),
                    (0.3, c),
                ],
                255,
            )
        )
    elif style in ("zob", "boss"):
        out = 1.0 if style == "zob" else 1.6
        items.append(
            (
                "poly",
                [
                    (-0.8, 0.4),
                    (w * 0.7, -0.4),
                    (w + 0.9, c - 1.1),
                    (w + 0.9, c + 1.1),
                    (w * 0.7, h + 0.4),
                    (-0.8, h - 0.4),
                ],
                255,
            )
        )
        both([(w * 0.1, 0.5), (w * 0.1, -out), (w * 0.38, -out), (w * 0.5, 0.5)])
        pods(1.1, 2)
        if style == "boss":
            both([(w * 0.55, 0.5), (w * 0.6, -2.0), (w * 0.72, -2.0), (w * 0.86, 0.8)])
            items.append(("rect", [(w - 1, c - 0.5), (w + 2.2, c + 0.5)], 255))
    elif style in ("pirate", "slaver"):
        both([(w * 0.5, 0.8), (w * 0.35, -1.6), (w * 0.62, -1.2), (w * 0.8, 0.6)])
        items.append(
            (
                "poly",
                [
                    (w - 2, c - 1.2),
                    (w + 0.8, c - 0.9),
                    (w + 2.3, c - 0.15),
                    (w + 2.3, c + 0.1),
                    (w + 0.5, c + 1.3),
                    (w - 2, c + 1.4),
                ],
                255,
            )
        )
        items.append(("rect", [(-1.5, 0.3), (1.8, 1.3)], 255))
        items.append(("rect", [(-0.9, h - 1.6), (1.8, h - 0.5)], 255))
    elif style == "auto":
        items.append(
            (
                "poly",
                [
                    (-0.6, c - 1.4),
                    (w * 0.3, -0.8),
                    (w * 0.8, -0.8),
                    (w + 1.2, c),
                    (w * 0.8, h + 0.8),
                    (w * 0.3, h + 0.8),
                    (-0.6, c + 1.4),
                ],
                255,
            )
        )
        both([(w * 0.35, 0), (w * 0.2, -2.0), (w * 0.32, -2.0), (w * 0.6, 0)])
    return items


def fractal(
    shape: tuple[int, int], rng: np.random.Generator, base: int, octaves: int = 4
) -> np.ndarray:
    total = np.zeros(shape, np.float32)
    weight, norm = 1.0, 0.0
    for i in range(octaves):
        cells = (max(2, shape[0] // base * 2**i), max(2, shape[1] // base * 2**i))
        noise = rng.random((cells[0] + 1, cells[1] + 1)).astype(np.float32)
        layer = Image.fromarray((noise * 255).astype(np.uint8)).resize(
            (shape[1], shape[0]), Image.BICUBIC
        )
        total += np.asarray(layer, np.float32) / 255 * weight
        norm += weight
        weight *= 0.5
    return total / norm


def panel_lines(
    shape: tuple[int, int], rng: np.random.Generator, size: int
) -> tuple[np.ndarray, np.ndarray]:
    """Random rectangular plating: returns line mask and a tone per plate."""
    image = Image.new("L", (shape[1], shape[0]), 128)
    lines = Image.new("L", (shape[1], shape[0]), 0)
    tone, line = ImageDraw.Draw(image), ImageDraw.Draw(lines)

    def split(x0: int, y0: int, x1: int, y1: int, depth: int) -> None:
        w, h = x1 - x0, y1 - y0
        if depth == 0 or (w < size * 1.4 and h < size * 1.4) or (depth < 4 and rng.random() < 0.12):
            tone.rectangle([x0, y0, x1, y1], fill=int(rng.integers(104, 152)))
            line.rectangle([x0, y0, x1, y1], outline=255, width=2)
            return
        if w > h:
            cut = x0 + int(w * rng.uniform(0.35, 0.65))
            split(x0, y0, cut, y1, depth - 1)
            split(cut, y0, x1, y1, depth - 1)
        else:
            cut = y0 + int(h * rng.uniform(0.35, 0.65))
            split(x0, y0, x1, cut, depth - 1)
            split(x0, cut, x1, y1, depth - 1)

    split(0, 0, shape[1], shape[0], 11)
    return np.asarray(lines, np.float32) / 255, (np.asarray(image, np.float32) - 128) / 128


def render(ship_id: str, style: str, plan: tuple[str, ...]) -> Image.Image:
    seed = zlib.crc32(ship_id.encode())
    rng = np.random.default_rng(seed)
    layout = Layout(plan, {})
    canvas = Canvas(layout.width, layout.height)
    w, h = layout.width, layout.height
    unit = canvas.scale
    rooms = canvas.shapes(
        [
            ("poly", [(r.x, r.y), (r.x + r.w, r.y), (r.x + r.w, r.y + r.h), (r.x, r.y + r.h)], 255)
            for r in layout.rooms
        ]
    )
    addons = canvas.shapes(extras(style, w, h, rng))
    base_color, second, accent, bevel, gloss = STYLES[style]

    # Rooms get a padding, gaps are closed, then the silhouette is smoothed.
    near_rooms = ndi.distance_transform_edt(~rooms) < unit * 0.42
    solid = near_rooms | addons
    small = np.asarray(Image.fromarray(solid).resize((solid.shape[1] // 4, solid.shape[0] // 4)))
    closed = ndi.distance_transform_edt(~small) < unit * 0.8 / 4
    closed = ndi.distance_transform_edt(closed) > unit * 0.8 / 4
    closed = np.asarray(Image.fromarray(closed).resize((solid.shape[1], solid.shape[0])))
    solid = solid | closed
    smooth = {"slime": 0.3, "dumpling": 0.25, "lumen": 0.16, "crab": 0.13, "vacuum": 0.1}.get(
        style, 0.06
    )
    soft = ndi.gaussian_filter(solid.astype(np.float32), unit * smooth)
    solid = soft > 0.5

    # Height field from the distance to the edge gives rounded armour.
    edge = ndi.distance_transform_edt(solid) / unit
    t = np.clip(edge / bevel, 0, 1)
    height = np.sqrt(1 - (1 - t) ** 2) * bevel
    shape = solid.shape
    organic = style in ("slime", "dumpling")
    lines, tones = panel_lines(shape, rng, int(unit * (0.75 if style != "clerk" else 1.1)))
    noise = fractal(shape, rng, int(unit * 3))
    fine = fractal(shape, rng, int(unit * 0.5), 3)
    if organic:
        height += (noise - 0.5) * 0.55 + (fine - 0.5) * (0.1 if style == "dumpling" else 0.03)
    else:
        height += tones * 0.012
    height = ndi.gaussian_filter(height, 1.6)
    gy, gx = np.gradient(height * unit)
    normal_z = 1 / np.sqrt(gx**2 + gy**2 + 1)
    nx, ny = -gx * normal_z, -gy * normal_z
    light = np.array([-0.35, -0.62, 0.70])
    diffuse = np.clip(nx * light[0] + ny * light[1] + normal_z * light[2], 0, 1)
    half = np.array([-0.19, -0.34, 0.92])
    specular = np.clip(nx * half[0] + ny * half[1] + normal_z * half[2], 0, 1) ** 38

    color = np.empty((*shape, 3), np.float32)
    color[:] = base_color
    yy, xx = np.mgrid[0 : shape[0], 0 : shape[1]].astype(np.float32)
    cx, cy = xx / unit - MARGIN, yy / unit - MARGIN
    mid = h / 2

    def paint(mask: np.ndarray, tint: Color, strength: float = 1.0) -> None:
        m = (mask.astype(np.float32) * strength)[..., None]
        color[:] = color * (1 - m) + np.array(tint, np.float32) * m

    if style in ("pirate", "slaver"):  # patchwork plates
        paint((tones > 0.08), (120, 124, 118), 0.75)
        paint((tones < -0.12), (164, 84, 50), 0.7)
    elif style in ("zob", "boss", "auto", "stealth", "feierabend", "vacuum"):
        paint(tones > 0.06, second, 0.55)
    elif organic:
        paint(noise > 0.55, second, 0.5)
    else:
        paint(tones < -0.06, second, 0.5)
    # Accent stripes
    if style == "feierabend":
        paint(np.abs(np.abs(cy - mid) - (mid - 0.1)) < 0.17, accent, 0.95)
        paint(cx > w + 0.4, accent, 0.95)
        paint((cx < w * 0.3) & (np.abs(cy - mid) > mid + 0.9), accent, 0.95)
    elif style == "toast":
        for x in (0.2, 0.45, 0.7):
            paint(
                (np.abs(cx - w * x) < w * 0.09) & (np.abs(np.abs(cy - mid) - mid - 0.28) < 0.1),
                (40, 30, 28),
            )
        paint(np.abs(cx - (w - 1.3)) < 0.12, accent, 0.9)
        paint(cx < -0.35, accent, 0.8)
    elif style == "crab":
        paint((cx > w * 0.75) & (np.abs(cy - mid) > mid - 0.1), accent, 0.45)
        paint(np.sin(cx * 4.4) > 0.86, second, 0.6)
    elif style == "dumpling":
        paint(fine > 0.66, accent, 0.6)  # moss
        paint(fine < 0.33, (66, 60, 74), 0.5)
        paint(np.abs(noise - 0.5) < 0.012, (255, 128, 44), 0.95)  # glowing cracks
    elif style == "lumen":
        paint(np.abs(np.sin((cx + np.abs(cy - mid)) * 1.5)) > 0.965, accent, 0.95)
    elif style == "slime":
        paint(noise < 0.38, accent, 0.4)
    elif style == "vacuum":
        paint(np.abs(cx - 1.95) < 0.12, accent, 0.9)
        paint(cx > w + 2.0, accent, 0.9)
        paint((cx > w - 1) & (cx < w + 1.2) & (np.sin(cx * 24) > 0), (30, 40, 48), 0.6)
    elif style == "clerk":
        for i, tint in enumerate(((188, 52, 48), (62, 110, 160), (74, 138, 82), (214, 164, 54))):
            x = w * (0.02 + 0.22 * i)
            paint((cx > x) & (cx < x + w * 0.17) & (np.abs(cy - mid) > mid + 0.42), tint, 0.85)
    elif style == "stealth":
        paint(np.abs(edge - 0.24) < 0.022, accent, 0.9)
    elif style == "zob":
        hazard = np.sin((cx + cy) * 9) > 0
        band = np.abs(np.abs(cy - mid) - (mid + 0.05)) < 0.14
        paint(band & hazard, accent)
        paint(band & ~hazard, (32, 34, 40))
    elif style == "boss":
        paint(np.abs(np.abs(cy - mid) - (mid + 0.05)) < 0.16, accent, 0.95)
        paint(cx > w + 0.9, accent, 0.9)
    elif style == "auto":
        paint(np.abs(edge - 0.3) < 0.03, accent, 0.8)

    if not organic:
        color *= (1 + tones * 0.22)[..., None]
        color *= (1 - lines * 0.42)[..., None]
        highlight = np.roll(lines, (2, 2), (0, 1)) * (1 - lines)
        color += (highlight * 16)[..., None]
    color *= (0.90 + noise * 0.22)[..., None]
    # Grime near the stern and scratches
    color *= 1 - np.clip(1.4 - cx, 0, 2)[..., None] * 0.13
    ambient = 0.34
    shade = ambient + diffuse * 0.98
    lit = color * shade[..., None]
    tint = np.array([255, 250, 240], np.float32)
    lit += (specular * gloss * 95)[..., None] * tint / 255
    # Cool rim light from below for separation from space
    rim = np.clip(ny * 0.8 + nx * 0.2, 0, 1) ** 2 * np.clip(1 - edge / 0.3, 0, 1)
    lit += (rim * 70)[..., None] * np.array([0.5, 0.75, 1.0])
    # Soft shadow of the hull lip around the rooms
    around = ndi.distance_transform_edt(~rooms) / unit
    lit *= (0.45 + 0.55 * np.clip(around / 0.16, 0, 1))[..., None]

    alpha = np.clip((ndi.gaussian_filter(solid.astype(np.float32), 1.0) - 0.25) * 2, 0, 1)
    pixels = np.dstack([np.clip(lit, 0, 255), alpha * 255]).astype(np.uint8)
    image = Image.fromarray(pixels, "RGBA")
    decorate(image, canvas, style, ship_id, accent, solid & ~near_rooms, rng)
    return image.resize((image.width // SS, image.height // SS), Image.LANCZOS)


def decorate(
    image: Image.Image,
    canvas: Canvas,
    style: str,
    ship_id: str,
    accent: Color,
    free: np.ndarray,
    rng: np.random.Generator,
) -> None:
    """Adds windows, nozzles, greebles and lettering."""
    draw = ImageDraw.Draw(image, "RGBA")
    unit, w, h = canvas.scale, canvas.w, canvas.h
    text = {
        "zob": "ZOB",
        "boss": "SUMME 0",
        "feierabend": "FEIERABEND",
        "clerk": "R.I.P. § 1",
        "toast": "TEILE",
        "pirate": "HARR",
        "slaver": "WARE",
        "vacuum": "LEER",
        "auto": "KILL 04",
    }.get(style)
    if text:
        # Shrink the lettering until it fits completely on a free strip of the hull.
        roomy = ndi.distance_transform_edt(free) > unit * 0.12
        integral = np.pad(np.cumsum(np.cumsum(roomy.astype(np.int32), 0), 1), ((1, 0), (1, 0)))
        for size in (0.5, 0.42, 0.35, 0.29, 0.24):
            font = ImageFont.truetype(
                str(ROOT / "assets/fonts/ChakraPetch-Bold.ttf"), int(unit * size)
            )
            box = font.getbbox(text)
            tw, th = box[2] - box[0], box[3] - box[1]
            area = (
                integral[th:, tw:]
                - integral[:-th, tw:]
                - integral[th:, :-tw]
                + integral[:-th, :-tw]
            ) / (tw * th)
            y, x = np.unravel_index(int(np.argmax(area)), area.shape)
            if area[y, x] > 0.995:
                break
        if area[y, x] > 0.97:
            ink = (30, 32, 40, 190) if style not in ("boss", "auto") else (*accent, 220)
            label = Image.new("RGBA", (tw + 4, th + 4))
            ImageDraw.Draw(label).text((-box[0], -box[1]), text, font=font, fill=ink)
            if ship_id not in PLAYER_SHIPS:  # the game mirrors enemy ships
                label = label.transpose(Image.FLIP_LEFT_RIGHT)
            image.alpha_composite(label, (int(x), int(y)))
            free = free.copy()
            free[max(0, y - 8) : y + th + 8, max(0, x - 8) : x + tw + 8] = False
    inner = ndi.distance_transform_edt(free) / unit
    spots = np.argwhere(inner > 0.21)
    glow = {
        "lumen": (255, 240, 150),
        "slime": (150, 255, 180),
        "auto": (255, 90, 80),
        "stealth": (120, 220, 255),
        "crab": (255, 210, 140),
    }.get(style, (255, 226, 160))
    if len(spots):
        for _ in range(26 if style != "boss" else 60):
            y, x = spots[rng.integers(len(spots))]
            if style in ("slime", "dumpling", "lumen"):
                r = rng.uniform(0.05, 0.11) * unit
                draw.ellipse([x - r, y - r, x + r, y + r], fill=(*glow, 255))
                draw.ellipse(
                    [x - r * 0.6, y - r * 0.7, x - r * 0.1, y - r * 0.2], fill=(255, 255, 255, 230)
                )
            elif rng.random() < 0.6:
                ww, hh = 0.085 * unit, 0.05 * unit
                for i in range(int(rng.integers(1, 4))):
                    xx = x + i * ww * 2.4
                    draw.rounded_rectangle(
                        [xx - ww - 3, y - hh - 3, xx + ww + 3, y + hh + 3],
                        5,
                        fill=(20, 24, 32, 200),
                    )
                    draw.rounded_rectangle([xx - ww, y - hh, xx + ww, y + hh], 4, fill=(*glow, 235))
            else:
                ww, hh = rng.uniform(0.08, 0.2) * unit, rng.uniform(0.06, 0.13) * unit
                draw.rectangle([x - ww + 3, y - hh + 4, x + ww + 3, y + hh + 4], fill=(0, 0, 0, 90))
                draw.rectangle(
                    [x - ww, y - hh, x + ww, y + hh],
                    fill=(120, 126, 136, 255),
                    outline=(50, 54, 62, 255),
                    width=2,
                )
                for k in range(3):
                    gx = x - ww + (k + 0.7) * ww * 0.6
                    draw.line([gx, y - hh + 4, gx, y + hh - 4], fill=(60, 64, 72, 255), width=3)
    # Engine nozzles at the stern
    alpha = np.asarray(image)[..., 3]
    for y in nozzle_rows(w, h, style):
        row = int((y + MARGIN) * unit)
        filled = np.flatnonzero(alpha[row] > 128)
        if len(filled):
            x = filled[0]
            r = 0.34 * unit
            draw.rounded_rectangle(
                [x - 0.24 * unit, row - r, x + 0.22 * unit, row + r],
                8,
                fill=(44, 48, 58, 255),
                outline=(110, 118, 132, 255),
                width=3,
            )
            draw.rounded_rectangle(
                [x - 0.24 * unit, row - r * 0.68, x - 0.08 * unit, row + r * 0.68],
                5,
                fill=(120, 210, 255, 255),
            )
    if style == "crab":  # googly eyes on stalks
        for sy in (-1, 1):
            x, y = canvas.px([(w + 0.55, h / 2 + sy * 1.15)])[0]
            r = 0.42 * unit
            draw.ellipse(
                [x - r, y - r, x + r, y + r],
                fill=(250, 250, 245, 255),
                outline=(60, 20, 20, 255),
                width=5,
            )
            draw.ellipse(
                [x - r * 0.1, y - r * 0.45, x + r * 0.75, y + r * 0.45], fill=(20, 16, 20, 255)
            )
            draw.ellipse(
                [x + r * 0.05, y - r * 0.35, x + r * 0.3, y - r * 0.1], fill=(255, 255, 255, 255)
            )
    if style == "auto":
        x, y = canvas.px([(w + 0.25, h / 2)])[0]
        for r, a in ((0.5, 60), (0.36, 120), (0.22, 255)):
            draw.ellipse(
                [x - r * unit, y - r * unit, x + r * unit, y + r * unit], fill=(255, 70, 60, a)
            )


def nozzle_rows(w: float, h: float, style: str) -> list[float]:
    """Vertical positions of the engines in cells. The game uses the same values for flames."""
    offset = 1.1 if h >= 5 else 1.0
    return [offset, h - offset] + ([h / 2] if h >= 7 else [])


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    wanted = set(sys.argv[1:])
    ships = [
        s
        for s in [*PLAYER_SHIPS.values(), *ENEMIES.values(), BOSS, *GUARDS.values(), SLAVER]
        if not s.id.endswith("_b")
    ]
    jobs = [(s.id, s.style, s.layout) for s in ships if not wanted or s.id in wanted]
    with ProcessPoolExecutor(4) as pool:
        for name in pool.map(save, jobs):
            print(name)


def save(job: tuple[str, str, tuple[str, ...]]) -> str:
    render(*job).save(OUT / f"{job[0]}.png", optimize=True)
    return job[0]


if __name__ == "__main__":
    main()
