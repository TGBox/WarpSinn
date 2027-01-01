"""Synthesises all sound effects and music.

Usage: uv run --with numpy --with scipy --with soundfile python -m scripts.art.audio [names]
"""

from __future__ import annotations

import sys
import zlib
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

RATE = 44100
OUT = Path(__file__).resolve().parents[2] / "assets/audio"
Wave = np.ndarray


def t(seconds: float) -> Wave:
    return np.arange(int(seconds * RATE)) / RATE


def sweep(
    start: float, end: float, seconds: float, shape: str = "sine", curve: float = 1.0
) -> Wave:
    x = t(seconds) / seconds
    phase = np.cumsum(start * (end / start) ** (x**curve)) / RATE * 2 * np.pi
    if shape == "square":
        return np.tanh(np.sin(phase) * 5)
    if shape == "saw":
        return 2 * ((phase / (2 * np.pi)) % 1) - 1
    return np.sin(phase)


def decay(seconds: float, rate: float, attack: float = 0.003) -> Wave:
    x = t(seconds)
    return np.minimum(1, x / attack) * np.exp(-x * rate)


def noise(seconds: float, low: float = 20, high: float = 18000, seed: int = 0) -> Wave:
    raw = np.random.default_rng(seed).normal(0, 1, int(seconds * RATE))
    sos = signal.butter(2, [low, min(high, RATE / 2 - 100)], "band", fs=RATE, output="sos")
    out = signal.sosfilt(sos, raw)
    return out / (np.abs(out).max() + 1e-9)


def lowpass(x: Wave, cutoff: float) -> Wave:
    return signal.sosfilt(signal.butter(2, cutoff, "low", fs=RATE, output="sos"), x)


def echo(x: Wave, delay: float = 0.09, feedback: float = 0.35, count: int = 4) -> Wave:
    step = int(delay * RATE)
    out = np.concatenate([x, np.zeros(step * count)])
    for i in range(1, count + 1):
        out[step * i : step * i + len(x)] += x * feedback**i
    return out


def mix(*parts: Wave) -> Wave:
    out = np.zeros(max(len(p) for p in parts))
    for part in parts:
        out[: len(part)] += part
    return out


def shift(x: Wave, seconds: float) -> Wave:
    return np.concatenate([np.zeros(int(seconds * RATE)), x])


def tone(freq: float, seconds: float, rate: float = 6, shape: str = "sine") -> Wave:
    return sweep(freq, freq, seconds, shape) * decay(seconds, rate)


EFFECTS: dict[str, Callable[[], Wave]] = {
    "laser": lambda: mix(
        sweep(1500, 240, 0.22, "saw") * decay(0.22, 14) * 0.6,
        sweep(2300, 500, 0.12) * decay(0.12, 24),
    ),
    "ion": lambda: echo(
        sweep(300, 900, 0.25, "square") * decay(0.25, 10) * (1 + np.sin(t(0.25) * 260)) * 0.4, 0.06
    ),
    "beam": lambda: mix(
        sweep(180, 420, 1.0, "saw") * np.sin(np.pi * t(1.0)) ** 0.5 * 0.4,
        noise(1.0, 2000, 7000, 3) * np.sin(np.pi * t(1.0)) * 0.3,
    ),
    "missile": lambda: mix(
        noise(0.8, 200, 3000, 4) * decay(0.8, 4, 0.05),
        sweep(120, 380, 0.8, "saw") * decay(0.8, 5) * 0.3,
    ),
    "bomb": lambda: echo(sweep(200, 1400, 0.25) * decay(0.25, 6), 0.07),
    "flak": lambda: mix(
        *[shift(noise(0.12, 500, 5000, i) * decay(0.12, 30), i * 0.05) for i in range(4)]
    ),
    "shield": lambda: mix(
        tone(880, 0.5, 9),
        tone(1318, 0.5, 11) * 0.7,
        noise(0.12, 3000, 9000, 5) * decay(0.12, 30) * 0.5,
    ),
    "hit": lambda: mix(
        noise(0.45, 60, 1400, 6) * decay(0.45, 10), sweep(150, 38, 0.4) * decay(0.4, 8)
    ),
    "explosion": lambda: mix(
        noise(2.4, 30, 900, 7) * decay(2.4, 2.0),
        sweep(110, 24, 1.6) * decay(1.6, 2.4),
        noise(0.6, 800, 8000, 8) * decay(0.6, 7) * 0.6,
    ),
    "miss": lambda: noise(0.35, 700, 2600, 9) * np.sin(np.pi * t(0.35) / 0.35) ** 2 * 0.7,
    "click": lambda: mix(tone(1200, 0.05, 90), tone(700, 0.06, 80) * 0.7),
    "hover": lambda: tone(1700, 0.03, 130) * 0.5,
    "error": lambda: (
        mix(tone(196, 0.18, 9, "square"), shift(tone(147, 0.26, 9, "square"), 0.12)) * 0.6
    ),
    "buy": lambda: echo(mix(tone(1318, 0.12, 14), shift(tone(1760, 0.4, 9), 0.08)), 0.08, 0.25),
    "jump": lambda: mix(
        # one long breath: a deep hum swells and fades while a soft wind passes
        sweep(55, 220, 2.2, "sine", 1.6) * np.sin(np.pi * t(2.2) / 2.2) ** 2 * 0.6,
        sweep(82, 330, 2.2, "sine", 1.6) * np.sin(np.pi * t(2.2) / 2.2) ** 3 * 0.25,
        lowpass(noise(2.2, 120, 900, 10), 700) * np.sin(np.pi * t(2.2) / 2.2) ** 3 * 0.35,
        shift(sweep(70, 38, 0.9) * np.sin(np.pi * t(0.9) / 0.9) ** 2 * 0.35, 1.2),
    ),
    "door": lambda: (
        mix(noise(0.16, 900, 4000, 12) * np.sin(np.pi * t(0.16) / 0.16), tone(180, 0.12, 25)) * 0.6
    ),
    "teleport": lambda: echo(
        sweep(400, 2400, 0.5) * np.sin(t(0.5) * 190) * decay(0.5, 4, 0.1), 0.05, 0.5, 6
    ),
    "alarm": lambda: np.concatenate(
        [sweep(620, 880, 0.24, "square") * 0.4, sweep(620, 880, 0.24, "square") * 0.4]
    ),
    "fire": lambda: (
        noise(0.9, 300, 2500, 13)
        * decay(0.9, 3, 0.15)
        * (0.6 + 0.4 * np.abs(noise(0.9, 5, 30, 14)))
    ),
    "power_up": lambda: sweep(280, 620, 0.12, "square") * decay(0.12, 12) * 0.6,
    "power_down": lambda: sweep(560, 240, 0.14, "square") * decay(0.14, 12) * 0.6,
    "levelup": lambda: mix(
        *[shift(tone(f, 0.35, 8), i * 0.07) for i, f in enumerate((523, 659, 784, 1047))]
    ),
    "hack": lambda: (
        np.concatenate(
            [tone(f, 0.06, 20, "square") for f in (900, 1400, 700, 1900, 1100, 600, 1700)]
        )
        * 0.5
    ),
    "mind": lambda: mix(
        *[shift(tone(f, 0.26, 7), i * 0.13) for i, f in enumerate((659, 784, 659, 523, 587, 880))]
    ),
    "cloak": lambda: sweep(900, 120, 0.8) * decay(0.8, 3, 0.1) * (1 + 0.5 * np.sin(t(0.8) * 60)),
    "ready": lambda: mix(tone(988, 0.16, 16), shift(tone(1319, 0.2, 14), 0.06)) * 0.6,
    "death": lambda: mix(
        sweep(440, 110, 0.9, "square") * decay(0.9, 4) * 0.4, shift(tone(98, 0.6, 6), 0.4)
    ),
    "victory": lambda: echo(
        mix(
            *[
                shift(tone(f, 0.7, 4, "square") * 0.3 + tone(f, 0.7, 3) * 0.5, x)
                for f, x in (
                    (392, 0),
                    (523, 0.14),
                    (659, 0.28),
                    (784, 0.42),
                    (659, 0.6),
                    (784, 0.74),
                    (1047, 0.9),
                )
            ]
        ),
        0.12,
        0.3,
    ),
    "defeat": lambda: mix(
        *[
            shift(sweep(f, f * 0.94, 0.55, "saw") * decay(0.55, 2.5) * 0.4, i * 0.45)
            for i, f in enumerate((311, 294, 277, 262))
        ]
    ),
    "pling": lambda: mix(tone(2093, 1.1, 4), tone(4186, 0.6, 8) * 0.3),
    "event": lambda: echo(mix(tone(587, 0.3, 7), shift(tone(880, 0.5, 6), 0.1)), 0.14, 0.3),
    "repair": lambda: np.concatenate(
        [mix(noise(0.07, 1500, 6000, i) * decay(0.07, 50), tone(720, 0.12, 30)) for i in range(3)]
    ),
}


# ------------------------------------------------------------------------ music
def midi(note: float) -> float:
    return 440 * 2 ** ((note - 69) / 12)


class Track:
    """Stereo loop buffer; everything written past the end wraps around."""

    def __init__(self, bpm: float, bars: int) -> None:
        self.beat = 60 / bpm
        self.bars = bars
        self.data = np.zeros((int(bars * 4 * self.beat * RATE), 2))

    def add(self, wave: Wave, beat: float, gain: float = 1.0, pan: float = 0.0) -> None:
        start = int(beat * self.beat * RATE) % len(self.data)
        index = (start + np.arange(len(wave))) % len(self.data)
        np.add.at(self.data, (index, 0), wave * gain * np.sqrt((1 - pan) / 2))
        np.add.at(self.data, (index, 1), wave * gain * np.sqrt((1 + pan) / 2))

    def delay(self, beats: float, feedback: float) -> None:
        dry = self.data.copy()
        for i in range(1, 4):
            wet = np.roll(dry, int(beats * self.beat * RATE) * i, axis=0) * feedback**i
            self.data += wet[:, ::-1] if i % 2 else wet

    def reverb(self, amount: float, seed: int = 1) -> None:
        length = int(2.2 * RATE)
        impulse = (
            np.random.default_rng(seed).normal(0, 1, (length, 2))
            * np.exp(-np.arange(length) / RATE * 2.6)[:, None]
        )
        size = len(self.data)
        for c in range(2):
            kernel = np.zeros(size)
            kernel[: min(length, size)] = lowpass(impulse[:, c], 4200)[:size]
            wet = np.fft.irfft(np.fft.rfft(self.data[:, c]) * np.fft.rfft(kernel), size)
            self.data[:, c] += wet / np.sqrt((kernel**2).sum()) * amount * 0.7

    def master(self, level: float) -> Wave:
        return np.tanh(self.data / np.sqrt((self.data**2).mean()) * level) * 0.9


def pad(note: float, seconds: float, bright: float = 900) -> Wave:
    x = t(seconds)
    f = midi(note)
    wave = sum(2 * ((x * f * d + p) % 1) - 1 for d, p in ((1, 0), (1.004, 0.3), (0.996, 0.6)))
    env = np.minimum(1, x / 0.9) * np.minimum(1, (seconds - x) / 0.9)
    return lowpass(wave, bright) * env / 3


def pluck(note: float, seconds: float = 0.5, tint: float = 2.0) -> Wave:
    x = t(seconds)
    f = midi(note)
    index = tint * np.exp(-x * 14)
    return (
        np.sin(2 * np.pi * f * x + index * np.sin(2 * np.pi * f * 2 * x))
        * np.exp(-x * 7)
        * np.minimum(1, x / 0.004)
    )


def pizz(note: float) -> Wave:
    x = t(0.3)
    f = midi(note)
    return (
        (np.sin(2 * np.pi * f * x) + 0.4 * np.sin(4 * np.pi * f * x))
        * np.exp(-x * 15)
        * np.minimum(1, x / 0.003)
    )


def bass(note: float, seconds: float, bite: float = 600) -> Wave:
    x = t(seconds)
    f = midi(note)
    wave = np.tanh(np.sin(2 * np.pi * f * x) * 2.4) + 0.5 * (2 * ((x * f) % 1) - 1)
    return lowpass(wave, bite) * np.minimum(1, x / 0.006) * np.minimum(1, (seconds - x) / 0.03)


def lead(note: float, seconds: float) -> Wave:
    x = t(seconds)
    vibrato = 1 + 0.006 * np.sin(2 * np.pi * 5.4 * x) * np.minimum(1, x * 3)
    phase = 2 * np.pi * np.cumsum(midi(note) * vibrato) / RATE
    wave = np.tanh(np.sin(phase) * 1.6) + 0.35 * np.sin(phase * 2) + 0.18 * np.sin(phase * 3)
    return wave * np.minimum(1, x / 0.03) * np.minimum(1, (seconds - x) / 0.06) * 0.6


def kick() -> Wave:
    return sweep(150, 42, 0.3, curve=0.4) * decay(0.3, 11)


def snare(seed: int = 1) -> Wave:
    return mix(noise(0.2, 900, 8000, seed) * decay(0.2, 20), tone(190, 0.12, 25) * 0.6)


def hat(seed: int = 1, long: bool = False) -> Wave:
    return noise(0.2 if long else 0.06, 6500, 15000, seed) * decay(
        0.2 if long else 0.06, 18 if long else 60
    )


Chord = tuple[int, tuple[int, ...]]


def calm(
    track: Track,
    chords: list[Chord],
    melody: list[tuple[float, int, float]],
    pattern: tuple[int, ...],
    sway: bool = False,
) -> None:
    """Exploration layer: pads, arpeggio, soft bass and a sparse melody."""
    beat = track.beat
    for bar in range(track.bars):
        root, notes = chords[bar % len(chords)]
        for i, n in enumerate(notes):
            track.add(pad(n, 4 * beat + 0.8), bar * 4, 0.20, (i - 1) * 0.4)
        track.add(bass(root - 12, 1.8 * beat, 260), bar * 4, 0.32)
        track.add(bass(root - 12, 0.9 * beat, 260), bar * 4 + 2.5, 0.22)
        for i, step in enumerate(pattern):
            if step < 0:
                continue
            note = notes[step % len(notes)] + 12 * (step // len(notes)) + 12
            track.add(
                pluck(note),
                bar * 4 + i * 0.5 + (0.06 if sway and i % 2 else 0),
                0.16,
                0.55 if i % 2 else -0.55,
            )
        if bar % 4 == 3:
            track.add(pizz(notes[0] + 24), bar * 4 + 3, 0.2, 0.3)
            track.add(pizz(notes[-1] + 24), bar * 4 + 3.5, 0.2, -0.3)
    for start, note, length in melody:
        track.add(lead(note, length * beat), start, 0.11, 0.1)
    track.delay(0.75, 0.32)
    track.reverb(0.5)


def fight(
    track: Track, chords: list[Chord], melody: list[tuple[float, int, float]], drive: float = 1.0
) -> None:
    """Battle layer that locks to the calm layer of the same theme."""
    beat = track.beat
    rng = np.random.default_rng(4)
    for bar in range(track.bars):
        root, notes = chords[bar % len(chords)]
        for i in range(8):
            octave = 12 if i in (3, 6) else 0
            track.add(bass(root - 12 + octave, 0.42 * beat, 900 * drive), bar * 4 + i * 0.5, 0.34)
        for b in (0, 1.5, 2, 3.5) if bar % 2 else (0, 2, 2.75):
            track.add(kick(), bar * 4 + b, 0.95)
        for b in (1, 3):
            track.add(snare(bar), bar * 4 + b, 0.42, 0.1)
        if bar % 8 == 7:
            for i in range(8):
                track.add(snare(i), bar * 4 + 2 + i * 0.25, 0.14 + i * 0.04, -0.2)
        for i in range(16):
            track.add(
                hat(i % 5, i % 8 == 6),
                bar * 4 + i * 0.25,
                0.09 * (1.5 if i % 4 == 2 else 1) * rng.uniform(0.7, 1),
                0.4,
            )
        for i in range(8):
            if (i * 3 + bar) % 8 < 5:
                track.add(
                    pluck(notes[(i * 2 + bar) % len(notes)] + 12, 0.25, 4),
                    bar * 4 + i * 0.5 + 0.25,
                    0.13,
                    -0.4,
                )
    for start, note, length in melody:
        track.add(lead(note, length * beat), start, 0.2, -0.05)
        track.add(lead(note - 12, length * beat), start, 0.1, 0.2)
    track.delay(0.5, 0.2)
    track.reverb(0.22)


A_CHORDS: list[Chord] = [
    (45, (57, 60, 64)),
    (41, (57, 60, 65)),
    (48, (55, 60, 64)),
    (43, (55, 59, 62)),
    (45, (57, 60, 64)),
    (41, (57, 60, 65)),
    (50, (57, 62, 65)),
    (40, (56, 59, 64)),
]
A_MELODY = [
    (0, 76, 1.5),
    (1.5, 74, 0.5),
    (2, 72, 2),
    (4, 69, 3),
    (8, 72, 1),
    (9, 74, 1),
    (10, 76, 2),
    (12, 74, 3),
    (16, 76, 1.5),
    (17.5, 77, 0.5),
    (18, 79, 2),
    (20, 81, 3),
    (24, 77, 1),
    (25, 76, 1),
    (26, 74, 1.5),
    (28, 71, 1),
    (29, 72, 1),
    (30, 68, 2),
]
B_CHORDS: list[Chord] = [
    (50, (57, 62, 65)),
    (46, (58, 62, 65)),
    (53, (57, 60, 65)),
    (48, (55, 60, 64)),
    (43, (58, 62, 67)),
    (50, (57, 62, 65)),
    (45, (57, 61, 64)),
    (45, (57, 61, 67)),
]
B_MELODY = [
    (0.5, 74, 0.5),
    (1, 77, 0.5),
    (1.5, 81, 1.5),
    (3, 79, 1),
    (4, 77, 1.5),
    (5.5, 74, 2),
    (8.5, 72, 0.5),
    (9, 77, 0.5),
    (9.5, 81, 1),
    (10.5, 84, 1.5),
    (12, 79, 3),
    (16, 82, 1),
    (17, 81, 1),
    (18, 79, 1),
    (19, 77, 1),
    (20, 81, 3),
    (24, 76, 1),
    (25, 77, 1),
    (26, 79, 1.5),
    (28, 73, 1.5),
    (29.5, 76, 2),
]
MENU_CHORDS: list[Chord] = [
    (48, (60, 64, 67, 71)),
    (45, (60, 64, 67, 69)),
    (41, (57, 60, 64, 65)),
    (43, (59, 62, 65, 67)),
    (52, (59, 62, 64, 67)),
    (45, (57, 60, 64, 67)),
    (50, (57, 60, 62, 65)),
    (43, (59, 62, 65, 67)),
]
MENU_MELODY = [
    (0, 79, 1),
    (1, 76, 0.5),
    (1.5, 79, 1.5),
    (3, 83, 1),
    (4, 81, 2.5),
    (8, 77, 1),
    (9, 76, 0.5),
    (9.5, 77, 1.5),
    (11, 81, 1),
    (12, 79, 3),
    (16, 83, 1),
    (17, 79, 0.5),
    (17.5, 76, 1.5),
    (20, 72, 1),
    (21, 76, 1),
    (22, 81, 1.5),
    (24, 77, 1),
    (25, 81, 1),
    (26, 84, 1),
    (28, 83, 1),
    (29, 79, 2.5),
]
BOSS_CHORDS: list[Chord] = [
    (40, (55, 59, 64)),
    (40, (55, 60, 64)),
    (41, (57, 60, 65)),
    (47, (54, 59, 63)),
    (40, (55, 59, 64)),
    (43, (55, 58, 62)),
    (45, (57, 60, 64)),
    (47, (54, 57, 63)),
]
BOSS_MELODY = [
    (0, 76, 0.75),
    (0.75, 76, 0.75),
    (1.5, 79, 0.5),
    (2, 83, 2),
    (4, 84, 1),
    (5, 83, 1),
    (6, 79, 2),
    (8, 81, 0.75),
    (8.75, 81, 0.75),
    (9.5, 84, 0.5),
    (10, 88, 2),
    (12, 87, 1.5),
    (13.5, 83, 2.5),
    (16, 88, 1),
    (17, 86, 0.5),
    (17.5, 83, 1.5),
    (20, 82, 1),
    (21, 79, 1),
    (22, 74, 2),
    (24, 76, 1),
    (25, 81, 1),
    (26, 84, 2),
    (28, 83, 1),
    (29, 87, 1),
    (30, 90, 2),
]


def repeat(
    melody: list[tuple[float, int, float]], offset: float, up: int = 0
) -> list[tuple[float, int, float]]:
    return melody + [(s + offset, n + up, d) for s, n, d in melody]


def music(name: str) -> Wave:
    if name.startswith("theme_a"):
        track = Track(112, 16)
        if name.endswith("calm"):
            calm(track, A_CHORDS, A_MELODY, (0, 2, 1, 3, 2, 4, 3, 1))
            return track.master(0.23)
        fight(track, A_CHORDS, repeat(A_MELODY, 32, 0))
        return track.master(0.33)
    if name.startswith("theme_b"):
        track = Track(126, 16)
        if name.endswith("calm"):
            calm(track, B_CHORDS, B_MELODY, (0, -1, 2, 1, 3, -1, 2, 4))
            return track.master(0.23)
        fight(track, B_CHORDS, repeat(B_MELODY, 32, 0), 1.2)
        return track.master(0.33)
    if name == "menu":
        track = Track(96, 16)
        calm(track, MENU_CHORDS, repeat(MENU_MELODY, 32), (0, 1, 2, 3, 4, 3, 2, 1), True)
        for bar in range(16):  # tiptoeing pizzicato bass
            root = MENU_CHORDS[bar % 8][0]
            for b, n in ((0, 0), (1, 7), (2, 12), (3, 7)):
                track.add(pizz(root + n), bar * 4 + b, 0.35, -0.2)
        return track.master(0.25)
    track = Track(144, 16)
    fight(track, BOSS_CHORDS, repeat(BOSS_MELODY, 32), 1.6)
    for bar in range(16):
        for i in range(4):
            track.add(
                pad(BOSS_CHORDS[bar % 8][1][i % 3] + 12, 0.8 * track.beat, 2600),
                bar * 4 + i,
                0.25,
                0.3 if i % 2 else -0.3,
            )
    return track.master(0.36)


TRACKS = ("menu", "theme_a_calm", "theme_a_battle", "theme_b_calm", "theme_b_battle", "boss")


def produce(name: str) -> str:
    np.random.seed(zlib.crc32(name.encode()))
    if name in EFFECTS:
        wave = EFFECTS[name]()
        wave = wave / np.abs(wave).max() * 0.8
        fade = min(len(wave), 400)
        wave[-fade:] *= np.linspace(1, 0, fade)
        sf.write(OUT / f"sfx_{name}.ogg", wave, RATE, format="OGG", subtype="VORBIS")
    else:
        wave = music(name)
        with sf.SoundFile(
            OUT / f"music_{name}.ogg", "w", RATE, 2, format="OGG", subtype="VORBIS"
        ) as file:
            for i in range(0, len(wave), 20000):  # libsndfile dislikes huge vorbis blocks
                file.write(wave[i : i + 20000])
    return name


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    names = sys.argv[1:] or [*EFFECTS, *TRACKS]
    with ProcessPoolExecutor(4) as pool:
        print(*pool.map(produce, names))


if __name__ == "__main__":
    main()
