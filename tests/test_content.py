"""Validates that the content tables fit together."""

import pytest

from src.core.layout import Layout
from src.data.gear import AUGMENTS, DRONES
from src.data.ships import BOSS, ENEMIES, PLAYER_SHIPS
from src.data.species import SPECIES
from src.data.systems import MAIN_SYSTEMS, SUBSYSTEMS, SYSTEMS
from src.data.weapons import WEAPONS

ALL_SHIPS = [*PLAYER_SHIPS.values(), *ENEMIES.values(), BOSS]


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
