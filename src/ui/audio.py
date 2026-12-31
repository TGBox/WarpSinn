"""Sound effects and layered music. Silent when no audio device exists."""

from __future__ import annotations

import pygame

from src.ui.assets import asset_root

THEMES = {
    "menu": ("menu", None),
    "a": ("theme_a_calm", "theme_a_battle"),
    "b": ("theme_b_calm", "theme_b_battle"),
    "boss": ("boss", None),
}
FADE_PER_SECOND = 0.9


class Audio:
    """Plays effects by name and cross-fades calm and battle music."""

    def __init__(self, settings: dict) -> None:
        self.settings = settings
        self.sounds: dict[str, pygame.mixer.Sound | None] = {}
        self.enabled = False
        self.theme = ""
        self.tension = 0.0
        self.level = 0.0
        self.last: dict[str, int] = {}
        self.fading: list[tuple[pygame.mixer.Channel, float]] = []
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(44100, -16, 2, 1024)
            pygame.mixer.set_num_channels(24)
            pygame.mixer.set_reserved(2)
            self.calm, self.battle = pygame.mixer.Channel(0), pygame.mixer.Channel(1)
            self.enabled = True
        except pygame.error:
            pass

    def _load(self, name: str) -> pygame.mixer.Sound | None:
        if name not in self.sounds:
            try:
                self.sounds[name] = pygame.mixer.Sound(str(asset_root() / "audio" / f"{name}.ogg"))
            except (OSError, pygame.error):
                self.sounds[name] = None
        return self.sounds[name]

    def play(self, name: str, volume: float = 1.0, pan: float = 0.0) -> None:
        """Plays an effect; the same effect is limited to one start per 45 ms."""
        if not self.enabled or self.settings["sound"] <= 0:
            return
        now = pygame.time.get_ticks()
        if now - self.last.get(name, -1000) < 45:
            return
        self.last[name] = now
        sound = self._load("sfx_" + name)
        if sound is None:
            return
        channel = sound.play()
        if channel:
            loud = volume * self.settings["sound"]
            channel.set_volume(loud * min(1.0, 1 - pan), loud * min(1.0, 1 + pan))

    def music(self, theme: str, tension: float = 0.0) -> None:
        """Selects a theme. ``tension`` 0 is calm, 1 is battle."""
        self.tension = tension
        if theme == self.theme or not self.enabled:
            return
        self.theme = theme
        self.level = 0.0
        calm, battle = THEMES[theme]
        self.calm.stop()
        self.battle.stop()
        first = self._load("music_" + calm)
        second = self._load("music_" + battle) if battle else None
        if first:
            self.calm.play(first, -1)
        if second:
            self.battle.play(second, -1)
        self.update(0.0)
        self.mixture = tension

    mixture = 0.0

    def update(self, dt: float) -> None:
        if not self.enabled:
            return
        self.level = min(1.0, self.level + dt * FADE_PER_SECOND)
        step = dt * FADE_PER_SECOND
        self.mixture += max(-step, min(step, self.tension - self.mixture))
        volume = self.settings["music"] * self.level * 0.75
        layered = THEMES.get(self.theme, ("", None))[1] is not None
        self.calm.set_volume(volume * (1 - 0.65 * self.mixture if layered else 1))
        self.battle.set_volume(volume * self.mixture)
