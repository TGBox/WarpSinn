"""Scene interface and the services shared by all scenes."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from src.ui.widgets import UI

if TYPE_CHECKING:
    from src.main import Game


class Scene:
    """One full screen state of the application."""

    def __init__(self, app: Game) -> None:
        self.app = app

    def update(self, dt: float) -> None:
        """Advances animations and simulation."""

    def draw(self, target: pygame.Surface, ui: UI) -> None:
        """Paints the scene and handles its widgets."""

    def leave(self) -> None:
        """Called before another scene takes over or the game quits."""
