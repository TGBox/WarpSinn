"""Application: window, scaling, input and the main loop."""

import os
import sys
from pathlib import Path

import pygame

from src.core.profile import Profile
from src.scenes.base import Scene
from src.scenes.menu import MenuScene
from src.settings import FPS, SCREEN_HEIGHT, SCREEN_WIDTH, TITLE
from src.ui import theme
from src.ui.audio import Audio
from src.ui.widgets import UI


def _get_app_icon_path() -> Path | None:
    if getattr(sys, "frozen", False):
        base_dir = Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
    else:
        base_dir = Path(__file__).resolve().parent.parent
    candidate = base_dir / "assets/WarpSinn.png"
    return candidate if candidate.is_file() else None


class Game:
    """Owns the window and the current scene.

    Scenes draw on a canvas of 1080 lines. Its width follows the window from 16:9 up to 32:9, narrower windows get
    black bars.
    """

    def __init__(self, profile: Profile | None = None) -> None:
        if sys.platform == "win32":
            os.environ.setdefault("SDL_WINDOWS_DPI_AWARENESS", "permonitorv2")
        pygame.mixer.pre_init(44100, -16, 2, 512)
        pygame.init()
        pygame.display.set_caption(TITLE)
        icon_path = _get_app_icon_path()
        if icon_path is not None:
            pygame.display.set_icon(pygame.image.load(str(icon_path)))
        self.profile = profile or Profile()
        self.window_size = (SCREEN_WIDTH, SCREEN_HEIGHT)
        self.screen: pygame.Surface
        self.apply_display()
        theme.set_colorblind(self.profile.settings["colorblind"])
        self.reset_until = 0.0  # time until which the ship reset waits for its second click
        self.canvas: pygame.Surface
        self.fit_canvas()
        self.audio = Audio(self.profile.settings)
        self.ui = UI(self.audio)
        self.clock = pygame.time.Clock()
        self.running = True
        self.scene: Scene = MenuScene(self)

    # ----------------------------------------------------------------- display
    def apply_display(self) -> None:
        """Creates the window according to the fullscreen setting."""
        if self.profile.settings["fullscreen"]:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode(self.window_size, pygame.RESIZABLE)

    def fit_canvas(self) -> None:
        """Adapts the canvas to the ratio of the window."""
        theme.set_width(self.screen.get_size())
        self.canvas = pygame.Surface((theme.WIDTH, theme.HEIGHT)).convert()

    def toggle_fullscreen(self) -> None:
        self.profile.settings["fullscreen"] = not self.profile.settings["fullscreen"]
        self.apply_display()
        self.fit_canvas()
        self.profile.save()

    @property
    def viewport(self) -> pygame.Rect:
        """Largest centred area of the window with the ratio of the canvas."""
        width, height = self.screen.get_size()
        scale = min(width / theme.WIDTH, height / theme.HEIGHT)
        rect = pygame.Rect(
            0, 0, max(1, round(theme.WIDTH * scale)), max(1, round(theme.HEIGHT * scale))
        )
        rect.center = (width // 2, height // 2)
        return rect

    def to_canvas(self, point: tuple[int, int]) -> tuple[int, int]:
        rect = self.viewport
        return round((point[0] - rect.x) * theme.WIDTH / rect.width), round(
            (point[1] - rect.y) * theme.HEIGHT / rect.height
        )

    # ------------------------------------------------------------------ scenes
    def switch(self, scene: Scene) -> None:
        self.scene.leave()
        self.scene = scene

    def to_menu(self) -> None:
        self.switch(MenuScene(self))

    # -------------------------------------------------------------------- loop
    def frame(self, events: list[pygame.event.Event], mouse: tuple[int, int], dt: float) -> None:
        """Processes one frame. ``mouse`` is given in canvas coordinates."""
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                self.toggle_fullscreen()
            elif event.type == pygame.VIDEORESIZE and not self.profile.settings["fullscreen"]:
                self.window_size = (event.w, event.h)
                self.fit_canvas()
        self.ui.begin(self.canvas, events, mouse, dt)
        self.scene.update(dt)
        self.scene.draw(self.canvas, self.ui)
        self.ui.enabled = True
        self.ui.end()
        self.audio.update(dt)

    def present(self) -> None:
        """Scales the canvas into the window."""
        rect = self.viewport
        if rect.size == self.canvas.get_size():
            self.screen.blit(self.canvas, rect)
        else:
            if rect.size != self.screen.get_size():
                self.screen.fill((0, 0, 0))
                self.screen.blit(pygame.transform.smoothscale(self.canvas, rect.size), rect)
            else:
                pygame.transform.smoothscale(self.canvas, rect.size, self.screen)
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            dt = min(0.1, self.clock.tick(FPS) / 1000.0)
            self.frame(pygame.event.get(), self.to_canvas(pygame.mouse.get_pos()), dt)
            self.present()
        self.scene.leave()
        self.profile.save()
        pygame.quit()
        sys.exit(0)


def main() -> None:
    Game().run()


if __name__ == "__main__":
    main()
