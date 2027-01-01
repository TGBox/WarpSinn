"""Campaign tests: every event outcome, shops, saves and the boss."""

import json
import random
from collections import Counter

import pytest

from src.core.crew import Crew
from src.core.event_defs import Outcome
from src.core.profile import Profile
from src.core.run import EVENTS, Run
from src.core.shop import buy_item, buy_supply, make_shop, sell_supply, upgrade_system
from src.core.starmap import generate, open_with_fight
from src.data.events_fights import FIGHT_INTROS
from src.data.lexicon import POD_SURVIVAL
from src.data.sectors import SECTORS
from src.data.ships import ENEMIES, PLAYER_SHIPS, SLAVER
from src.data.species import FEMININE_NAMES, HUMAN_FACES


def outcomes(choices) -> list[Outcome]:
    found = []
    for choice in choices:
        for outcome in choice.outcomes:
            found.append(outcome)
            found += outcomes(outcome.choices)
            if outcome.effects.get("win"):
                found.append(outcome.effects["win"])
    return found


@pytest.mark.parametrize("event", EVENTS.values(), ids=lambda e: e.id)
def test_every_outcome_can_be_applied(event) -> None:
    for i, outcome in enumerate(outcomes(event.choices)):
        run = Run("feierabend", seed=i)
        run.ship.res.scrap = 200
        run.start_event(event.id)
        run.resolve(outcome)
        run.update(0.1)
        quest = outcome.effects.get("quest")
        assert quest is None or quest in EVENTS
        for faction in (outcome.effects.get("fight"),):
            assert (
                faction is None
                or faction == "any"
                or faction in FIGHT_INTROS
                or faction in {*ENEMIES, SLAVER.id}
            )


@pytest.mark.parametrize("event", EVENTS.values(), ids=lambda e: e.id)
def test_events_always_offer_a_free_choice(event) -> None:
    assert any(not c.req for c in event.choices)
    known = {tag for s in SECTORS.values() for tag in s.tags}
    assert set(event.tags) <= known


def test_save_round_trip(tmp_path) -> None:
    profile = Profile(tmp_path)
    run = Run("lichtblick", seed=5)
    run.jump(run.star_map.beacon().links[0])
    run.view = None
    profile.save_run(run)
    loaded = profile.load_run()
    assert loaded is not None
    assert json.dumps(loaded.to_dict()) == json.dumps(run.to_dict())


def test_broken_save_is_ignored(tmp_path) -> None:
    (tmp_path / "run.json").write_text("{kaputt", encoding="utf-8")
    assert Profile(tmp_path).load_run() is None


def test_shop_and_upgrades() -> None:
    rng = random.Random(1)
    run = Run("feierabend", seed=1)
    run.ship.res.scrap = 5000
    for _ in range(30):
        shop = make_shop(run.ship, 3, rng)
        for i in range(len(shop["items"])):
            buy_item(run.ship, run.cargo, shop, i, rng)
    assert len(run.ship.weapons) == run.ship.definition.weapon_slots
    assert len(run.ship.own_crew) == 8
    for system in list(run.ship.systems):
        while upgrade_system(run.ship, system) is None:
            pass
    assert run.ship.res.scrap >= 0


def test_boss_has_three_phases() -> None:
    run = Run("feierabend", seed=1)
    run.sector_index, run.sector_id = 7, "zob_core"
    run.star_map.current = run.star_map.exit
    assert run.sector_options() == ["final"]
    assert run.enter_sector("final")
    assert run.boss_at is not None
    for phase in range(3):
        run.view = None
        run.star_map.current = run.boss_at
        run._arrive()
        assert run.boss_active and run.boss_phase == phase
        run.view = None
        for _ in range(200):
            run.update(0.05)
            run.ship.hull = 30
        assert run.battle.enemy
        run.battle.enemy.hull = 0
        run.update(0.05)
    assert run.over == "victory"
    assert "leisetreter" in run.unlocked
    assert "amtsschimmel" not in run.unlocked


@pytest.mark.parametrize("ship_id", PLAYER_SHIPS)
def test_random_walk_does_not_crash(ship_id: str) -> None:
    run = Run(ship_id, seed=9)
    rng = random.Random(9)
    for _ in range(25):
        guard = 0
        while run.view and guard < 30:
            run.choose(rng.randrange(len(run.view.choices)))
            guard += 1
        for _ in range(300):
            run.update(0.1)
            if run.view and run.in_fight:
                run.choose(0)
            for weapon in run.ship.weapons:
                weapon.target_room = 0
                weapon.beam = ((0.5, 0.5), (4.0, 3.0))
        run.collect()
        if run.over:
            break
        while run.view:
            run.choose(0)
        run.ship.hull = run.ship.hull_max
        run.ship.res.fuel = 10
        if run.at_exit and run.can_jump:
            run.enter_sector(run.sector_options()[0])
        elif run.can_jump:
            run.jump(
                run.star_map.route(run.star_map.current, run.star_map.exit)[0]
                if run.star_map.current != run.star_map.exit
                else run.star_map.beacon().links[0]
            )


def test_event_ids_are_unique() -> None:
    from src.data import events_fights, events_general, events_species

    tables = [
        events_general.EVENTS,
        events_species.EVENTS,
        events_fights.QUESTS,
        events_fights.MISC,
    ]
    assert len(EVENTS) == sum(len(t) for t in tables)


@pytest.mark.parametrize("ship_id", ["feierabend", "leisetreter", "amtsschimmel"])
def test_campaign_opens_with_an_unavoidable_fight(ship_id: str) -> None:
    for seed in range(25):
        first = Run(ship_id, seed=seed)
        for target in [b.id for b in first.star_map.neighbours() if b.kind != "exit"]:
            run = Run(ship_id, seed=seed)
            assert run.jump(target)
            assert run.view is not None
            assert len(run.view.choices) == 1
            run.choose(0)
            assert run.in_fight


def test_opening_fight_keeps_the_mix_of_beacons() -> None:
    for seed in range(25):
        plain = generate(SECTORS["suburb"], random.Random(seed))
        kinds = Counter(b.kind for b in plain.beacons)
        near = len(plain.neighbours())
        open_with_fight(plain, random.Random(seed))
        after = Counter(b.kind for b in plain.beacons)
        if kinds["fight"] >= near:
            assert after == kinds
        assert all(b.hazard for b in plain.beacons if b.kind == "hazard")


def test_save_with_a_removed_quest_still_loads() -> None:
    run = Run("feierabend", seed=3)
    target = run.star_map.neighbours()[0]
    target.event, target.kind = "quest_long_gone", "quest_goal"
    run.pending_quests = ["quest_long_gone_end"]
    loaded = Run.from_dict(json.loads(json.dumps(run.to_dict())))
    assert loaded.pending_quests == []
    assert loaded.jump(target.id)
    assert loaded.view is not None


def test_every_shop_sells_weapons() -> None:
    run = Run("feierabend", seed=1)
    for seed in range(50):
        shop = make_shop(run.ship, 2, random.Random(seed))
        assert sum(i["kind"] == "weapon" for i in shop["items"]) == 3


def test_new_crew_is_introduced_and_addressed_correctly() -> None:
    run = Run("feierabend", 1, 3)
    pod = EVENTS["escape_pod"].choices[0].outcomes[0]
    for _ in range(12):
        run.ship.crew = run.ship.crew[:3]
        run.start_event("escape_pod")
        assert run.view.context
        run.resolve(pod)
        member = run.view.newcomer
        assert member in run.ship.crew
        assert run.view.context == POD_SURVIVAL[member.species_id]
        pronoun = "sie" if member.name in FEMININE_NAMES else "er"
        assert f"sagt {pronoun} und" in run.view.text


def test_men_in_event_texts_get_matching_names() -> None:
    run = Run("feierabend", 1, 3)
    for _ in range(30):
        run.ship.crew = run.ship.crew[:3]
        run.apply({"crew": "human:m"})
        assert run.ship.crew[-1].name not in FEMININE_NAMES


def test_face_survives_renaming_and_saving() -> None:
    member = Crew("Chantal", "human", "player")
    look, member.name = member.look, "Horst"
    assert Crew.from_dict(member.to_dict()).look == look
    old = {k: v for k, v in member.to_dict().items() if k != "look"}
    assert Crew.from_dict(old).look == HUMAN_FACES["Horst"]


def reach_guard(sector: int = 2, seed: int = 1) -> Run:
    run = Run("feierabend", seed=seed)
    run.sector_index = sector - 1
    run.star_map.current = run.star_map.exit
    run.star_map.beacon().guard = ""
    assert run.enter_sector(run.sector_options()[0])
    run.view = None
    run.star_map.current = run.star_map.exit
    return run


@pytest.mark.parametrize("sector", range(2, 8))
def test_guardians_hold_the_exits_of_sectors_two_and_five(sector: int) -> None:
    run = reach_guard(sector)
    assert bool(run.star_map.beacon().guard) == (sector in (2, 5))


def test_exit_opens_after_the_guardian_is_beaten() -> None:
    run = reach_guard()
    run._arrive()
    assert run.guard and not run.at_exit
    run.choose(0)
    enemy = run.battle.enemy
    enemy.hull = enemy.hull_max // 2
    run._watch_fight()
    assert enemy.supershield == 2
    enemy.hull = 0
    run.update(0.05)
    assert len(run.view.choices) == 3
    run.choose(1)
    assert run.at_exit
    assert run.ship.augments


def test_old_save_gets_its_guardian() -> None:
    data = json.loads(json.dumps(reach_guard().to_dict()))
    for beacon in data["map"]["beacons"]:
        del beacon["guard"]
    data["map"]["beacons"][data["map"]["exit"]]["visited"] = False
    assert Run.from_dict(data).star_map.beacons[data["map"]["exit"]].guard


def final_run(seed: int) -> Run:
    run = Run("feierabend", seed=seed)
    run.sector_index, run.star_map.current = 7, run.star_map.exit
    assert run.enter_sector("final")
    run.view = None
    return run


@pytest.mark.parametrize("seed", range(20))
def test_flagship_can_always_be_caught(seed: int) -> None:
    run = final_run(seed)
    for _ in range(8):
        run.ship.jump_charge, run.ship.res.fuel = 1.0, 9
        assert run.jump(run.star_map.route(run.star_map.current, run.boss_at)[0])
        if run.boss_active:
            return
        run.view = None
        run._leave_battle()
    raise AssertionError("the flagship got away")


def test_final_sector_tells_boss_and_escort_apart() -> None:
    run = final_run(3)
    run._fight_event()
    assert run.view.title.startswith("Begleitschiff")
    assert "nicht der Endboss" in run.view.text
    run.choose(0)
    assert run.enemy_rank() == "BEGLEITSCHIFF"
    run._leave_battle()
    run._boss_fight()
    assert run.enemy_rank().startswith("ENDBOSS")


def full_run() -> Run:
    run = Run("feierabend", seed=4)
    while len(run.ship.own_crew) < 8:
        run.apply({"crew": "random"})
    return run


def test_full_ship_lets_the_player_choose_who_leaves() -> None:
    run = full_run()
    run.start_event("escape_pod")
    run.choose(0)
    run.choose(0)
    assert run.view.title == "Kein Bett frei"
    newcomer, leaving = run.view.newcomer, run.ship.own_crew[2]
    run.choose(2)
    assert newcomer in run.ship.own_crew
    assert leaving not in run.ship.own_crew
    assert len(run.ship.own_crew) == 8


def test_newcomer_can_be_refused() -> None:
    run = full_run()
    before, scrap = run.ship.own_crew, run.ship.res.scrap
    run.start_event("escape_pod")
    run.choose(0)
    run.choose(0)
    run.choose(8)
    assert run.ship.own_crew == before
    assert run.ship.res.scrap == scrap + 15


def test_slave_trader_buys_sells_and_can_be_raided() -> None:
    run = Run("feierabend", seed=2)
    run.ship.res.scrap = 200
    run.start_event("slaver_market")
    run.choose(0)
    run.choose(0)
    assert len(run.ship.own_crew) == 4
    assert run.ship.res.scrap < 200
    run.choose(0)
    run.choose(1)
    sold, scrap = run.ship.own_crew[0], run.ship.res.scrap
    run.choose(0)
    assert sold not in run.ship.own_crew
    assert run.ship.res.scrap > scrap
    run.choose(0)
    run.choose(2)
    run.choose(0)
    assert run.battle.enemy.definition.id == "slaver"
    run.battle.enemy.crew = []
    run.update(0.05)
    assert sold in run.ship.own_crew
    assert len(run.ship.own_crew) == 5


def test_last_crew_member_cannot_be_sold() -> None:
    run = Run("feierabend", seed=2)
    run.ship.crew = run.ship.crew[:1]
    run.start_event("slaver_market")
    run.choose(1)
    assert len(run.view.choices) == 1


def test_supplies_can_be_sold_without_profit() -> None:
    run = Run("feierabend", seed=1)
    shop = make_shop(run.ship, 2, random.Random(1))
    for kind in ("fuel", "missiles", "parts"):
        run.ship.res.scrap = 50
        assert buy_supply(run.ship, shop, kind) is None
        assert sell_supply(run.ship, shop, kind) is None
        assert run.ship.res.scrap < 50
    run.ship.res.missiles = 0
    assert sell_supply(run.ship, shop, "missiles")


def test_last_ship_needs_victories_with_three_ships(tmp_path) -> None:
    profile = Profile(tmp_path)
    for i, ship in enumerate(("feierabend", "feierabend_b", "toastmaster", "lichtblick")):
        assert "amtsschimmel" not in profile.unlocked, i
        run = Run(ship, seed=i)
        run.over = "victory"
        run._check_unlocks()
        profile.finish_run(run)
    assert "amtsschimmel" in Profile(tmp_path).unlocked
    assert "leisetreter" in profile.unlocked
    profile.lock_ships()
    assert Profile(tmp_path).unlocked == {"feierabend"}
    assert Profile(tmp_path).scores


def test_victories_of_old_profiles_count(tmp_path) -> None:
    score = {"score": 1, "ship": PLAYER_SHIPS["feierabend"].name, "victory": True}
    old = {"scores": [score], "unlocked": ["amtsschimmel"]}
    (tmp_path / "profile.json").write_text(json.dumps(old), encoding="utf-8")
    profile = Profile(tmp_path)
    assert profile.winners == {"feierabend"}
    assert "amtsschimmel" in profile.unlocked  # earned under the old rules
