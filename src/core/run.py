"""One campaign from the first jump to victory or a memorial plaque."""

from __future__ import annotations

import random
import re
from dataclasses import dataclass, field, replace
from typing import Any

from src.core.ai import EnemyAI
from src.core.battle import Battle
from src.core.crew import Crew, hire
from src.core.encounters import build_enemy, build_guard, pick_enemy
from src.core.event_defs import Choice, Event, Outcome, opt, out
from src.core.ship import Drone, Ship, System, Tally, Weapon
from src.core.shop import (
    MAX_CREW,
    add_augment,
    add_crew,
    add_drone,
    add_weapon,
    crew_value,
    make_shop,
    price,
    roll_item,
)
from src.core.starmap import Beacon, StarMap, generate, generate_final, open_with_fight
from src.data import events_fights as fights
from src.data.events_general import EVENTS as GENERAL
from src.data.events_species import EVENTS as SPECIAL
from src.data.gear import AUGMENTS, DRONES
from src.data.lexicon import CONTEXT, FACTION_LORE, POD_SURVIVAL, faction_context
from src.data.sectors import DEFEATS, FINAL_SECTOR, SECTORS, VICTORY, SectorDef
from src.data.ships import BOSS, ENEMIES, GUARDS, PLAYER_SHIPS, SLAVER
from src.data.species import FEMININE_NAMES, PLAYABLE, SPECIES
from src.data.systems import SYSTEMS
from src.data.weapons import WEAPONS

EVENTS: dict[str, Event] = {e.id: e for e in [*GENERAL, *SPECIAL, *fights.QUESTS, *fights.MISC]}
SCRAP_TIERS = {
    "low": (10, 16, 2.0),
    "med": (20, 30, 3.6),
    "high": (32, 44, 4.5),
    "huge": (55, 75, 6.5),
}
START_SCRAP = (30, 15, 5)
START_FUEL = 16
BOSS_MOVE_EVERY = 3
BOSS_SIEGE_JUMPS = 4
BOSS_RETREAT = 2  # jumps the flagship gets away after a lost phase
GUARDED_SECTORS = (2, 5)  # their exits are held by a guardian


@dataclass
class View:
    """What the event window currently shows."""

    text: str
    choices: list[Choice]
    title: str = ""
    portrait: str = ""
    results: list[str] = field(default_factory=list)
    context: str = ""  # plain explanation of the situation
    newcomer: Crew | None = None  # introduced with species and abilities


def by_gender(text: str, member: Crew | None) -> str:
    """Resolves '{er|sie}' to the form that suits the new crew member."""
    feminine = member is not None and member.name in FEMININE_NAMES
    return re.sub(r"\{([^|{}]*)\|([^|{}]*)\}", lambda m: m[2 if feminine else 1], text)


class Run:
    """Campaign state machine. The interface reads ``view``, ``battle`` and ``over``."""

    def __init__(self, ship_id: str, difficulty: int = 1, seed: int | None = None) -> None:
        self.seed = seed if seed is not None else random.SystemRandom().randrange(1 << 30)
        self.rng = random.Random(self.seed)
        self.difficulty = difficulty
        self.ship = Ship(PLAYER_SHIPS[ship_id], "player", self.rng)
        self.ship.res.scrap = START_SCRAP[difficulty]
        self.ship.res.fuel = START_FUEL
        self.cargo: list[str] = []
        self.sector_index = 1
        self.sector_id = "suburb"
        self.sector_path = ["suburb"]
        self.star_map = generate(self.sector, self.rng)
        open_with_fight(self.star_map, self.rng)
        self.tally = Tally()
        self.seen: set[str] = set()
        self.pending_quests: list[str] = []
        self.boss_phase = 0
        self.boss_at: int | None = None
        self.boss_siege = 0
        self.boss_clock = 0
        self._newcomer: Crew | None = None
        self._applicants: list[tuple[Crew, int]] = []  # waiting for a bed, scrap if refused
        self._captives: list[Crew] = []  # on board of a slave trader
        self._captives_shown = False
        self._event_id = ""
        self.view: View | None = None
        self.battle = Battle(self.ship, None, self.rng)
        self.ai: EnemyAI | None = None
        self.over: str | None = None  # dead or victory
        self.epilogue = ""
        self.unlocked: list[str] = []
        self.awards: list[str] = []
        self.sector_choice = False
        self._win_outcome: Outcome | None = None
        self._queued: dict[str, Any] | None = None
        self._surrender_done = False
        self._enemy_flees = False
        self._reward_factor = 1.0
        self._fight_done = True
        self._hull_before = self.ship.hull

    # ------------------------------------------------------------------- basics
    @property
    def sector(self) -> SectorDef:
        return SECTORS[self.sector_id]

    @property
    def in_fight(self) -> bool:
        return self.battle.active

    @property
    def shop(self) -> dict[str, Any] | None:
        beacon = self.star_map.beacon()
        return beacon.shop if beacon.kind == "store" else None

    @property
    def can_jump(self) -> bool:
        return self.ship.jump_charge >= 1.0 and self.view is None and self.over is None

    @property
    def score(self) -> int:
        t = self.tally
        base = t.scrap_total + t.ships_destroyed * 20 + t.jumps * 10 + (self.sector_index - 1) * 150
        base += 1000 if self.over == "victory" else 0
        return round(base * (0.75, 1.0, 1.35)[self.difficulty])

    def count(self, key: str) -> None:
        """Counts something noteworthy for ship unlocks and awards."""
        self.tally.extra[key] = self.tally.extra.get(key, 0) + 1

    # ------------------------------------------------------------------- travel
    def jump(self, beacon_id: int) -> bool:
        """Travels to a neighbouring beacon."""
        if not self.can_jump or beacon_id not in self.star_map.beacon().links:
            return False
        if self.ship.res.fuel <= 0:
            return False
        if self.in_fight:
            self.tally.escapes += 1
            self._check_unlocks()
        self._leave_battle()
        if self.rng.random() >= self.ship.augment("fuel_save"):
            self.ship.res.fuel -= 1
        self.tally.jumps += 1
        if self.sector.kind != "final":
            self.star_map.advance_fleet(self.sector)
        elif beacon_id != self.boss_at:  # the flagship cannot slip away from under a jump
            self._move_boss()
            if self.over:
                return True
        self.star_map.current = beacon_id
        self.ship.situation_bark("jump", 0.5)
        self._arrive()
        return True

    def wait(self) -> None:
        """Waits at a beacon while the fleet closes in. Used when fuel has run out."""
        if self.in_fight or self.view or self.over:
            return
        if self.ship.res.fuel <= 0:
            self.count("stranded")
        if self.sector.kind == "final":
            self._move_boss()
        else:
            self.star_map.advance_fleet(self.sector)
        if self.over:
            return
        if self.star_map.overrun(self.star_map.beacon()):
            self._fleet_fight()
            return
        if self.rng.random() < 0.55:
            self.view = View(
                (
                    "Du setzt einen Notruf ab. Ein Frachter hält an, zapft sich zwei Fässer ab und sagt: "
                    "»Beim Letzten bin ich nicht rangegangen.« Er klingt, als träume er davon."
                ),
                [opt("Danke!", out("", fuel=self.rng.randint(2, 4)))],
            )
        elif self.rng.random() < 0.5:
            self._ambush()
        else:
            self.view = View(
                (
                    "Du wartest. Es wird kälter. In der Ferne geht ein Stern aus. Jemand macht einen Strich "
                    "an die Wand."
                ),
                [opt("Weiter warten.", out(""))],
            )

    def _leave_battle(self) -> None:
        self.battle.result = self.battle.result or "escaped"
        if self.battle.enemy:
            for member in [
                c for c in self.battle.enemy.crew if c.side == "player" and not c.from_drone
            ]:
                self.tally.crew_lost += 1
                self.battle.enemy.crew.remove(member)
        self.battle.finish()
        self.ship.power_limit = None
        self.battle = Battle(self.ship, None, self.rng)
        self.ai = None

    def _arrive(self) -> None:
        beacon = self.star_map.beacon()
        first = not beacon.visited
        beacon.visited = beacon.known = True
        if self.ship.augment("scan"):
            for other in self.star_map.neighbours():
                other.known = True
        if self.sector.kind == "final" and self.boss_at == beacon.id:
            self._boss_fight()
            return
        if beacon.guard:
            self._guard_fight()
            return
        if self.sector.kind != "final" and self.star_map.overrun(beacon):
            self._fleet_fight()
            return
        if beacon.kind == "exit" and first:
            self.view = View(
                (
                    "Das Sprungtor am Sektorrand. Jemand hat »Umkehren zwecklos« hineingeritzt, und darunter, "
                    "in anderer Schrift: »Stimmt«. Von hier aus kannst du über die Karte den Sektor wechseln."
                ),
                [opt("Alles klar.", out(""))],
            )
            return
        if beacon.event and first:
            self.start_event(beacon.event)
            return
        if not first:
            return
        if beacon.kind == "store":
            beacon.shop = make_shop(self.ship, self.sector_index, self.rng)
            self.view = View(
                f"Ein Laden! Über der Schleuse hängt ein Schild: »{beacon.shop['name']}«.",
                [opt("Eintreten.", out("", store=True)), opt("Später.", out(""))],
            )
        elif beacon.kind == "fight":
            self._fight_event()
        else:
            self._random_event(beacon)

    def _pool(self, kind: str) -> list[Event]:
        tags = set(self.sector.tags)
        return [
            e
            for e in EVENTS.values()
            if e.kind == kind
            and (not e.tags or tags & set(e.tags))
            and e.sectors[0] <= self.sector_index <= e.sectors[1]
        ]

    def _random_event(self, beacon: Beacon) -> None:
        kind = beacon.kind
        if kind == "hazard":
            matching = [
                e
                for e in self._pool("hazard")
                if any(
                    o.effects.get("hazard") == beacon.hazard for c in e.choices for o in c.outcomes
                )
            ]
            self.start_event(self.rng.choice(matching or self._pool("hazard")).id)
            return
        options = self._pool(kind) or self._pool("neutral")
        fresh = [e for e in options if e.id not in self.seen]
        if not fresh:
            fresh = self._pool("neutral") if kind != "empty" else options
            fresh = [e for e in fresh if e.id not in self.seen] or options
        weights = [e.weight * (2.5 if e.tags else 1.0) for e in fresh]
        self.start_event(self.rng.choices(fresh, weights)[0].id)

    def start_event(self, event_id: str) -> None:
        event = EVENTS[event_id]
        self.seen.add(event_id)
        self.tally.events += 1
        self._event_id = event_id
        self._captives, self._captives_shown = [], False
        self.view = View(
            event.text,
            self.visible(event.choices),
            event.title,
            event.portrait,
            context=CONTEXT.get(event_id, ""),
        )

    # ------------------------------------------------------------------- choices
    def visible(self, choices: tuple[Choice, ...] | list[Choice]) -> list[Choice]:
        """Hides special options whose requirement is not met."""
        return [c for c in choices if not self.is_special(c) or self.meets(c.req)]

    @staticmethod
    def is_special(choice: Choice) -> bool:
        return choice.req.split(":")[0] in ("crew", "system", "augment", "weapon", "drone")

    def meets(self, requirement: str) -> bool:
        if not requirement:
            return True
        kind, _, rest = requirement.partition(":")
        name, _, amount = rest.partition(":")
        if kind == "crew":
            return any(c.species_id == name for c in self.ship.own_crew)
        if kind == "system":
            return self.ship.level(name) >= int(amount or 1)
        if kind == "augment":
            return name in self.ship.augments
        if kind == "weapon":
            return any(w.definition.kind == name for w in self.ship.weapons)
        if kind == "drone":
            return any(d.definition.kind == name for d in self.ship.drones)
        have = {
            "scrap": self.ship.res.scrap,
            "fuel": self.ship.res.fuel,
            "missiles": self.ship.res.missiles,
            "parts": self.ship.res.drone_parts,
        }
        return have[kind] >= int(name)

    def requirement_label(self, choice: Choice) -> str:
        """Short label such as 'Krabblonier' or 'Hacking'."""
        kind, _, rest = choice.req.partition(":")
        name = rest.partition(":")[0]
        if kind == "crew":
            return SPECIES[name].name
        if kind == "system":
            return SYSTEMS[name].name
        if kind == "augment":
            return AUGMENTS[name].name
        return ""

    def choose(self, index: int) -> None:
        """Picks an answer in the current event window."""
        if self.view is None or not 0 <= index < len(self.view.choices):
            return
        choice = self.view.choices[index]
        if not self.meets(choice.req):
            return
        if self.is_special(choice):
            self.count("special")
        outcome = self.rng.choices(choice.outcomes, [o.weight for o in choice.outcomes])[0]
        title, portrait = self.view.title, self.view.portrait
        self.view = None
        if self._queued is not None and not outcome.effects and not outcome.text:
            queued, self._queued = self._queued, None
            self._start_fight(**queued)
            return
        self.resolve(outcome, title, portrait)
        if self.view is None:
            self._ask_for_bed()

    def resolve(self, outcome: Outcome, title: str = "", portrait: str = "") -> None:
        """Applies an outcome and shows its text."""
        self._newcomer = None
        results = self.apply(outcome.effects)
        if self.over:
            return
        if self._queued is not None and not outcome.text:
            queued, self._queued = self._queued, None
            self._start_fight(**queued)
            return
        text, context = by_gender(outcome.text, self._newcomer), ""
        if self._newcomer and self._event_id == "escape_pod":
            context = POD_SURVIVAL[self._newcomer.species_id]
        if outcome.choices:
            choices = self.visible(outcome.choices)
        elif text or results:
            label = "Zu den Waffen!" if self._queued is not None else "Weiter."
            choices = [opt(label, out(""))]
        else:
            return
        self.view = View(text, choices, title, portrait, results, context, self._introduced)

    def apply(self, effects: dict[str, Any]) -> list[str]:
        """Interprets effect data. Returns human readable result lines."""
        lines: list[str] = []
        for key, value in effects.items():
            handler = getattr(self, "_fx_" + key, None)
            if handler is None:
                if key not in ("hazard", "win"):
                    raise KeyError(f"unknown effect {key}")
                continue
            if key == "fight":
                handler(value, effects)
            else:
                text = handler(value)
                if text:
                    lines.append(text)
        return lines

    def scrap_amount(self, tier: str) -> int:
        low, high, per_sector = SCRAP_TIERS[tier]
        factor = (1.25, 1.0, 0.88)[self.difficulty]
        return round((self.rng.randint(low, high) + per_sector * self.sector_index) * factor)

    def gain_scrap(self, amount: int) -> int:
        if amount > 0:
            amount = round(amount * (1 + self.ship.augment("scrap")))
            self.tally.scrap_total += amount
            if self.ship.augment("repair_arm") and self.ship.hull < self.ship.hull_max:
                self.ship.hull += 1
                amount = max(1, amount - 2)
        self.ship.res.scrap = max(0, self.ship.res.scrap + amount)
        return amount

    def _fx_scrap(self, value: int | str) -> str:
        amount = self.scrap_amount(value) if isinstance(value, str) else value
        amount = self.gain_scrap(amount)
        return f"{amount:+d} Schrott"

    def _supply(self, attribute: str, value: int, label: str) -> str:
        current = getattr(self.ship.res, attribute)
        value = max(value, -current)
        setattr(self.ship.res, attribute, current + value)
        return f"{value:+d} {label}" if value else ""

    def _fx_fuel(self, value: int) -> str:
        return self._supply("fuel", value, "Treibstoff")

    def _fx_missiles(self, value: int) -> str:
        return self._supply("missiles", value, "Raketen")

    def _fx_parts(self, value: int) -> str:
        return self._supply("drone_parts", value, "Drohnenteile")

    def _fx_hull(self, value: int) -> str:
        before = self.ship.hull
        self.ship.hull = min(self.ship.hull_max, before + value)
        if self.ship.hull <= 0:
            self._game_over("Die Hülle gibt nach. Es wird sehr schnell sehr still.")
        change = self.ship.hull - before
        return f"{change:+d} Hülle" if change else ""

    def _fx_heal(self, value: float) -> str:
        for member in self.ship.own_crew:
            self.ship.hurt(member, -value)
        return "Besatzung geheilt"

    def _fx_hurt(self, value: float) -> str:
        member = self.rng.choice(self.ship.own_crew)
        member.hp = max(5.0, member.hp - value)
        return f"{member.name} wurde verletzt"

    def _fx_crew(self, species: str) -> str:
        """``species`` may end in ':m' when the event text speaks of a man."""
        species, _, form = species.partition(":")
        if species == "random":
            species = self.rng.choice(PLAYABLE)
        member = hire(species, self.rng, {c.name for c in self.ship.crew}, masculine=form == "m")
        self._newcomer = member
        return self._welcome(member, 15)

    # ------------------------------------------------------- full ship, slave traders
    @property
    def _introduced(self) -> Crew | None:
        """The newcomer, unless somebody has to leave first. That window introduces them."""
        return None if self._applicants else self._newcomer

    def _welcome(self, member: Crew, compensation: int) -> str:
        """Takes somebody aboard, or lets the player decide who leaves when all beds are taken."""
        self._newcomer = member
        if not add_crew(self.ship, member):
            self._applicants.append((member, compensation))
            return f"Kein Bett frei für {member.name}. Gleich entscheidest du, wer bleibt"
        self.tally.crew_hired += 1
        return f"Neu an Bord: {member.name} ({member.species.name})"

    def _ask_for_bed(self) -> None:
        """Opens the choice between the crew and somebody new."""
        if not self._applicants or self.over or self.in_fight:
            return
        member, compensation = self._applicants[0]
        if len(self.ship.own_crew) < MAX_CREW:  # somebody died in the meantime
            self._applicants.pop(0)
            line = self._welcome(member, compensation)
            self.view = View(
                "Ein Bett ist frei geworden. Gefragt wird nicht, wieso.",
                [opt("Willkommen an Bord.", out(""))],
                results=[line],
                newcomer=member,
            )
            return
        choices = [
            opt(
                f"{old.name} geht von Bord. ({old.summary()})",
                out(self.rng.choice(fights.FAREWELLS).format(old.name), swap=old),
            )
            for old in self.ship.own_crew
        ]
        choices.append(
            opt(
                f"{member.name} weiterziehen lassen. (+{compensation} Schrott)",
                out("", refuse=True),
            )
        )
        self.view = View(
            f"Alle {MAX_CREW} Betten sind belegt, und {member.name} steht mit Gepäck in der Schleuse. Wer geht?",
            choices,
            "Kein Bett frei",
            newcomer=member,
        )

    def _fx_swap(self, old: Crew) -> str:
        member, compensation = self._applicants.pop(0)
        self.ship.crew.remove(old)
        line = self._welcome(member, compensation)
        self._newcomer = None  # was introduced a moment ago
        return line

    def _fx_refuse(self, value: bool) -> str:
        member, compensation = self._applicants.pop(0)
        self.ship.res.scrap += compensation
        return f"{member.name} zieht weiter, +{compensation} Schrott"

    def buy_recruit(self, index: int) -> str | None:
        """Hires from the shop shelf although every bed is taken. Returns an error text."""
        assert self.shop is not None
        item = self.shop["items"][index]
        cost = price(self.ship, item["price"])
        if item["sold"]:
            return "Schon verkauft"
        if self.ship.res.scrap < cost:
            return "Zu wenig Schrott"
        self.ship.res.scrap -= cost
        item["sold"] = True
        self._applicants.append((Crew(item["name"], item["id"], "player"), cost))
        self._ask_for_bed()
        return None

    def _fx_slaver(self, mode: str) -> str:
        """Pages of a slave trader: 'menu', 'buy' or 'sell'."""
        event = EVENTS[self._event_id]
        taken = {c.name for c in self.ship.crew}
        while len(self._captives) < 3 and mode == "buy" and not self._captives_shown:
            captive = hire(self.rng.choice(PLAYABLE), self.rng, taken)
            taken.add(captive.name)
            captive.learn(self.rng.choice(["pilot", "engines", "repair", "combat"]), 15)
            self._captives.append(captive)
        back = opt("Zurück.", out("", slaver="menu"))
        again = [opt("Weiter verhandeln.", out("", slaver="menu")), opt("Weg hier.", out(""))]
        if mode == "menu":
            text, choices = event.text, self.visible(event.choices)
        elif mode == "buy":
            self._captives_shown = True
            text = fights.SLAVER_STOCK if self._captives else fights.SLAVER_EMPTY
            choices = [
                opt(
                    f"{c.name} freikaufen für {crew_value(c)} Schrott. ({c.summary()})",
                    out(fights.SLAVER_BOUGHT, 1, again, free=c),
                    req=f"scrap:{crew_value(c)}",
                )
                for c in self._captives
            ]
            choices.append(back)
        else:
            text = fights.SLAVER_OFFER
            crew = self.ship.own_crew
            choices = [
                opt(
                    f"{c.name} verkaufen für {crew_value(c) // 2} Schrott. ({c.summary()})",
                    out(fights.SLAVER_SOLD.format(c.name), 1, again, sell_crew=c),
                )
                for c in crew
                if len(crew) > 1
            ]
            choices.append(back)
        self.view = View(text, choices, event.title, event.portrait, context=CONTEXT[event.id])
        return ""

    def _fx_free(self, captive: Crew) -> str:
        cost = crew_value(captive)
        self.ship.res.scrap -= cost
        self._captives.remove(captive)
        return self._welcome(captive, cost)

    def _fx_sell_crew(self, member: Crew) -> str:
        amount = crew_value(member) // 2
        self.ship.crew.remove(member)
        self._captives.append(member)
        self.ship.res.scrap += amount
        self.count("crew_sold")
        return f"+{amount} Schrott, {member.name} ist nicht mehr dabei"

    def _fx_liberate(self, value: bool) -> str:
        """Survivors from the cells. A captured ship saves more of them than a wreck."""
        captured = self.battle.result == "crew_dead"
        number = 2 if captured else self.rng.choice([0, 1, 1, 2])
        taken = {c.name for c in self.ship.crew}
        # whoever was sold a moment ago sits closest to the door
        people = self._captives[::-1][:number]
        while len(people) < number:
            people.append(hire(self.rng.choice(PLAYABLE), self.rng, taken))
            taken.add(people[-1].name)
        self._captives = []
        for member in people:
            member.aboard = "player"
        if not people:
            return "Niemand in den Zellen hat überlebt"
        return ". ".join(self._welcome(member, 15) for member in people)

    def _fx_lose_crew(self, value: int) -> str:
        members = self.ship.own_crew
        if len(members) <= 1:
            return "Zum Glück ist niemand sonst da, der verloren gehen könnte"
        member = self.rng.choice(members)
        self.ship.crew.remove(member)
        self.tally.crew_lost += 1
        return f"{member.name} ist nicht mehr dabei"

    def _fx_item(self, value: str) -> str:
        return getattr(self, "_fx_" + self.rng.choice(["weapon", "weapon", "drone", "augment"]))(
            "random"
        )

    def _fx_weapon(self, value: str) -> str:
        item = roll_item("weapon", self.rng) if value == "random" else value
        return self._store(
            item, WEAPONS[item].name, add_weapon(self.ship, self.cargo, item), WEAPONS[item].cost
        )

    def _fx_drone(self, value: str) -> str:
        item = roll_item("drone", self.rng) if value == "random" else value
        return self._store(
            item, DRONES[item].name, add_drone(self.ship, self.cargo, item), DRONES[item].cost
        )

    def _fx_augment(self, value: str) -> str:
        item = (
            roll_item("augment", self.rng, set(self.ship.augments)) if value == "random" else value
        )
        return self._store(
            item, AUGMENTS[item].name, add_augment(self.ship, item), AUGMENTS[item].cost
        )

    def _store(self, item: str, name: str, stored: bool, cost: int) -> str:
        if stored:
            return f"Erhalten: {name}"
        amount = self.gain_scrap(cost // 2)
        return f"Kein Platz für {name}: verkauft für {amount} Schrott"

    def _fx_fleet(self, value: int) -> str:
        if self.sector.kind == "final":
            return ""
        self.star_map.advance_fleet(self.sector, value)
        return "Die ZOB-Flotte holt auf" if value > 0 else "Die ZOB-Flotte fällt zurück"

    def _fx_reveal(self, value: bool) -> str:
        for beacon in self.star_map.beacons:
            beacon.known = True
        return "Sternenkarte aufgedeckt"

    def _fx_damage(self, value: tuple[str, int]) -> str:
        system_id, amount = value
        room = self.ship.layout.room_of(system_id)
        if room and system_id in self.ship.systems:
            self.ship.damage_system(room, amount)
            return f"{SYSTEMS[system_id].name} beschädigt"
        return ""

    def _fx_fire(self, value: int) -> str:
        for _ in range(value):
            self.ship.start_fire(self.rng.choice(self.ship.layout.rooms))
        return "Feuer an Bord!"

    def _fx_breach(self, value: int) -> str:
        for _ in range(value):
            self.ship.start_breach(self.rng.choice(self.ship.layout.rooms))
        return "Hüllenbruch!"

    def _fx_xp(self, value: tuple[str, float]) -> str:
        skill, amount = value
        for member in self.ship.own_crew:
            member.learn(skill, amount)
        return "Die Besatzung hat etwas gelernt"

    def _fx_upgrade(self, value: str) -> str:
        options = [
            s
            for s in self.ship.systems.values()
            if s.level < s.definition.max_level and s.level < 6
        ]
        if value != "random":
            options = [s for s in options if s.id == value]
        if not options:
            return ""
        system = self.rng.choice(options)
        system.level += 1
        return f"{system.definition.name} auf Stufe {system.level}"

    def _fx_boarders(self, value: tuple[str, int]) -> str:
        species, number = value
        for _ in range(number):
            foe = hire(species, self.rng, side="enemy")
            foe.hp *= 0.8
            rooms = self.ship.layout.rooms[:]
            self.rng.shuffle(rooms)
            for room in rooms:
                if self.ship.place(foe, room.id):
                    break
        kind = SPECIES[species]
        return f"Eindringlinge an Bord: {number} {kind.name if number == 1 else kind.plural}!"

    def _fx_store(self, value: bool) -> str:
        return ""

    def _fx_quest(self, value: str) -> str:
        options = [
            b
            for b in self.star_map.beacons
            if not b.visited
            and b.kind not in ("exit", "store", "quest_goal")
            and b.x > self.star_map.fleet + 0.2
            and b.id != self.star_map.current
        ]
        if options:
            beacon = self.rng.choice(options)
            beacon.kind, beacon.event, beacon.known = "quest_goal", value, True
            return "Neues Ziel auf der Karte"
        self.pending_quests.append(value)
        return "Neues Ziel im nächsten Sektor"

    def _fx_fight(self, value: str, effects: dict[str, Any]) -> None:
        self._queued = {
            "faction": value,
            "hazard": effects.get("hazard"),
            "win": effects.get("win"),
        }

    # -------------------------------------------------------------------- fights
    def _fight_event(self) -> None:
        faction = self.rng.choice(self.sector.factions)
        definition = pick_enemy((faction,), self.sector_index, self.rng)
        text = self.rng.choice(fights.FIGHT_INTROS[definition.faction])
        name = definition.name
        if self.sector.kind == "final":
            name = f"Begleitschiff: {name}"
            text += f"\n\nDas ist nicht der Endboss. {self.boss_position()}"
        self._queued = None
        portrait = definition.crew[0] if definition.crew else ""
        context = faction_context(definition.faction)
        choices = [Choice("Kampfstationen!", (out("", fight=definition.id),))]
        if self.tally.jumps <= 1:  # the campaign opens with a fight, no way around it
            self.view = View(text, choices, name, portrait, context=context)
            return
        if self.ship.level("cloaking"):
            choices.append(
                Choice(
                    "Unsichtbar vorbeischleichen.",
                    (
                        out(
                            (
                                "Ihr gleitet lautlos vorbei. Durch das Fenster drüben sieht man jemanden Waffen putzen "
                                "und lächeln."
                            ),
                            3,
                        ),
                        out(
                            "Jemand niest. Im All hört das keiner, die Sensoren aber schon.",
                            1,
                            fight=definition.id,
                        ),
                    ),
                    "system:cloaking",
                )
            )
        if self.ship.res.scrap >= 25 and definition.faction in ("pirate", "clerk", "slime"):
            cost = 12 + 3 * self.sector_index
            choices.append(
                Choice(
                    f"Bestechen ({cost} Schrott).",
                    (
                        out(
                            "»Heute stirbt hier niemand. Schönes Leben noch, solange es dauert.«",
                            3,
                            scrap=-cost,
                        ),
                        out(
                            "»Danke! Den Rest holen wir aus dem Wrack.«",
                            1,
                            scrap=-cost,
                            fight=definition.id,
                        ),
                    ),
                    f"scrap:{cost}",
                )
            )
        same = next((c for c in self.ship.own_crew if c.species_id == definition.faction), None)
        if same and definition.faction != "human":
            choices.append(
                Choice(
                    f"{same.name} mit den Verwandten reden lassen.",
                    (
                        out(
                            "Man kennt sich. Man hat dieselben Leute begraben. Es gibt Treibstoff statt Tod.",
                            2,
                            fuel=2,
                            scrap="low",
                        ),
                        out(
                            "Man kennt sich. Es geht um eine alte Erbschaft. Sie laden durch.",
                            1,
                            fight=definition.id,
                        ),
                    ),
                    f"crew:{definition.faction}",
                )
            )
        self.view = View(text, choices, name, portrait, context=context)

    def _ambush(self) -> None:
        self._start_fight(self.rng.choice(self.sector.factions))

    def _fleet_fight(self) -> None:
        self._reward_factor = 0.0
        self._queued = {"faction": "zob", "hazard": None, "win": None, "elite": True}
        self.view = View(
            fights.FLEET_INTRO,
            [opt("Durchhalten!", out(""))],
            "Eingeholt!",
            "human",
            context=FACTION_LORE["fleet"],
        )

    def _start_fight(
        self,
        faction: str,
        hazard: str | None = None,
        win: Outcome | None = None,
        elite: bool = False,
    ) -> None:
        if faction == SLAVER.id:
            definition = SLAVER
        elif faction in ENEMIES:
            definition = ENEMIES[faction]
        elif faction == "any":
            definition = pick_enemy(self.sector.factions, self.sector_index, self.rng)
        else:
            definition = pick_enemy((faction,), self.sector_index, self.rng)
        enemy = build_enemy(
            definition, min(8, self.sector_index + (2 if elite else 0)), self.difficulty, self.rng
        )
        self._reward_factor = 0.0 if elite else 1.0
        self._win_outcome = win
        self._begin(enemy, hazard)
        if elite:
            self.battle.hazard = None

    def _begin(self, enemy: Ship, hazard: str | None) -> None:
        self.battle = Battle(self.ship, enemy, self.rng, hazard)
        self.ai = EnemyAI(
            self.battle, self.rng, 0.15 + 0.15 * self.difficulty + 0.045 * self.sector_index
        )
        self._surrender_done = False
        self._enemy_flees = False
        self._fight_done = False
        self._hull_before = self.ship.hull

    def update(self, dt: float) -> None:
        """Advances the simulation in real time."""
        if self.over:
            return
        self.battle.tick(dt)
        if self.battle.active and self.ai:
            self.ai.tick(dt)
            self._watch_fight()
        for notice in self.ship.notices:
            if notice.kind == "death" and notice.value:
                self.tally.crew_lost += 1
        if self.battle.enemy:
            for notice in self.battle.enemy.notices:
                if notice.kind == "death" and notice.value:
                    self.tally.crew_lost += 1
                if notice.kind == "suffocated" and not notice.value:
                    self.tally.suffocated += 1
        for notice in self.ship.notices:
            if notice.kind == "suffocated" and not notice.value:
                self.tally.suffocated += 1
        if self.battle.result and not self._fight_done:
            self._fight_done = True
            self._end_fight()
        elif (
            self.battle.result == "player_dead"
            or self.ship.hull <= 0
            or not (self.ship.own_crew or self.battle.active)
        ):
            self._game_over()

    def collect(self) -> tuple[list[Any], list[Any]]:
        """Hands all effects and notices to the interface and clears them."""
        notices = self.ship.notices + (self.battle.enemy.notices if self.battle.enemy else [])
        effects = self.battle.effects
        self.ship.notices = []
        if self.battle.enemy:
            self.battle.enemy.notices = []
        self.battle.effects = []
        return effects, notices

    def _watch_fight(self) -> None:
        """Lets losing enemies surrender or run."""
        enemy = self.battle.enemy
        if enemy and self.guard:
            self._guard_rage(enemy)
            return
        if enemy is None or self.boss_active or self._reward_factor == 0.0 or enemy.automated:
            return
        share = enemy.hull / enemy.hull_max
        if share <= 0.35 and not self._surrender_done and enemy.hull > 0:
            self._surrender_done = True
            if self.rng.random() < 0.3:
                offer = self.scrap_amount("med")
                extra = self.rng.choice(
                    [{"fuel": 2}, {"missiles": 3}, {"parts": 2}, {"weapon": "random"}]
                )
                line = self.rng.choice(fights.SURRENDER_LINES)
                self.view = View(
                    line,
                    [
                        Choice(
                            "Annehmen.",
                            (
                                out(
                                    (
                                        "Man trennt sich in gegenseitigem Misstrauen. Beide Seiten zielen, bis die andere außer "
                                        "Sicht ist."
                                    ),
                                    scrap=offer,
                                    truce=True,
                                    **extra,
                                ),
                            ),
                        ),
                        Choice("»Zu spät.«", (out("", truce=False),)),
                    ],
                    "Kapitulation",
                    enemy.definition.crew[0] if enemy.definition.crew else "",
                )
        elif share <= 0.5 and not self._enemy_flees and enemy.effective("engines"):
            self._enemy_flees = True
            if self.rng.random() < 0.22:
                self.battle.enemy_jump = 28.0
                self.battle.emit(
                    "enemy_fleeing", "enemy", text="Der Gegner lädt den Sprungantrieb!"
                )

    def _fx_truce(self, value: bool) -> str:
        if value:
            self._fight_done = True
            self.battle.result = "escaped"
            self.battle.projectiles, self.battle.beams = [], []
            self._bring_crew_home()
            self.battle.finish()
            self.battle.enemy_jump = None
            self.battle.emit("enemy_left", "enemy")
        return ""

    def _bring_crew_home(self) -> None:
        enemy = self.battle.enemy
        if enemy is None:
            return
        for member in [c for c in enemy.crew if c.side == "player" and not c.from_drone]:
            enemy.crew.remove(member)
            next((r for r in self.ship.layout.rooms if self.ship.place(member, r.id)), None)

    def _end_fight(self) -> None:
        result = self.battle.result
        if result == "player_dead":
            self._game_over()
            return
        if self.battle.enemy and result == "destroyed":
            lost = [c for c in self.battle.enemy.crew if c.side == "player" and not c.from_drone]
            self.tally.crew_lost += len(lost)
        burning = any(r.fires for r in self.ship.layout.rooms)
        self.battle.finish()
        if result == "escaped":
            self.view = View(self.rng.choice(fights.ESCAPE_LINES), [opt("Weiter.", out(""))])
            return
        self.tally.ships_destroyed += 1
        self.ship.situation_bark("win")
        if result == "crew_dead":
            self.tally.crews_killed += 1
        for key, happened in (
            ("burning_win", burning),
            ("low_hull_win", 0 < self.ship.hull <= 3),
            ("clean_win", self.ship.hull >= self._hull_before),
            ("quick_win", self.battle.time < 20),
            ("solo_win", len(self.ship.own_crew) == 1),
            ("fleet_win", self._reward_factor == 0.0),
        ):
            if happened:
                self.count(key)
        self._check_unlocks()
        if self.boss_active:
            self._boss_defeated()
            return
        if self.guard and self.ship.own_crew:
            self._guard_defeated(result == "crew_dead")
            return
        if not self.ship.own_crew:
            self._game_over()
            return
        if self._win_outcome:
            self._event_id = ""
            self.resolve(self._win_outcome)
            self._win_outcome = None
            if self.view:
                self.view.results = self._loot(result == "crew_dead") + self.view.results
                self.view.newcomer = self._introduced
            return
        lines = fights.CREW_KILL_LINES if result == "crew_dead" else fights.VICTORY_LINES
        text = self.rng.choice(lines)
        if self._reward_factor == 0.0:
            text += " Aber hier wimmelt es von ZOB-Schiffen, zum Plündern bleibt keine Zeit. Nichts wie weg!"
        self._newcomer = None
        loot = self._loot(result == "crew_dead")
        self.view = View(
            text, [opt("Weiter.", out(""))], "Gewonnen!", results=loot, newcomer=self._introduced
        )

    def _loot(self, captured: bool) -> list[str]:
        if self._reward_factor == 0.0:
            return self.apply({"fuel": 1})
        rng = self.rng
        amount = (rng.randint(20, 28) + 7 * self.sector_index) * (1.25 if captured else 1.0)
        amount *= (1.25, 1.0, 0.88)[self.difficulty]
        effects: dict[str, Any] = {"scrap": round(amount)}
        if rng.random() < 0.5:
            effects["fuel"] = rng.randint(1, 3)
        if rng.random() < 0.35:
            effects["missiles"] = rng.randint(1, 4)
        if rng.random() < 0.22:
            effects["parts"] = rng.randint(1, 2)
        if rng.random() < (0.24 if captured else 0.14):
            effects["item"] = "random"
        if captured and rng.random() < 0.06:
            effects["crew"] = "random"
        return self.apply(effects)

    # --------------------------------------------------------------------- boss
    @property
    def boss_active(self) -> bool:
        return self.battle.enemy is not None and self.battle.enemy.definition.id == "boss"

    @property
    def guard(self) -> str:
        """Id of the guardian in the current fight."""
        enemy = self.battle.enemy
        return enemy.definition.id if enemy and enemy.definition.id in GUARDS else ""

    def _guard_fight(self) -> None:
        guard = GUARDS[self.star_map.beacon().guard]
        self._reward_factor = 1.0
        self._win_outcome = None
        self._begin(build_guard(guard, self.difficulty, self.rng), None)
        self.view = View(
            fights.GUARD_LINES[guard.id][0],
            [opt("Aus dem Weg!", out(""))],
            f"Zwischenboss: {guard.name}",
            guard.crew[0],
            context=fights.GUARD_CONTEXT,
        )

    def _guard_rage(self, enemy: Ship) -> None:
        """Below half hull a guardian switches to emergency power."""
        if self._enemy_flees or enemy.hull > enemy.hull_max / 2 or enemy.hull <= 0:
            return
        self._enemy_flees = True
        enemy.supershield += 2 if enemy.definition.tier[0] < 4 else 4
        self.battle.emit("enemy_fleeing", "enemy", text=fights.GUARD_LINES[enemy.definition.id][1])

    def _guard_defeated(self, captured: bool) -> None:
        guard = self.guard
        self.star_map.beacon().guard = ""
        self.count("guard_win")
        self._check_unlocks()
        self._newcomer = None
        results = self.apply({"scrap": "huge", "fuel": 3, "missiles": 2, "hull": 5})
        if captured:
            results += self.apply({"scrap": "low"})
        self.view = View(
            fights.GUARD_LINES[guard][2] + " Die Ausfahrt ist frei. Was nimmst du mit?",
            [
                opt("Die Waffenkammer ausräumen. (Waffe)", out("", weapon="random")),
                opt("Die Brücke ausschlachten. (Erweiterung)", out("", augment="random")),
                opt("Die Maschinen umbauen. (ein System +1 Stufe)", out("", upgrade="random")),
            ],
            "Zwischenboss besiegt!",
            results=results,
        )

    @property
    def boss_distance(self) -> int:
        """Jumps from the player to the flagship."""
        if self.boss_at is None:
            return 99
        return self.star_map.distance(self.star_map.current, self.boss_at)

    def enemy_rank(self) -> str:
        """Tells bosses and their escorts apart."""
        if self.boss_active:
            return f"ENDBOSS · PHASE {self.boss_phase + 1}/3"
        if self.guard:
            return "ZWISCHENBOSS"
        return "BEGLEITSCHIFF" if self.sector.kind == "final" and self.battle.enemy else ""

    def boss_position(self) -> str:
        """Plain words for where the flagship is."""
        jumps = self.boss_distance
        where = (
            "genau hier"
            if jumps == 0
            else f"{jumps} {'Sprung' if jumps == 1 else 'Sprünge'} entfernt"
        )
        return f"Das Flaggschiff »{BOSS.name}« ist {where}."

    def boss_countdown(self) -> int:
        """Jumps until the flagship moves on, or until the headquarters falls."""
        if self.boss_at == self.star_map.exit:
            return BOSS_SIEGE_JUMPS + 1 - self.boss_siege
        return BOSS_MOVE_EVERY - self.boss_clock

    def _move_boss(self) -> None:
        """The flagship crawls towards the base, or besieges it."""
        if self.boss_at is None:
            return
        base = self.star_map.exit
        if self.boss_at == base:
            self.boss_siege += 1
            if self.boss_siege > BOSS_SIEGE_JUMPS:
                self._game_over(
                    "Die Endabrechnung hat das Hauptquartier erreicht. Es gab noch einen Funkspruch: »Wo "
                    "bleibt ihr?« Dann wurden die Sterne ausgeschaltet, einer nach dem anderen, ganz "
                    "ordentlich."
                )
            return
        self.boss_clock += 1
        if self.boss_clock >= BOSS_MOVE_EVERY:
            self.boss_clock = 0
            route = self.star_map.route(self.boss_at, base)
            if route:
                self.boss_at = route[0]

    def _boss_fight(self) -> None:
        self._begin(self.build_boss(), None)
        self.view = View(
            fights.BOSS_INTROS[self.boss_phase],
            [opt("Rechnung nicht akzeptiert!", out(""))],
            BOSS.name,
            "clerk",
        )

    def build_boss(self) -> Ship:
        """Creates the flagship for the current phase."""
        phase = self.boss_phase
        systems = dict(BOSS.systems)
        weapons = list(BOSS.weapons)
        crew = BOSS.crew[: 7 - 2 * phase]
        if phase == 1:
            systems.update({"drones": 5, "teleporter": 1, "engines": 5})
            weapons = weapons[:3]
            crew = (*crew, "crab", "crab")
        elif phase == 2:
            systems.update({"mind": 2, "engines": 4})
            weapons = weapons[:2]
        definition = replace(
            BOSS,
            systems=systems,
            weapons=tuple(weapons),
            crew=tuple(crew),
            boards=phase == 1,
            hull=BOSS.hull + 3 * (self.difficulty - 1),
            drones=("combat_1", "combat_1", "defense_1") if phase == 1 else (),
            augments=("shield_bubble",) if phase == 2 else (),
        )
        boss = Ship(definition, "enemy", self.rng)
        for i, weapon in enumerate(boss.weapons, 1):
            weapon.room = f"artillery_{i}"
            boss.systems[weapon.room] = System(weapon.room, 2)
        if phase == 2:
            surge = Weapon(WEAPONS["boss_surge"])
            boss.weapons.append(surge)
        boss.res.missiles = 60
        boss.res.drone_parts = 12
        boss.default_power()
        boss.shields = boss.shield_max
        return boss

    def _boss_defeated(self) -> None:
        self.boss_phase += 1
        if self.boss_phase >= 3:
            self.over = "victory"
            self.epilogue = VICTORY
            self._check_unlocks()
            return
        base = self.star_map.exit
        here = self.star_map.current
        options = [
            b.id
            for b in self.star_map.beacons
            if b.id not in (here, base)
            and b.kind != "start"
            and 1 <= self.star_map.distance(here, b.id) <= BOSS_RETREAT
        ]
        self.boss_at = self.rng.choice(options or [base])
        self.boss_siege = self.boss_clock = 0
        results = self.apply({"scrap": "high", "fuel": 2, "missiles": 3})
        self.view = View(
            fights.BOSS_BETWEEN[self.boss_phase - 1],
            [opt("Hinterher!", out(""))],
            f"Phase {self.boss_phase} geschafft",
            results=results,
        )

    # ------------------------------------------------------------------ sectors
    @property
    def at_exit(self) -> bool:
        beacon = self.star_map.beacon()
        return beacon.kind == "exit" and not beacon.guard and self.sector.kind != "final"

    def _post_guard(self) -> None:
        """Puts a guardian in front of the exit of some sectors."""
        if self.sector_index not in GUARDED_SECTORS:
            return
        tier = [g.id for g in GUARDS.values() if g.tier[0] == self.sector_index]
        self.star_map.beacons[self.star_map.exit].guard = random.Random(
            self.seed * 17 + self.sector_index
        ).choice(tier)

    def sector_options(self) -> list[str]:
        """Two or three possible next sectors, stable for the current sector."""
        next_index = self.sector_index + 1
        if next_index >= FINAL_SECTOR:
            return ["final"]
        rng = random.Random(self.seed * 31 + self.sector_index)
        options = [
            s
            for s in SECTORS.values()
            if s.kind != "final"
            and s.tier[0] <= next_index <= s.tier[1]
            and s.id not in self.sector_path[-3:]
        ]
        picked: list[str] = []
        for kind in rng.sample(["civil", "hostile", "nebula"], 3):
            pool = [s for s in options if s.kind == kind]
            if pool:
                picked.append(rng.choice(pool).id)
        return picked[: 3 if rng.random() < 0.4 else 2]

    def enter_sector(self, sector_id: str) -> bool:
        if not self.at_exit or not self.can_jump or sector_id not in self.sector_options():
            return False
        self._leave_battle()
        self.sector_index += 1
        self.sector_id = sector_id
        self.sector_path.append(sector_id)
        if self.sector.kind == "nebula":
            self.tally.nebula_sectors += 1
        self.tally.jumps += 1
        self.star_map = (generate_final if self.sector.kind == "final" else generate)(
            self.sector, self.rng
        )
        if self.sector.kind == "final":
            distances = {
                b.id: self.star_map.distance(b.id, self.star_map.exit)
                for b in self.star_map.beacons
            }
            start = self.star_map.current
            far = [
                i
                for i, d in distances.items()
                if 3 <= d < 99 and 2 <= self.star_map.distance(start, i) <= 4
            ]
            self.boss_at = max(
                far or [i for i in distances if i not in (start, self.star_map.exit)],
                key=lambda i: min(distances[i], 5) + self.rng.random(),
            )
        self._post_guard()
        quests, self.pending_quests = self.pending_quests, []
        for quest in quests:
            self._fx_quest(quest)
        self._check_unlocks()
        text = self.sector.desc
        guard = self.star_map.beacons[self.star_map.exit].guard
        if guard:
            text += f"\n\nDie Ausfahrt wird bewacht. Dort wartet ein Zwischenboss: »{GUARDS[guard].name}«."
        self.view = View(
            text,
            [opt("Weiter.", out(""))],
            f"Sektor {self.sector_index}: {self.sector.name}",
        )
        return True

    # ------------------------------------------------------------------- the end
    def _game_over(self, reason: str = "") -> None:
        if self.over:
            return
        self.over = "dead"
        self.view = None
        self.epilogue = reason or self.rng.choice(DEFEATS)

    def give_up(self) -> None:
        """Ends the campaign on request of the player."""
        self._game_over(
            "Du hast aufgegeben. Der Bordcomputer steuert das Schiff in die nächste Sonne und bedankt "
            "sich für die gemeinsame Zeit."
        )

    def _check_unlocks(self) -> None:
        """Collects ship unlocks earned so far in this run."""
        t = self.tally
        base = self.ship.definition.id.removesuffix("_b")
        earned = {
            "toastmaster": self.sector_index >= 3,
            "zwickmuehle": t.crews_killed >= 3,
            "klossbruehe": t.extra.get("burning_win", 0) >= 2,
            "lichtblick": self.sector_index >= 5,
            "schneckenpost": t.nebula_sectors >= 2,
            "staubwolke": t.suffocated >= 8,
            "leisetreter": self.over == "victory",
            base + "_b": self.sector_index >= 6 and not self.ship.definition.id.endswith("_b"),
        }
        for ship_id, done in earned.items():
            if done and ship_id not in self.unlocked:
                self.unlocked.append(ship_id)

    # -------------------------------------------------------------- persistence
    def to_dict(self) -> dict[str, Any]:
        """Serialises the campaign. Only valid outside of fights."""
        ship = self.ship
        state = self.rng.getstate()
        return {
            "version": 1,
            "seed": self.seed,
            "rng": [state[0], list(state[1]), state[2]],
            "difficulty": self.difficulty,
            "sector": self.sector_index,
            "sector_id": self.sector_id,
            "path": self.sector_path,
            "map": self.star_map.to_dict(),
            "tally": self.tally.__dict__,
            "awards": self.awards,
            "seen": sorted(self.seen),
            "quests": self.pending_quests,
            "cargo": self.cargo,
            "boss": [self.boss_phase, self.boss_at, self.boss_siege, self.boss_clock],
            "unlocked": self.unlocked,
            "ship": {
                "id": ship.definition.id,
                "name": ship.name,
                "hull": ship.hull,
                "hull_max": ship.hull_max,
                "reactor": ship.reactor,
                "res": ship.res.__dict__,
                "augments": ship.augments,
                "systems": {s.id: [s.level, s.damage, s.power] for s in ship.systems.values()},
                "weapons": [[w.id, w.powered, w.autofire] for w in ship.weapons],
                "drones": [d.id for d in ship.drones],
                "crew": [c.to_dict() for c in ship.own_crew],
            },
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Run:
        run = cls(data["ship"]["id"], data["difficulty"], data["seed"])
        saved = data["ship"]
        ship = Ship(
            PLAYER_SHIPS[saved["id"]], "player", run.rng, [Crew.from_dict(c) for c in saved["crew"]]
        )
        ship.name, ship.hull, ship.hull_max = saved["name"], saved["hull"], saved["hull_max"]
        ship.reactor, ship.augments = saved["reactor"], list(saved["augments"])
        for key, value in saved["res"].items():
            setattr(ship.res, key, value)
        ship.systems = {
            sid: System(sid, level, 0, damage)
            for sid, (level, damage, _) in saved["systems"].items()
        }
        ship.weapons = [Weapon(WEAPONS[w]) for w, _, _ in saved["weapons"]]
        ship.drones = [Drone(DRONES[d]) for d in saved["drones"]]
        ship.update_bonus()
        for sid, (_, _, power) in saved["systems"].items():
            if sid not in ("weapons", "drones"):
                ship.systems[sid].power = power
        for weapon, (_, powered, auto) in zip(ship.weapons, saved["weapons"], strict=True):
            weapon.autofire = auto
            if powered:
                ship.toggle_weapon(weapon)
        ship.enforce_power()
        ship.shields = ship.shield_max
        run.ship = ship
        run.sector_index, run.sector_id, run.sector_path = (
            data["sector"],
            data["sector_id"],
            data["path"],
        )
        run.star_map = StarMap.from_dict(data["map"])
        way_out = data["map"]["beacons"][run.star_map.exit]
        if "guard" not in way_out and not way_out["visited"]:  # save from before the guardians
            run._post_guard()
        run.tally = Tally(**data["tally"])
        run.awards = data.get("awards", [])
        run.seen, run.cargo = set(data["seen"]), data["cargo"]
        # Older saves may point to quests that no longer exist.
        run.pending_quests = [q for q in data["quests"] if q in EVENTS]
        for beacon in run.star_map.beacons:
            if beacon.event and beacon.event not in EVENTS:
                beacon.event, beacon.kind = "", "neutral"
        run.boss_phase, run.boss_at, run.boss_siege, run.boss_clock = data["boss"]
        run.unlocked = data["unlocked"]
        run.battle = Battle(ship, None, run.rng)
        state = data["rng"]
        run.rng.setstate((state[0], tuple(state[1]), state[2]))
        return run
