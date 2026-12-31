"""Particles, floating texts, flashes and debris."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

import pygame

from src.ui import theme
from src.ui.assets import Color, add_glow

LIMIT = 700


@dataclass(slots=True)
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    life: float
    total: float
    size: float
    color: Color
    kind: str = "glow"  # glow, spark, smoke, confetti, shard
    spin: float = 0.0


@dataclass(slots=True)
class Floater:
    text: str
    x: float
    y: float
    life: float
    color: Color
    size: int


@dataclass(slots=True)
class Ring:
    x: float
    y: float
    life: float
    total: float
    radius: float
    color: Color


class Effects:
    """Screen space effects of one scene."""

    def __init__(self) -> None:
        self.particles: list[Particle] = []
        self.floaters: list[Floater] = []
        self.rings: list[Ring] = []
        self.rng = random.Random()
        self.flash = 0.0
        self.flash_color: Color = (255, 255, 255)

    def burst(
        self,
        pos: tuple[float, float],
        color: Color,
        count: int = 14,
        speed: float = 160,
        life: float = 0.6,
        size: float = 9,
        kind: str = "glow",
    ) -> None:
        for _ in range(count):
            if len(self.particles) >= LIMIT:
                return
            angle = self.rng.uniform(0, math.tau)
            pace = speed * self.rng.uniform(0.15, 1.0)
            total = life * self.rng.uniform(0.5, 1.2)
            self.particles.append(
                Particle(
                    pos[0],
                    pos[1],
                    math.cos(angle) * pace,
                    math.sin(angle) * pace,
                    total,
                    total,
                    size * self.rng.uniform(0.5, 1.3),
                    color,
                    kind,
                    self.rng.uniform(-9, 9),
                )
            )

    def emit(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        life: float,
        size: float,
        color: Color,
        kind: str = "glow",
    ) -> None:
        if len(self.particles) < LIMIT:
            self.particles.append(Particle(x, y, vx, vy, life, life, size, color, kind))

    def floater(
        self, content: str, pos: tuple[float, float], color: Color = theme.TEXT, size: int = 24
    ) -> None:
        for other in self.floaters:  # keep texts from covering each other
            if abs(other.x - pos[0]) < 90 and abs(other.y - pos[1]) < 24:
                pos = (pos[0], other.y + 26)
        self.floaters.append(Floater(content, pos[0], pos[1], 1.6, color, size))

    def ring(
        self, pos: tuple[float, float], radius: float, color: Color, life: float = 0.5
    ) -> None:
        self.rings.append(Ring(pos[0], pos[1], life, life, radius, color))

    def explosion(self, pos: tuple[float, float], power: float = 1.0) -> None:
        self.burst(pos, (255, 190, 90), int(26 * power), 260 * power, 0.9, 24)
        self.burst(pos, (255, 110, 50), int(20 * power), 170 * power, 1.2, 34)
        self.burst(pos, (90, 90, 104), int(14 * power), 90 * power, 1.7, 26, "smoke")
        self.burst(pos, (255, 240, 200), int(20 * power), 420 * power, 0.7, 3, "spark")
        self.ring(pos, 130 * power, (255, 210, 150), 0.6)

    def confetti(self, pos: tuple[float, float], count: int = 40) -> None:
        for _ in range(count):
            color = self.rng.choice(
                [theme.ACCENT, theme.CYAN, theme.GREEN, theme.RED, theme.YELLOW, theme.VIOLET]
            )
            self.burst(pos, color, 1, 420, 1.8, 7, "confetti")

    def update(self, dt: float) -> None:
        for p in self.particles:
            p.life -= dt
            p.x += p.vx * dt
            p.y += p.vy * dt
            drag = 1 - min(0.9, 1.8 * dt)
            p.vx *= drag
            p.vy *= drag
            if p.kind == "confetti":
                p.vy += 160 * dt
        self.particles = [p for p in self.particles if p.life > 0]
        for f in self.floaters:
            f.life -= dt
            f.y -= 26 * dt
        self.floaters = [f for f in self.floaters if f.life > 0]
        for r in self.rings:
            r.life -= dt
        self.rings = [r for r in self.rings if r.life > 0]
        self.flash = max(0.0, self.flash - dt * 2.4)

    def draw(self, target: pygame.Surface) -> None:
        for p in self.particles:
            share = p.life / p.total
            if p.kind == "glow":
                level = 0.25 * round(share * 4)  # few brightness steps keep the glow cache small
                color = tuple(int(c * max(0.25, level)) for c in p.color)
                add_glow(target, (p.x, p.y), max(2, round(p.size * (0.4 + share) / 2) * 2), color)  # type: ignore[arg-type]
            elif p.kind == "smoke":
                add_glow(
                    target,
                    (p.x, p.y),
                    round(p.size * (1.6 - share) / 2) * 2,
                    theme.mix((8, 8, 10), (46, 46, 54), round(share, 1)),
                )
            elif p.kind == "spark":
                tail = (p.x - p.vx * 0.04, p.y - p.vy * 0.04)
                pygame.draw.line(
                    target, theme.mix((40, 30, 20), p.color, share), tail, (p.x, p.y), 2
                )
            else:
                angle = p.life * p.spin
                dx, dy = math.cos(angle) * p.size, math.sin(angle) * p.size * 0.6
                points = [
                    (p.x - dx, p.y - dy),
                    (p.x + dy, p.y - dx * 0.5),
                    (p.x + dx, p.y + dy),
                    (p.x - dy, p.y + dx * 0.5),
                ]
                pygame.draw.polygon(
                    target, theme.mix(theme.INK, p.color, min(1, share * 2)), points
                )
        for r in self.rings:
            share = r.life / r.total
            pygame.draw.circle(
                target,
                theme.mix((0, 0, 0), r.color, share),
                (int(r.x), int(r.y)),
                max(2, int(r.radius * (1 - share))),
                max(1, int(5 * share)),
            )
        for f in self.floaters:
            surface = theme.render(f.text, f.size, f.color, "head")
            alpha = int(255 * min(1.0, f.life * 1.6))
            shadow = theme.render(f.text, f.size, (0, 0, 0), "head")
            for picture, off in ((shadow, 2), (surface, 0)):
                picture.set_alpha(alpha)
                target.blit(
                    picture,
                    (f.x - picture.get_width() / 2 + off, f.y - picture.get_height() / 2 + off),
                )
                picture.set_alpha(255)
        if self.flash > 0.02:
            layer = pygame.Surface(target.get_size())
            layer.fill([int(c * min(1, self.flash)) for c in self.flash_color])
            target.blit(layer, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
