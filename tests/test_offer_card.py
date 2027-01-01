"""Every offer has to fit on its card with the whole text."""

import os

os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame
import pytest

from src.data.gear import AUGMENTS, DRONES
from src.data.species import PLAYABLE
from src.data.systems import SYSTEMS
from src.data.weapons import WEAPONS
from src.scenes.offer_card import HEIGHT, WIDTH, describe, draw_card

OFFERS = [
    *(("weapon", w) for w in WEAPONS),
    *(("drone", d) for d in DRONES),
    *(("augment", a) for a in AUGMENTS),
    *(("system", s) for s in SYSTEMS),
    *(("crew", s) for s in PLAYABLE),
]


@pytest.mark.parametrize(("kind", "item"), OFFERS)
def test_whole_text_fits_on_the_card(kind: str, item: str) -> None:
    pygame.init()
    target = pygame.Surface((WIDTH, HEIGHT))
    offer = describe(kind, item, "Schnippschnapp der Dritte", has_drones=False)
    assert offer.effects
    assert draw_card(target, target.get_rect(), offer, hovered=False) <= HEIGHT - 4
