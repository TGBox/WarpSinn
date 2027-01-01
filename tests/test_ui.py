"""Headless smoke tests that drive the real scenes with synthetic input."""

import os
import random
from collections.abc import Iterator
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
import pytest

from src.core.profile import Profile
from src.core.run import Run
from src.main import Game
from src.scenes.map_window import FRAME
from src.scenes.menu import MenuScene
from src.scenes.play import PlayScene
from src.scenes.result import ResultScene
from src.ui import theme

KEYS = [
    getattr(pygame, "K_" + k)
    for k in [
        "SPACE",
        "m",
        "TAB",
        "l",
        "f",
        "ESCAPE",
        "1",
        "2",
        "3",
        "4",
        "5",
        "6",
        "7",
        "v",
        "t",
        "c",
        "h",
        "g",
        "b",
        "a",
        "s",
        "d",
        "w",
        "x",
        "z",
        "RETURN",
        "F1",
        "F2",
    ]
]


class Driver:
    """Sends frames, clicks and keys to the application."""

    def __init__(self, folder: Path) -> None:
        self.game = Game(Profile(folder))

    def frame(
        self, events: list[pygame.event.Event] | None = None, mouse: tuple[int, int] = (5, 1075)
    ) -> None:
        self.game.frame(events or [], mouse, 1 / 30)

    def click(self, pos: tuple[int, int], button: int = 1) -> None:
        for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            self.frame([pygame.event.Event(kind, button=button, pos=pos)], pos)

    def key(self, key: int, text: str = "") -> None:
        self.frame([pygame.event.Event(pygame.KEYDOWN, key=key, unicode=text, mod=0)])

    def wait(self, seconds: float) -> None:
        for _ in range(round(seconds * 30)):
            self.frame()


@pytest.fixture
def driver(tmp_path: Path) -> Driver:
    return Driver(tmp_path)


def start(driver: Driver, ship: str = "feierabend", seed: int = 1) -> PlayScene:
    scene = PlayScene(driver.game, Run(ship, 1, seed))
    scene.tutorial.calm, scene.tutorial.fight = [], []
    driver.game.switch(scene)
    driver.frame()
    return scene


def test_new_campaign_from_menu(driver: Driver) -> None:
    driver.click((300, 410))
    driver.click((1690, 926))
    scene = driver.game.scene
    assert isinstance(scene, PlayScene)
    assert scene.run.view is not None
    driver.wait(0.5)
    driver.key(pygame.K_1)
    assert scene.run.view is None
    assert scene.tutorial.calm


def hint_button(scene: PlayScene, name: str) -> tuple[int, int]:
    rect = scene.tutorial.rect
    return (
        (rect.x + 114, rect.bottom - 37) if name == "Verstanden" else (rect.right - 81, rect.y + 28)
    )


def test_introduction_can_be_played_with_the_mouse(driver: Driver) -> None:
    scene = PlayScene(driver.game, Run("feierabend", 1, 1))
    driver.game.switch(scene)
    driver.frame()
    tutorial, run = scene.tutorial, scene.run
    driver.click(hint_button(scene, "Verstanden"))
    assert tutorial.steps[0].title == "Deine Besatzung"
    driver.click((110, 126))
    driver.wait(0.8)
    assert tutorial.steps[0].title == "Bewegung"
    goal = run.ship.layout.room_of("medbay")
    driver.click(tuple(map(int, scene.player_view.room_rect(goal).center)), button=3)
    driver.wait(0.8)
    assert tutorial.steps[0].title == "Energie"
    driver.click(hint_button(scene, "Verstanden"))
    driver.click(hint_button(scene, "Verstanden"))
    assert tutorial.steps[0].title == "Los geht's"
    run._start_fight("pirate_scout")
    driver.frame()
    assert tutorial.steps[0].title == "Kampf!"
    driver.click(hint_button(scene, "Verstanden"))
    assert tutorial.steps[0].title == "Waffen"


@pytest.mark.parametrize("fighting", [False, True])
def test_introduction_can_be_skipped(driver: Driver, fighting: bool) -> None:
    scene = PlayScene(driver.game, Run("feierabend", 1, 1))
    driver.game.switch(scene)
    if fighting:
        scene.run._start_fight("pirate_scout")
    driver.frame()
    driver.click(hint_button(scene, "Überspringen"))
    assert scene.tutorial.rect is None
    assert driver.game.profile.tutorial_done


def test_weapon_hits_enemy_after_aiming(driver: Driver) -> None:
    scene = start(driver)
    scene.run._start_fight("pirate_scout")
    driver.frame()
    assert scene.paused, "fights start paused"
    driver.key(pygame.K_1)
    assert scene.mode == "weapon"
    room = scene.enemy_view.ship.layout.room_of("weapons")
    driver.click(tuple(map(int, scene.enemy_view.room_rect(room).center)))
    assert scene.run.ship.weapons[0].target_room == room.id
    before = scene.enemy_view.ship.shields + scene.enemy_view.ship.hull
    driver.key(pygame.K_SPACE)
    driver.wait(16)
    enemy = scene.enemy_view.ship
    assert enemy.hull + enemy.shields < before or scene.run.ship.weapons[0].target_room is None


def test_jump_on_map(driver: Driver) -> None:
    scene = start(driver)
    scene.run.ship.jump_charge = 1.0
    driver.key(pygame.K_m)
    goal = scene.run.star_map.neighbours()[0]
    driver.click(scene.window.position(goal))
    assert scene.run.star_map.current == goal.id
    assert scene.run.ship.res.fuel == 15


def test_crew_order_by_mouse(driver: Driver) -> None:
    scene = start(driver)
    member = scene.run.ship.crew[0]
    scene.select(member)
    room = scene.run.ship.layout.room_of("medbay")
    driver.click(tuple(map(int, scene.player_view.room_rect(room).center)), 3)
    assert member.target in room.cells


def test_give_up_leads_to_result_and_menu(driver: Driver) -> None:
    scene = start(driver)
    driver.game.profile.save_run(scene.run)
    scene.run.give_up()
    driver.wait(4)
    assert isinstance(driver.game.scene, ResultScene)
    assert not driver.game.profile.has_run
    driver.key(pygame.K_ESCAPE)
    assert isinstance(driver.game.scene, MenuScene)


def test_mouse_mapping_with_letterbox(driver: Driver) -> None:
    driver.game.screen = pygame.Surface((1000, 1000))
    rect = driver.game.viewport
    assert rect.size == (1000, 562)
    assert driver.game.to_canvas(rect.center) == pytest.approx(
        (theme.WIDTH / 2, theme.HEIGHT / 2), abs=2
    )


@pytest.mark.parametrize("seed", range(4))
def test_random_input_never_crashes(driver: Driver, seed: int) -> None:
    """Monkey test through menus, travel and combat."""
    monkey(driver, seed, 200)


def monkey(driver: Driver, seed: int, steps: int) -> None:
    rng = random.Random(seed)
    ships = [
        "feierabend",
        "toastmaster",
        "zwickmuehle",
        "lichtblick_b",
        "staubwolke",
        "leisetreter",
        "schneckenpost",
    ]
    start(driver, ships[seed % len(ships)], seed)
    for step in range(steps):
        game = driver.game
        scene = game.scene
        game.running = True
        if isinstance(scene, PlayScene):
            run = scene.run
            run.ship.jump_charge = max(run.ship.jump_charge, 0.99 if rng.random() < 0.05 else 0)
            if step % 90 == 0 and run.over is None and run.view is None and not run.in_fight:
                run._start_fight(
                    "any", rng.choice([None, "sun", "asteroids", "pulsar", "ion_storm", "nebula"])
                )
            if step % 40 == 0:
                run.ship.hull = run.ship.hull_max
                run.ship.res.scrap += 60
            if run.can_jump and rng.random() < 0.2:
                scene.open(rng.choice(["map", "shop", "ship"]))
                if scene.window and hasattr(scene.window, "position"):
                    driver.click(scene.window.position(rng.choice(run.star_map.neighbours())))
        else:
            start(driver, rng.choice(ships), seed + step)
        if rng.random() < 0.45:
            driver.key(rng.choice(KEYS))
        else:
            pos = (rng.randrange(theme.WIDTH), rng.randrange(theme.HEIGHT))
            if isinstance(scene, PlayScene) and scene.enemy_view and rng.random() < 0.4:
                room = rng.choice(scene.enemy_view.ship.layout.rooms)
                pos = tuple(map(int, scene.enemy_view.room_rect(room).center))
            driver.click(pos, rng.choice([1, 1, 1, 3]))
        driver.wait(rng.choice([0, 0, 0.07, 0.2]))


def test_continue_saved_campaign(driver: Driver) -> None:
    scene = start(driver)
    scene.run.ship.res.scrap = 77
    driver.game.to_menu()
    driver.frame()
    driver.click((300, 410))
    assert isinstance(driver.game.scene, PlayScene)
    assert driver.game.scene.run.ship.res.scrap == 77


def test_resting_on_nested_elements_ticks_once(driver: Driver) -> None:
    ui = driver.game.ui
    played = []
    ui.audio.play = lambda name, *args: played.append(name)
    card, button = pygame.Rect(0, 0, 200, 200), pygame.Rect(20, 20, 100, 40)
    for _ in range(30):
        ui.begin(ui.surface, [], (40, 40), 1 / 60)
        ui.hot(card, "card")
        ui.hot(button, "button")
    assert played == ["hover", "hover"]


def test_crew_can_be_renamed_in_the_ship_window(driver: Driver) -> None:
    scene = start(driver)
    scene.run.view = None
    driver.key(pygame.K_TAB)
    scene.window.tab = 1
    driver.frame()
    member = scene.player_crew()[0]
    driver.click((858, 305))
    assert scene.window.renamed is member
    for _ in range(25):
        driver.key(pygame.K_BACKSPACE)
    for letter in "Zoe":
        driver.key(pygame.K_z, letter)
    driver.key(pygame.K_RETURN)
    assert member.name == "Zoe"


def test_aiming_out_of_reach_is_refused(driver: Driver) -> None:
    scene = start(driver)
    scene.run.view = None
    scene.run._start_fight("zob_cruiser")
    driver.wait(1)
    enemy = scene.run.battle.enemy
    scene.aim(0)
    driver.click(
        tuple(map(int, scene.enemy_view.room_rect(enemy.layout.room_of("engines")).center))
    )
    assert scene.mode == "weapon"
    assert scene.run.ship.weapons[0].target_room is None
    driver.click(
        tuple(map(int, scene.enemy_view.room_rect(enemy.layout.room_of("weapons")).center))
    )
    assert scene.run.ship.weapons[0].target_room is not None


def test_speech_bubbles_stay_away_in_fights(
    driver: Driver, monkeypatch: pytest.MonkeyPatch
) -> None:
    scene = start(driver)
    scene.run.view = None
    shown: list[bool] = []
    monkeypatch.setattr(
        type(scene.player_view), "draw_barks", lambda *_: shown.append(scene.run.in_fight)
    )
    driver.frame()
    assert shown == [False]
    scene.run._start_fight("pirate_scout")
    driver.frame()
    assert shown == [False]


def test_aiming_uses_the_clicked_point(driver: Driver) -> None:
    scene = start(driver)
    scene.run._start_fight("pirate_scout")
    driver.frame()
    driver.key(pygame.K_1)
    rect = scene.enemy_view.room_rect(scene.enemy_view.ship.layout.room_of("weapons"))
    click = (rect.x + 5, rect.y + 7)
    driver.click(click)
    weapon = scene.run.ship.weapons[0]
    assert scene.enemy_view.to_screen(weapon.target_point) == pytest.approx(click, abs=1)


def resize(driver: Driver, size: tuple[int, int]) -> None:
    driver.game.screen = pygame.Surface(size)
    driver.game.fit_canvas()


@pytest.fixture
def wide(driver: Driver) -> Iterator[Driver]:
    resize(driver, (3440, 1440))
    yield driver
    theme.set_width((1920, 1080))


def test_wide_window_is_filled(wide: Driver) -> None:
    game = wide.game
    assert game.canvas.get_width() == 2580
    assert game.viewport == pygame.Rect(0, 0, 3440, 1440)
    assert game.to_canvas((3440, 1440)) == pytest.approx((2580, 1080), abs=2)


def test_ships_keep_to_the_edges_of_a_wide_window(wide: Driver) -> None:
    scene = start(wide)
    scene.run.view = None
    scene.run._start_fight("pirate_scout")
    wide.frame()
    assert scene.player_view.center[0] < 900
    assert scene.enemy_view is not None and scene.enemy_view.center[0] > 1900
    resize(wide, (1920, 1080))
    wide.frame()
    own, enemy = scene.player_view, scene.enemy_view
    assert own.center[0] + own.shield_radii[0] < enemy.center[0] - enemy.shield_radii[0]
    assert enemy.center[0] + enemy.shield_radii[0] <= 1920


def test_windows_take_clicks_in_a_wide_window(wide: Driver) -> None:
    scene = start(wide)
    scene.run.view = None
    scene.open("map")
    shift = (theme.WIDTH - 1920) // 2
    wide.click((FRAME.right - 50 + shift, FRAME.y + 42))
    assert scene.window is None


def test_fire_button_shoots_all_loaded_weapons(driver: Driver) -> None:
    scene = start(driver)
    run = scene.run
    run.view = None
    run._start_fight("pirate_scout")
    driver.frame()
    for slot, weapon in enumerate(run.ship.weapons):
        weapon.autofire, weapon.powered, weapon.stored = False, True, 1
        assert run.battle.aim("player", slot, run.battle.enemy.layout.rooms[1]) is None
    driver.key(pygame.K_f)
    assert not any(w.ready for w in run.ship.weapons)
    assert all(w.target_room == 1 for w in run.ship.weapons)


def test_enemy_display_disappears_after_the_fight(
    driver: Driver, monkeypatch: pytest.MonkeyPatch
) -> None:
    scene = start(driver)
    run = scene.run
    run.view = None
    run._start_fight("pirate_scout")
    scene.set_pause(False)
    driver.frame()
    scene.set_pause(False)
    drawn: list[str] = []
    write = theme.text
    monkeypatch.setattr(
        theme, "text", lambda t, s, *a, **k: (drawn.append(s), write(t, s, *a, **k))[1]
    )
    name = theme.wrap(run.battle.enemy.name, 25, 640, "title")[0]
    driver.frame()
    assert name in drawn
    run.battle.enemy.hull = 0
    driver.wait(0.5)
    drawn.clear()
    driver.frame()
    assert run.battle.result is not None
    assert name not in drawn
