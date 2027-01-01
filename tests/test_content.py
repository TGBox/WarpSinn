"""Validates that the content tables fit together."""

from pathlib import Path

import pytest

from src.core.crew import matching_look
from src.core.layout import Layout
from src.core.run import EVENTS
from src.data.events_fights import GUARD_LINES
from src.data.gear import AUGMENTS, DRONES
from src.data.lexicon import CONTEXT, POD_SURVIVAL, SPECIES_LORE, terms_in
from src.data.ships import BOSS, ENEMIES, GUARDS, PLAYER_SHIPS, SLAVER
from src.data.species import FEMININE_FACES, HUMAN_FACES, PLAYABLE, SPECIES
from src.data.systems import MAIN_SYSTEMS, SUBSYSTEMS, SYSTEMS
from src.data.weapons import WEAPONS

ASSETS = Path(__file__).parents[1] / "assets/sprites/crew"
ALL_SHIPS = [*PLAYER_SHIPS.values(), *ENEMIES.values(), *GUARDS.values(), SLAVER, BOSS]


@pytest.mark.parametrize("ship", ALL_SHIPS, ids=lambda s: s.id)
def test_ship_is_consistent(ship) -> None:
    layout = Layout(ship.layout, ship.rooms, ship.airlocks)
    start = next(iter(layout.cell_room))
    for cell in layout.cell_room:
        assert cell == start or layout.path(start, cell), f"{cell} unreachable"
    installed = set(ship.rooms.values())
    assert set(ship.systems) <= installed
    assert len(set(ship.rooms.values())) == len(ship.rooms)
    for system, level in ship.systems.items():
        assert 1 <= level <= SYSTEMS[system].max_level
    assert all(w in WEAPONS for w in (*ship.weapons, *ship.weapon_pool))
    assert all(d in DRONES for d in (*ship.drones, *ship.drone_pool))
    assert all(a in AUGMENTS for a in ship.augments)
    assert all(c in SPECIES for c in ship.crew)
    assert len(ship.weapons) <= ship.weapon_slots


@pytest.mark.parametrize("ship", PLAYER_SHIPS.values(), ids=lambda s: s.id)
def test_player_ship_has_room_for_every_system(ship) -> None:
    assert set(ship.rooms.values()) == {*MAIN_SYSTEMS, *SUBSYSTEMS}


def test_upgrade_costs_match_levels() -> None:
    for system in SYSTEMS.values():
        assert len(system.upgrade_costs) == system.max_level - 1
        assert len(system.levels) == system.max_level


def test_every_event_explains_itself() -> None:
    assert set(CONTEXT) == set(EVENTS)
    assert all(len(text) > 30 for text in CONTEXT.values())
    for lore in (SPECIES_LORE, POD_SURVIVAL):
        assert set(lore) == set(PLAYABLE)


def test_glossary_finds_species_and_factions() -> None:
    assert terms_in("Die ZOB jagt zwei Schrottlinge.") == ["toast", "zob"]


def test_every_human_name_has_a_fitting_face() -> None:
    assert set(HUMAN_FACES) == set(SPECIES["human"].names)
    assert matching_look("human", "Chantal") in FEMININE_FACES
    assert matching_look("human", "Uwe") not in FEMININE_FACES
    for face in HUMAN_FACES.values():
        assert (ASSETS / f"{face}.png").exists()
        assert (ASSETS / f"{face}_portrait.png").exists()


def test_guardians_have_texts_and_pictures() -> None:
    assert set(GUARD_LINES) == set(GUARDS)
    for ship in (*GUARDS, SLAVER.id):
        assert (ASSETS.parent / "ships" / f"{ship}.png").exists()
