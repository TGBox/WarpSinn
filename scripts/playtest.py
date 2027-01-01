"""Simulates complete campaigns with a simple bot to check the balance.

Usage: uv run python -m scripts.playtest --runs 20 --difficulty 1 [--ship feierabend]
"""

from __future__ import annotations

import argparse
import statistics
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from typing import Any

from src.core import shop as trade
from src.core.run import Run, View
from src.core.ship import Weapon
from src.core.starmap import Beacon
from src.data.ships import HANGAR_ORDER, PLAYER_SHIPS
from src.data.systems import MAIN_SYSTEMS, reactor_cost, upgrade_cost
from src.data.weapons import WEAPONS, WeaponDef

STEP = 0.1
PLAN = (
    ("shields", 4),
    ("engines", 3),
    ("weapons", 4),
    ("shields", 5),
    ("weapons", 5),
    ("engines", 4),
    ("shields", 6),
    ("weapons", 6),
    ("engines", 5),
    ("doors", 2),
    ("pilot", 2),
    ("shields", 8),
    ("weapons", 8),
    ("engines", 8),
)


def rate(gun: WeaponDef) -> float:
    """Rough worth of a gun per bar of power."""
    if gun.kind == "bomb" or not (gun.damage or gun.ion):
        return 0.0
    factor = {"laser": 1.0, "flak": 0.9, "ion": 0.5, "beam": 1.6, "missile": 0.6}[gun.kind]
    worth = max(gun.damage, 0.8) * gun.shots * max(1, gun.charges)
    return factor * worth / gun.cooldown / gun.power**0.6


def view_asks_for_bed(view: View) -> bool:
    """The bot keeps its crew when somebody new would replace a member."""
    return any("refuse" in o.effects for c in view.choices for o in c.outcomes)


class Bot:
    """Plays one campaign the way a player with some experience would."""

    def __init__(self, ship: str, difficulty: int, seed: int) -> None:
        self.run = Run(ship, difficulty, seed)
        self.fight_time = 0.0
        self.boarders: list[Any] = []
        self.fights: list[tuple[int, float, int, str]] = []

    def play(self) -> dict[str, Any]:
        run = self.run
        for _ in range(400):
            if run.over:
                break
            self.answer()
            if run.over:
                break
            if run.in_fight:
                self.fight()
                continue
            self.recover()
            if run.view or run.in_fight or run.over:
                continue
            self.spend()
            self.travel()
        enemy = run.battle.enemy
        return {
            "sector": run.sector_index,
            "won": run.over == "victory",
            "score": run.score,
            "jumps": run.tally.jumps,
            "kills": run.tally.ships_destroyed,
            "scrap": run.tally.scrap_total,
            "phase": run.boss_phase,
            "fights": self.fights,
            "killer": enemy.definition.id if enemy else run.epilogue[:40],
            "end": run.over or "stuck",
        }

    def answer(self) -> None:
        run = self.run
        while run.view and not run.over:
            choices = run.view.choices
            allowed = [
                i
                for i, c in enumerate(choices)
                if run.meets(c.req) and not any("slaver" in o.effects for o in c.outcomes)
            ]  # haggling with slave traders could go on forever
            if view_asks_for_bed(run.view):
                run.choose(len(choices) - 1)
                continue
            special = [i for i in allowed if run.is_special(choices[i])]
            run.choose((special or allowed)[0] if special or allowed else 0)

    def recover(self) -> None:
        """Repairs, heals and refills between two jumps."""
        run = self.run
        if any(c.hp < c.max_hp * 0.8 for c in run.ship.own_crew) and "medbay" in run.ship.systems:
            while run.ship.effective("medbay") < 1 and (
                run.ship.add_power("medbay") or run.ship.remove_power("engines")
            ):
                pass
        for _ in range(900):
            if run.view or run.over or run.in_fight:
                return
            self.command_crew()
            run.update(STEP)
            run.collect()
            ship = run.ship
            clean = not any(s.damage for s in ship.systems.values()) and not any(
                r.fires or r.breaches for r in ship.layout.rooms
            )
            healthy = not ship.effective("medbay") or all(
                c.hp > c.max_hp * 0.8 for c in ship.own_crew
            )
            if clean and healthy and run.can_jump and ship.oxygen_average > 80:
                return

    def spend(self) -> None:
        run, ship = self.run, self.run.ship
        if run.shop:
            self.buy(run.shop)
        reserve = 10 + 4 * max(0, 18 - ship.hull)
        for _ in range(12):
            goal = next(((s, n) for s, n in PLAN if s in ship.systems and ship.level(s) < n), None)
            needed = sum(
                s.level for s in ship.systems.values() if s.id in MAIN_SYSTEMS and s.id != "medbay"
            )
            cost = reactor_cost(ship.reactor)
            if ship.reactor < needed and cost:
                if ship.res.scrap < cost + reserve:
                    break
                trade.upgrade_reactor(ship)
            elif (
                goal
                and (price := upgrade_cost(goal[0], ship.level(goal[0])))
                and ship.res.scrap >= price + reserve
            ):
                trade.upgrade_system(ship, goal[0])
            else:
                break
        self.arrange_weapons()
        ship.default_power()
        self.power_best_gun()

    def power_best_gun(self) -> None:
        """Guns win fights: takes power from less urgent systems if the best one is dark."""
        ship = self.run.ship
        for weapon in ship.weapons[:1]:
            for system in ("medbay", "engines", "shields") * 2:
                if weapon.powered or ship.toggle_weapon(weapon):
                    break
                if system in ship.systems:
                    ship.remove_power(system)

    def arrange_weapons(self) -> None:
        """Mounts the guns with the best damage for the available power, sells what is left over."""
        run, ship = self.run, self.run.ship
        for weapon in ship.weapons:
            if weapon.powered:
                ship.toggle_weapon(weapon)
        spare = [Weapon(WEAPONS[i]) for i in run.cargo if i in WEAPONS]
        ranked = sorted(ship.weapons + spare, key=lambda w: -rate(w.definition))
        chosen: list[Weapon] = []
        free = ship.level("weapons")
        ammo = 0
        for weapon in ranked:
            gun = weapon.definition
            needs_ammo = gun.kind in ("missile", "bomb")
            if gun.power <= free and rate(gun) > 0 and len(chosen) < ship.definition.weapon_slots:
                if needs_ammo and (ammo or not ship.res.missiles):
                    continue
                ammo += needs_ammo
                chosen.append(weapon)
                free -= gun.power
        rest = [w for w in ranked if w not in chosen]
        while rest and len(chosen) < ship.definition.weapon_slots:
            chosen.append(rest.pop(0))
        ship.weapons[:] = chosen
        run.cargo[:] = [i for i in run.cargo if i not in WEAPONS] + [w.definition.id for w in rest]
        if run.shop:
            for item in list(run.cargo):
                run.cargo.remove(item)
                kind = "weapon" if item in WEAPONS else "drone"
                ship.res.scrap += trade.sell_value(kind, item)

    def buy(self, shop: dict[str, Any]) -> None:
        run, ship = self.run, self.run.ship
        if ship.hull < ship.hull_max * 0.75:
            trade.repair(ship, shop, ship.hull_max - ship.hull)
        while ship.res.fuel < 8 and trade.buy_supply(ship, shop, "fuel") is None:
            pass
        while (
            ship.res.missiles < 6
            and ship.res.scrap > 60
            and trade.buy_supply(ship, shop, "missiles") is None
        ):
            pass
        for index, item in enumerate(shop["items"]):
            if item["kind"] == "weapon":
                weapon = WEAPONS[item["id"]]
                used = sum(w.definition.power for w in ship.weapons)
                weakest = min((rate(w.definition) for w in ship.weapons), default=0)
                if (
                    rate(weapon) > weakest * 1.2
                    and weapon.power <= ship.level("weapons")
                    and used + weapon.power <= ship.level("weapons") + 3
                ):
                    trade.buy_item(ship, run.cargo, shop, index, run.rng)
            elif item["kind"] == "crew" and len(ship.own_crew) < 5:
                trade.buy_item(ship, run.cargo, shop, index, run.rng)

    def travel(self) -> None:
        run = self.run
        star_map = run.star_map
        if run.at_exit:
            run.enter_sector(run.sector_options()[0])
            return
        if run.ship.res.fuel <= 0:
            run.wait()
            return
        options = star_map.neighbours()
        if run.sector.kind == "final":
            goal = run.boss_at if run.boss_at is not None else star_map.exit
            route = star_map.route(star_map.current, goal)
            run.jump(route[0] if route else options[0].id)
            return

        def rating(beacon: Beacon) -> float:
            left = star_map.distance(beacon.id, star_map.exit)
            reach = star_map.fleet + 0.088 * (left + 1)
            value = 0.0 if beacon.visited else 3.0
            value += (
                4
                if beacon.kind == "store"
                and not beacon.visited
                and (run.ship.res.scrap > 50 or run.ship.hull < 15)
                else 0
            )
            value -= 20 if beacon.x < star_map.fleet + 0.1 else 0
            value -= 15 if reach > star_map.beacons[star_map.exit].x and left > 1 else 0
            value -= left * (0.1 if star_map.fleet < 0.3 else 1.2)
            value -= 6 if beacon.kind == "exit" and star_map.fleet < 0.5 else 0
            return value

        run.jump(max(options, key=rating).id)

    # -------------------------------------------------------------------- fight
    def command_crew(self) -> None:
        ship = self.run.ship
        fighting = (
            self.boarders if self.run.in_fight and self.run.ship.effective("teleporter") else []
        )
        crew = [
            c
            for c in ship.own_crew
            if c.aboard == "player" and (c not in fighting or c.hp < c.max_hp * 0.75)
        ]
        jobs = [
            r
            for r in ship.layout.rooms
            if r.fires or r.breaches or ((s := ship.system_in(r)) and s.damage)
        ]
        priority = {"oxygen": 0, "shields": 1, "weapons": 2, "pilot": 3, "engines": 4}
        jobs.sort(key=lambda r: priority.get(r.system or "", 9))
        intruders = [
            r for r in ship.layout.rooms if any(c.side == "enemy" for c in ship.crew_in(r.id))
        ]
        busy = 0
        for member in reversed(crew):
            room = ship.room_at(member.cell)
            if (
                member.hp < member.max_hp * (0.3 if self.run.in_fight else 0.8)
                and (bay := ship.layout.room_of("medbay"))
                and ship.level("medbay")
            ):
                if room is not bay:
                    ship.order_move(member, bay.id)
                continue
            if member.hp < member.max_hp and room.system == "medbay":
                continue
            goal = (intruders * 3 + jobs)[busy : busy + 1]
            pilot = (
                not intruders and member.station and ship.room_at(member.station).system == "pilot"
            )
            if goal and not (pilot and len(crew) > 1 and self.run.in_fight):
                busy += 1
                if room is not goal[0] and member.target is None:
                    ship.order_move(member, goal[0].id)
            elif member.station and member.cell != member.station and member.target is None:
                ship.order_move(member, ship.room_at(member.station).id)

    def fight(self) -> None:
        run, ship, battle = self.run, self.run.ship, self.run.battle
        enemy = battle.enemy
        hull, time = ship.hull, 0.0
        while run.in_fight and not run.over and time < 400:
            self.answer()
            if not run.in_fight or enemy is None:
                break
            if round(time / STEP) % 5 == 0:
                self.command_crew()
                self.board()
                self.aim()
                for system in ("cloaking", "battery"):
                    if system in ship.systems and battle.can_use("player", system) is None:
                        battle.use_cloak("player") if system == "cloaking" else battle.use_battery(
                            "player"
                        )
                for slot, drone in enumerate(ship.drones):
                    if (
                        not drone.deployed
                        and ship.res.drone_parts
                        and ship.power_free >= drone.definition.power
                    ):
                        battle.deploy_drone("player", slot)
            if (
                ship.hull < ship.hull_max * 0.35
                and run.can_jump
                and ship.res.fuel
                and not run.boss_active
            ):
                safe = [
                    b for b in run.star_map.neighbours() if not run.star_map.overrun(b)
                ] or run.star_map.neighbours()
                run.jump(safe[0].id)
                break
            run.update(STEP)
            run.collect()
            time += STEP
        if enemy:
            self.fights.append(
                (run.sector_index, round(time), hull - ship.hull, enemy.definition.id)
            )
        if time >= 400:
            if run.can_jump and ship.res.fuel:
                run.jump(run.star_map.neighbours()[0].id)
            else:
                run.give_up()

    def board(self) -> None:
        """Sends the two best fighters over and fetches them when they are hurt."""
        ship, battle = self.run.ship, self.run.battle
        enemy, pad = battle.enemy, ship.layout.room_of("teleporter")
        if (
            enemy is None
            or pad is None
            or battle.can_use("player", "teleporter")
            or enemy.automated
        ):
            return
        away = [c for c in enemy.crew if c.side == "player" and not c.from_drone]
        hurt = [c for c in away if c.hp < c.max_hp * 0.4]
        if away:
            if hurt or enemy.hull <= 3:
                battle.teleport_back("player", enemy.room_at((hurt or away)[0].cell).id)
            return
        team = sorted(
            (c for c in ship.own_crew if c.hp > c.max_hp * 0.75),
            key=lambda c: -c.species.combat * c.max_hp,
        )[:2]
        if len(team) < 2 or len(ship.own_crew) < 3:
            return
        self.boarders = team
        waiting = [c for c in team if ship.room_at(c.cell) is pad and not c.path]
        if len(waiting) == 2:
            goal = enemy.layout.room_of("weapons") or enemy.layout.rooms[0]
            battle.teleport_out("player", goal.id)
            return
        for member in team:
            if ship.room_at(member.cell) is not pad and member.target is None:
                ship.order_move(member, pad.id)

    def aim(self) -> None:
        """Fires a common volley at shields first, then at weapons."""
        ship, enemy = self.run.ship, self.run.battle.enemy
        if enemy is None:
            return
        volley = sum(
            w.definition.shots
            for w in ship.weapons
            if w.powered and w.definition.damage and not w.definition.ammo
        )
        hard = volley <= enemy.shield_max + 1 or self.run.boss_active
        guns = [
            w
            for w in ship.weapons
            if w.powered and (not w.definition.ammo or (ship.res.missiles and hard))
        ]
        together = all(
            w.stored >= w.definition.charges
            for w in guns
            if w.definition.kind not in ("beam", "ion")
        )
        order = (
            ["shields", "weapons", "pilot", "engines"]
            if enemy.shield_max >= 2
            else ["weapons", "shields", "pilot"]
        )
        rooms = [
            r
            for name in order
            if (r := enemy.layout.room_of(name))
            and (s := enemy.systems.get(name))
            and s.damage < s.level
        ]
        for slot, weapon in enumerate(ship.weapons):
            weapon.autofire = False
            if weapon not in guns:
                continue
            near = [
                r
                for r in [*rooms, *enemy.layout.rooms]
                if self.run.battle.in_reach(weapon.definition, enemy, r.center)
            ]
            room = near[0]
            if weapon.definition.kind == "beam":
                if weapon.ready and enemy.shields <= weapon.definition.damage - 1:
                    a = near[-1].center
                    b = max(
                        (r.center for r in enemy.layout.rooms),
                        key=lambda c: abs(c[0] - a[0]) + abs(c[1] - a[1]),
                    )
                    weapon.beam = (a, b)
                    self.run.battle.fire("player", slot)
            elif together or weapon.definition.kind == "ion":
                weapon.target_room = room.id
                self.run.battle.fire("player", slot)


def simulate(job: tuple[str, int, int]) -> dict[str, Any]:
    return Bot(*job).play()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=20)
    parser.add_argument("--difficulty", type=int, default=1)
    parser.add_argument("--ship", default="feierabend", help="ship id or 'all'")
    parser.add_argument("--workers", type=int, default=4)
    options = parser.parse_args()
    ships = (
        list(PLAYER_SHIPS)
        if options.ship == "all"
        else HANGAR_ORDER
        if options.ship == "a"
        else [options.ship]
    )
    with ProcessPoolExecutor(options.workers) as pool:
        for ship in ships:
            results = list(
                pool.map(
                    simulate, [(ship, options.difficulty, seed) for seed in range(options.runs)]
                )
            )
            report(ship, results)


def report(ship: str, results: list[dict[str, Any]]) -> None:
    mean = lambda key: statistics.mean(r[key] for r in results)
    reached = Counter(r["sector"] for r in results)
    print(
        f"{ship}: wins {sum(r['won'] for r in results)}/{len(results)}, sector {mean('sector'):.1f}, score {mean('score'):.0f}, "
        f"jumps {mean('jumps'):.0f}, kills {mean('kills'):.0f}, scrap {mean('scrap'):.0f}, ends {dict(Counter(r['end'] for r in results))}"
    )
    print("  reached:", " ".join(f"S{s}:{reached[s]}" for s in sorted(reached)))
    fights = [f for r in results for f in r["fights"]]
    for sector in sorted({f[0] for f in fights}):
        rows = [f for f in fights if f[0] == sector]
        print(
            f"  sector {sector}: {len(rows)} fights, {statistics.mean(f[1] for f in rows):.0f} s, hull -{statistics.mean(f[2] for f in rows):.1f}"
        )
    print("  killers:", Counter(r["killer"] for r in results if not r["won"]).most_common(6))


if __name__ == "__main__":
    main()
