"""Simulation tests for ships and battles."""

import math
import random

import pytest

from src.core.ai import EnemyAI
from src.core.battle import Battle
from src.core.encounters import build_enemy
from src.core.ship import Ship, Weapon
from src.data.ships import ENEMIES, PLAYER_SHIPS
from src.data.weapons import WEAPONS

DT = 1 / 20


def make_battle(
    ship: str = "feierabend", enemy: str = "zob_scout", sector: int = 1, seed: int = 1
) -> Battle:
    rng = random.Random(seed)
    return Battle(
        Ship(PLAYER_SHIPS[ship], "player", rng), build_enemy(ENEMIES[enemy], sector, 1, rng), rng
    )


def run(battle: Battle, seconds: float, ai: EnemyAI | None = None) -> None:
    for _ in range(int(seconds / DT)):
        battle.tick(DT)
        if ai:
            ai.tick(DT)


@pytest.mark.parametrize("ship", PLAYER_SHIPS)
def test_starting_ship_powers_its_weapons(ship: str) -> None:
    vessel = Ship(PLAYER_SHIPS[ship], "player", random.Random(1))
    assert vessel.power_free >= 0
    assert any(w.powered for w in vessel.weapons)
    assert vessel.evasion > 0


@pytest.mark.parametrize("enemy", ENEMIES)
@pytest.mark.parametrize("sector", [1, 4, 8])
def test_every_enemy_survives_a_simulated_fight(enemy: str, sector: int) -> None:
    battle = make_battle(enemy=enemy, sector=sector)
    ai = EnemyAI(battle, battle.rng)
    assert battle.enemy and battle.enemy.weapons
    run(battle, 60, ai)
    assert battle.player.hull <= battle.player.hull_max


def test_missile_ignores_shields() -> None:
    battle = make_battle()
    enemy = battle.enemy
    assert enemy
    enemy.systems["engines"].power = 0
    before = enemy.hull
    weapon = battle.player.weapons[1]
    weapon.powered, weapon.stored, weapon.target_room = True, 1, 0
    battle.fire("player", 1)
    run(battle, 3)
    assert enemy.hull == before - 2


def test_open_airlock_drains_oxygen_and_suffocates() -> None:
    ship = Ship(PLAYER_SHIPS["feierabend"], "player", random.Random(1))
    ship.systems["oxygen"].power = 0
    for door in ship.layout.doors:
        door.open = True
    crew = ship.own_crew[0]
    for _ in range(int(60 / DT)):
        ship.tick(DT)
    assert ship.oxygen_average < 20
    assert crew.dead


def test_crew_repairs_system_and_extinguishes_fire() -> None:
    ship = Ship(PLAYER_SHIPS["feierabend"], "player", random.Random(1))
    room = ship.layout.room_of("shields")
    assert room
    ship.damage_system(room, 1)
    ship.start_fire(room)
    for member in ship.own_crew:
        ship.order_move(member, room.id)
    for _ in range(int(40 / DT)):
        ship.tick(DT)
    assert not room.fires
    assert ship.systems["shields"].damage == 0


def test_damage_removes_power() -> None:
    ship = Ship(PLAYER_SHIPS["feierabend"], "player", random.Random(1))
    room = ship.layout.room_of("weapons")
    assert room
    ship.damage_system(room, 3)
    assert ship.systems["weapons"].power == 0
    assert not any(w.powered for w in ship.weapons)


def test_ion_blocks_and_recovers() -> None:
    ship = Ship(PLAYER_SHIPS["feierabend"], "player", random.Random(1))
    room = ship.layout.room_of("shields")
    assert room
    ship.ion_system(room, 1)
    assert ship.shield_max == 0
    for _ in range(int(8 / DT)):
        ship.tick(DT)
    assert ship.shield_max == 1


def test_teleport_and_crew_kill() -> None:
    battle = make_battle("zwickmuehle", "crab_scout")
    player, enemy = battle.player, battle.enemy
    assert enemy
    pad = player.layout.room_of("teleporter")
    assert pad
    for member in player.own_crew:
        player.place(member, pad.id)
    player.systems["teleporter"].power = 1
    for foe in enemy.own_crew:
        foe.hp = 5
    assert battle.teleport_out("player", 0) == 4
    ai = EnemyAI(battle, battle.rng)
    run(battle, 90, ai)
    assert battle.result == "crew_dead"
    battle.finish()
    assert len(player.own_crew) >= 1


def test_lumen_crew_supplies_power() -> None:
    ship = Ship(PLAYER_SHIPS["lichtblick"], "player", random.Random(1))
    assert sum(s.bonus for s in ship.systems.values()) >= 3


def test_cloak_and_hack_and_mind() -> None:
    battle = make_battle("schneckenpost", "zob_scout")
    battle.player.reactor = 12
    battle.player.systems["hacking"].power = 1
    battle.player.systems["mind"].power = 1
    assert battle.launch_hack("player", "shields") is None
    run(battle, 3)
    assert battle.pulse_hack("player") is None
    run(battle, 3)
    assert battle.enemy and battle.enemy.shields == 0
    victim = battle.enemy.own_crew[0]
    assert battle.mind_control("player", victim) is None
    assert victim.fights_for == "player"


def test_repaired_systems_get_their_power_back() -> None:
    ship = Ship(PLAYER_SHIPS["feierabend"], "player", random.Random(1))
    ship.default_power()
    before = {s.id: s.power for s in ship.systems.values()}
    guns = [w.powered for w in ship.weapons]
    for name in ("oxygen", "weapons", "shields"):
        ship.damage_system(ship.layout.room_of(name), 3)
    assert ship.effective("oxygen") == 0
    for system in ship.systems.values():
        system.damage = 0
    ship.tick(0.1)
    assert {s.id: s.power for s in ship.systems.values()} == before
    assert [w.powered for w in ship.weapons] == guns


def test_helpers_at_the_shields_add_layers() -> None:
    ship = Ship(PLAYER_SHIPS["feierabend"], "player", random.Random(1))
    room = ship.layout.room_of("shields")
    assert ship.shield_max == 1
    layers = []
    for member in ship.crew:
        assert ship.place(member, room.id)
        member.action = "idle"
        layers.append(ship.shield_max)
    assert layers == [1, 2, 2]  # two bars allow two layers
    ship.systems["shields"].level = ship.systems["shields"].power = 4
    assert ship.shield_max == 4
    ship.crew[0].stun = 5
    assert ship.shield_max == 3
    ship.systems["shields"].power = 0
    assert ship.shield_max == 0


@pytest.mark.parametrize("target", [*ENEMIES, *PLAYER_SHIPS])
def test_every_ship_offers_targets_for_short_weapons(target: str) -> None:
    ship = Ship({**ENEMIES, **PLAYER_SHIPS}[target], "enemy", random.Random(1))
    for weapon in WEAPONS.values():
        reachable = [r for r in ship.layout.rooms if Battle.in_reach(weapon, ship, r.center)]
        assert any(r.system == "shields" for r in reachable) or "shields" not in ship.systems
        assert (len(reachable) == len(ship.layout.rooms)) == (weapon.reach == 0)


def test_aiming_respects_the_reach() -> None:
    rng = random.Random(1)
    player = Ship(PLAYER_SHIPS["feierabend"], "player", rng)
    battle = Battle(player, Ship(ENEMIES["zob_cruiser"], "enemy", rng), rng)
    engines = battle.enemy.layout.room_of("engines")
    assert battle.aim("player", 0, engines)
    assert player.weapons[0].target_room is None
    assert battle.aim("player", 1, engines) is None  # the missile gets everywhere
    assert player.weapons[1].target_room == engines.id


def test_beam_preview_matches_the_hits() -> None:
    rng = random.Random(1)
    player = Ship(PLAYER_SHIPS["lichtblick"], "player", rng)
    battle = Battle(player, Ship(ENEMIES["zob_cruiser"], "enemy", rng), rng)
    beam = player.weapons[0].definition
    start, end = (8.5, 2.5), (5.5, 2.5)
    rooms = Battle.beam_rooms(beam, battle.enemy, start, end)
    assert len(rooms) >= 2
    battle._launch_beam(beam, "player", start, end, 0, "weapon")
    shot = battle.beams[0]
    while battle.beams:
        battle._tick_beams(DT)
    assert shot.hit == set(rooms)


def duel(ship: str = "feierabend") -> Battle:
    rng = random.Random(1)
    return Battle(
        Ship(PLAYER_SHIPS[ship], "player", rng), Ship(ENEMIES["zob_cruiser"], "enemy", rng), rng
    )


def test_single_shots_land_exactly_on_the_aimed_spot() -> None:
    battle = duel()
    room = battle.enemy.layout.room_of("weapons")
    spot = (room.x + 0.1, room.y + 0.15)
    weapon = battle.player.weapons[0] = Weapon(WEAPONS["laser_1"], True, stored=1)
    assert battle.aim("player", 0, spot=spot) is None
    assert weapon.target_room == room.id
    battle.fire("player", 0)
    assert battle.projectiles[0].target == pytest.approx(spot)
    assert battle.projectiles[0].room == room.id
    assert weapon.target_point == spot, "a target stays until the player changes it"


@pytest.mark.parametrize("weapon_id", ["burst_3", "flak_1"])
def test_scattering_shots_stay_in_the_circle(weapon_id: str) -> None:
    battle = duel()
    definition = WEAPONS[weapon_id]
    room = battle.enemy.layout.room_of("weapons")
    spot = (float(room.x), float(room.y))
    for _ in range(200):
        battle._launch(definition, "player", spot, 1.0, 0.0, 0, "weapon")
    offsets = [(p.target[0] - spot[0], p.target[1] - spot[1]) for p in battle.projectiles]
    assert max(math.hypot(*o) for o in offsets) <= definition.spread
    assert abs(sum(o[0] for o in offsets) / 200) < definition.spread * 0.2
    assert abs(sum(o[1] for o in offsets) / 200) < definition.spread * 0.2
    for shot in battle.projectiles:
        assert shot.room == Battle.room_id_at(battle.enemy, shot.target)


def test_shots_past_the_hull_do_nothing() -> None:
    battle = duel()
    battle.enemy.shields = 0
    hull = battle.enemy.hull
    battle._launch(WEAPONS["laser_1"], "player", (-3.0, -3.0), 0.1, 0.0, 0, "weapon")
    for _ in range(30):
        battle._tick_projectiles(DT)
    assert battle.enemy.hull == hull
    assert not battle.projectiles


def test_explosion_on_a_crossing_reaches_the_neighbours() -> None:
    battle = duel()
    enemy, missile = battle.enemy, WEAPONS["missile_1"]
    cells = enemy.layout.cell_room
    spot = next(
        (float(x), float(y))
        for x, y in cells
        if len({cells.get((x - i, y - j)) for i in (0, 1) for j in (0, 1)} - {None}) >= 3
    )
    near = Battle.blast_rooms(missile, enemy, spot)
    assert len(near) >= 2
    assert Battle.blast_rooms(missile, enemy, enemy.layout.room_of("weapons").center) == []
    hull = enemy.hull
    for room_id in near:
        battle._shake(enemy, room_id, missile)
    assert enemy.hull == hull
    for room_id in near:
        system = enemy.system_in(enemy.layout.rooms[room_id])
        assert system is None or system.damage >= 1


def test_helpers_at_the_guns_speed_up_charging() -> None:
    ship = duel().player
    room = ship.layout.room_of("weapons")
    crew = ship.crew[:3]
    ship.crew = []
    for count, member in enumerate(crew):
        ship.crew.append(member)
        ship.place(member, room.id)
        member.path, member.target, member.action = [], None, "man"
        assert ship.gun_crew_bonus == pytest.approx(0.1 * count)


def test_odd_shield_bar_can_be_powered_and_speeds_up_recharge() -> None:
    ship = duel().player
    shields = ship.systems["shields"]
    shields.level, shields.power, shields.damage = 3, 0, 0
    for other in ship.systems.values():
        if not other.subsystem:
            other.power = 0
    assert ship.add_power("shields")
    assert shields.power == 2
    assert ship.add_power("shields")
    assert shields.power == 3
    assert not ship.add_power("shields")

    def recharge() -> float:
        ship.shields, ship.shield_timer = 0, 0.0
        ship._tick_shields(0.5)
        return ship.shield_timer

    fast = recharge()
    assert ship.remove_power("shields")
    assert shields.power == 2
    assert fast > recharge()


def armed_duel() -> Battle:
    battle = duel()
    battle.player.weapons = [
        Weapon(WEAPONS[w], True, autofire=False) for w in ("laser_1", "burst_2")
    ]
    for slot in range(2):
        assert battle.aim("player", slot, battle.enemy.layout.room_of("weapons")) is None
    return battle


def test_held_weapons_load_and_fire_together_on_command() -> None:
    battle = armed_duel()
    for _ in range(round(30 / DT)):
        battle._tick_weapons(battle.player, DT)
    assert not battle.projectiles
    assert all(w.ready for w in battle.player.weapons)
    assert battle.salvo("player") == 2
    assert len(battle.projectiles) == 4
    assert all(battle.has_target(w) for w in battle.player.weapons)
    assert battle.salvo("player") == 0


def test_automatic_fire_stops_at_once() -> None:
    battle = armed_duel()
    weapon = battle.player.weapons[0]
    weapon.autofire, weapon.charge = True, weapon.cooldown - DT
    battle._tick_weapons(battle.player, DT * 2)
    assert len(battle.projectiles) == 1
    weapon.autofire, weapon.charge = False, weapon.cooldown - DT
    battle._tick_weapons(battle.player, DT * 2)
    assert len(battle.projectiles) == 1
    assert weapon.ready


def test_own_weapons_keep_loading_while_the_enemy_is_cloaked() -> None:
    battle = armed_duel()
    battle.enemy.cloaked = 5.0
    battle._tick_weapons(battle.player, 1.0)
    assert battle.player.weapons[0].charge > 0
