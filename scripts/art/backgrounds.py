"""Paints nebula backdrops with stars and planets.

Usage: uv run --with numpy --with scipy --with pillow python -m scripts.art.backgrounds
"""

from __future__ import annotations

import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

OUT = Path(__file__).resolve().parents[2] / "assets/sprites/backgrounds"
W, H = 1920, 1080
# deep, mid, bright, planet (color a, color b, x, y, radius) or None, density
SCENES: dict[str, tuple] = {
    "blue": (
        (8, 12, 30),
        (34, 74, 140),
        (120, 196, 255),
        ((70, 120, 170), (190, 220, 235), 0.82, 0.86, 330),
        1.0,
    ),
    "amber": (
        (22, 12, 16),
        (150, 78, 34),
        (255, 206, 120),
        ((190, 120, 60), (250, 214, 150), 0.12, 0.10, 250),
        1.05,
    ),
    "green": (
        (6, 20, 24),
        (26, 112, 88),
        (170, 255, 196),
        ((60, 140, 110), (200, 240, 170), 0.90, 0.14, 210),
        1.1,
    ),
    "gray": (
        (12, 14, 22),
        (70, 82, 104),
        (196, 208, 224),
        ((120, 124, 138), (190, 190, 196), 0.5, 1.12, 520),
        0.8,
    ),
    "red": (
        (20, 6, 16),
        (138, 32, 50),
        (255, 150, 110),
        ((150, 50, 50), (240, 140, 90), 0.94, 0.92, 280),
        1.0,
    ),
    "violet": ((14, 8, 34), (92, 44, 156), (240, 150, 255), None, 1.35),
    "menu": (
        (8, 8, 28),
        (58, 48, 150),
        (255, 156, 190),
        ((62, 92, 168), (170, 214, 240), 0.80, 0.74, 470),
        1.15,
    ),
}


def noise(rng: np.random.Generator, cells: int, octaves: int = 6) -> np.ndarray:
    total = np.zeros((H, W), np.float32)
    weight, norm = 1.0, 0.0
    for i in range(octaves):
        n = cells * 2**i
        grid = rng.random((max(2, n * H // W) + 2, n + 2)).astype(np.float32)
        zoomed = ndi.zoom(
            grid, (H / (grid.shape[0] - 1), W / (grid.shape[1] - 1)), order=3 if i < 4 else 1
        )
        total += zoomed[:H, :W] * weight
        norm += weight
        weight *= 0.52
    return total / norm


def warp(field: np.ndarray, dx: np.ndarray, dy: np.ndarray, strength: float) -> np.ndarray:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    return ndi.map_coordinates(
        field, [yy + (dy - 0.5) * strength, xx + (dx - 0.5) * strength], order=1, mode="reflect"
    )


def scene(name: str) -> str:
    deep, mid, bright, planet, density = SCENES[name]
    rng = np.random.default_rng(zlib.crc32(name.encode()))
    a, b = noise(rng, 3), noise(rng, 4)
    cloud = warp(noise(rng, 3, 7), a, b, 520)
    fine = warp(noise(rng, 6, 6), b, a, 340)
    glow = np.clip((cloud - 0.42) * 3.0 * density, 0, 1)
    dust = np.clip((fine - 0.5) * 3.4, 0, 1)
    ridges = 1 - np.abs(cloud * 2 - 1) * 2.6
    core = np.clip(glow * np.clip(ridges, 0, 1) * 1.1, 0, 1) ** 2.0
    image = np.zeros((H, W, 3), np.float32)
    image += np.array(deep, np.float32)
    image += (glow * (1 - dust * 0.62))[..., None] * np.array(mid, np.float32) * 0.72
    image += (core * (1 - dust * 0.7))[..., None] * np.array(bright, np.float32) * 0.48

    stars = np.zeros((H, W), np.float32)
    for count, power, size in ((2600, 90, 0.55), (520, 420, 0.9), (70, 2600, 1.7)):
        layer = np.zeros((H, W), np.float32)
        ys, xs = rng.integers(0, H, count), rng.integers(0, W, count)
        layer[ys, xs] = rng.uniform(0.3, 1.0, count) * power
        stars += ndi.gaussian_filter(layer, size) * (3.4 if size > 1 else 2.0)
    warmth = noise(rng, 20, 2)[..., None]
    tint = np.array([255, 226, 200]) * warmth + np.array([190, 214, 255]) * (1 - warmth)
    image += np.clip(stars, 0, 255)[..., None] / 255 * tint
    for _ in range(7):  # sparkling foreground stars with cross flares
        x, y, power = rng.integers(60, W - 60), rng.integers(60, H - 60), rng.uniform(0.5, 1)
        length = int(26 * power)
        for d in range(-length, length + 1):
            fade = (1 - abs(d) / length) ** 2 * 190 * power
            image[y, x + d] += fade
            image[y + d, x] += fade

    if planet:
        color_a, color_b, px, py, radius = planet
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx, ny = (xx - px * W) / radius, (yy - py * H) / radius
        rr = nx**2 + ny**2
        inside = rr < 1
        nz = np.sqrt(np.clip(1 - rr, 0, 1))
        light = np.clip(nx * -0.62 + ny * -0.48 + nz * 0.55, 0, 1)
        bands = np.sin((ny * 7 + (fine - 0.5) * 5 + nx * 1.2) * 2.2) * 0.5 + 0.5
        surface = np.array(color_a) * (1 - bands[..., None]) + np.array(color_b) * bands[..., None]
        surface = surface * (0.75 + fine[..., None] * 0.5)
        lit = surface * (0.03 + light[..., None] * 1.05)
        rim = np.clip(1 - nz, 0, 1) ** 3 * np.clip(light * 2 + 0.05, 0, 1)
        lit += rim[..., None] * np.array(bright) * 0.9
        mask = ndi.gaussian_filter(inside.astype(np.float32), 0.8)[..., None]
        halo = np.clip(1 - (np.sqrt(rr) - 1) / 0.16, 0, 1) ** 2.4 * (~inside)
        facing = np.clip(nx * -0.62 + ny * -0.48 + 0.35, 0, 1)
        image += (halo * facing)[..., None] * np.array(bright) * 0.5
        image = image * (1 - mask) + lit * mask
    yy, xx = np.mgrid[-1 : 1 : H * 1j, -1 : 1 : W * 1j]
    image *= (1 - 0.36 * np.clip(xx**2 * 0.6 + yy**2 * 0.7, 0, 1))[..., None]
    image += rng.normal(0, 1.1, image.shape)  # dithering against banding
    picture = Image.fromarray(np.clip(image, 0, 255).astype(np.uint8))
    picture.save(OUT / f"{name}.jpg", quality=88, optimize=True)
    return name


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        print(*pool.map(scene, SCENES))


if __name__ == "__main__":
    main()
