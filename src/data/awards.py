"Awards: small goals that outlive a campaign, unlike most of the crew."

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING

from src.data.gear import MAX_AUGMENTS
from src.data.systems import MAIN_SYSTEMS, MAX_MAIN_SYSTEMS

if TYPE_CHECKING:
    from src.core.run import Run


@dataclass(frozen=True)
class Award:
    id: str
    name: str
    goal: str
    quip: str
    earned: Callable[[Run], bool]


def _won(run: Run) -> bool:
    return run.over == "victory"


def _counted(key: str, amount: int = 1) -> Callable[[Run], bool]:
    return lambda run: run.tally.extra.get(key, 0) >= amount


_AWARDS = (
    Award(
        "first_win",
        "Erstes Blut",
        "Gewinne einen Kampf.",
        "Nur technisch gesehen war es Hydrauliköl.",
        lambda r: r.tally.ships_destroyed >= 1,
    ),
    Award(
        "stamp",
        "Friedhofsgärtner",
        "Besiege 20 Schiffe in einer Reise.",
        "Der Weltraum braucht dringend mehr Grabsteine.",
        lambda r: r.tally.ships_destroyed >= 20,
    ),
    Award(
        "low_hull",
        "Dem Tod vom Löffel gerutscht",
        "Gewinne einen Kampf mit höchstens 3 Hülle.",
        "Das Schiff besteht noch aus Hoffnung und drei Schrauben.",
        _counted("low_hull_win"),
    ),
    Award(
        "clean",
        "Unverwundbar (bisher)",
        "Gewinne in einer Reise 5 Kämpfe ohne Hüllenschaden.",
        "Das hat der Letzte auch gedacht.",
        _counted("clean_win", 5),
    ),
    Award(
        "quick",
        "Kurzes Leiden",
        "Gewinne einen Kampf in unter 20 Sekunden.",
        "Sie hatten nicht einmal Zeit, Angst zu haben. Rücksichtsvoll.",
        _counted("quick_win"),
    ),
    Award(
        "solo",
        "Letzter Überlebender",
        "Gewinne einen Kampf mit nur einem Besatzungsmitglied.",
        "Pilot, Kanonier und Bestatter in einer Person.",
        _counted("solo_win"),
    ),
    Award(
        "fleet",
        "Flottenschreck",
        "Besiege einen Elitekreuzer der ZOB-Flotte.",
        "Dein Todesurteil hat jetzt einen Anhang.",
        _counted("fleet_win"),
    ),
    Award(
        "sacked",
        "Geisterschiffe",
        "Schalte in einer Reise 5 Besatzungen aus.",
        "Schiff wie neu, Vorbesitzer verhindert.",
        lambda r: r.tally.crews_killed >= 5,
    ),
    Award(
        "air",
        "Die große Stille",
        "Ersticke 10 Gegner in einer Reise.",
        "Im All hört dich niemand schreien. Du hast es zehnmal geprüft.",
        lambda r: r.tally.suffocated >= 10,
    ),
    Award(
        "runner",
        "Lebender Feigling",
        "Flieh in einer Reise aus 8 Kämpfen.",
        "Tote Helden gibt es hier schon genug.",
        lambda r: r.tally.escapes >= 8,
    ),
    Award(
        "pacifist",
        "Pazifist auf Zeit",
        "Erreiche Sektor 3, ohne ein Schiff zu besiegen.",
        "Die anderen haben auch ohne dich genug zu sterben.",
        lambda r: r.sector_index >= 3 and r.tally.ships_destroyed == 0,
    ),
    Award(
        "full_house",
        "Atemluft wird knapp",
        "Habe 8 Besatzungsmitglieder.",
        "Acht Leute, fünf Raumanzüge. Niemand spricht es an.",
        lambda r: len(r.ship.own_crew) >= 8,
    ),
    Award(
        "outing",
        "Arche",
        "Habe 5 verschiedene Spezies an Bord.",
        "Von fast jeder Art einer. Falls nichts übrig bleibt.",
        lambda r: len({c.species_id for c in r.ship.own_crew}) >= 5,
    ),
    Award(
        "rich",
        "Kriegsgewinnler",
        "Besitze 250 Schrott auf einmal.",
        "Das letzte Hemd hat keine Taschen. Dein Frachtraum schon.",
        lambda r: r.ship.res.scrap >= 250,
    ),
    Award(
        "caffeine",
        "Fliegende Bombe",
        "Habe 30 Treibstoff an Bord.",
        "Rauchen ist ab jetzt streng verboten.",
        lambda r: r.ship.res.fuel >= 30,
    ),
    Award(
        "stranded",
        "Treibgut",
        "Warte ohne Treibstoff auf Hilfe.",
        "Es ist sehr still hier. Hat da gerade etwas geantwortet?",
        _counted("stranded"),
    ),
    Award(
        "systems",
        "Schwimmende Festung",
        "Baue 8 Hauptsysteme ein.",
        "Jetzt fehlt nur noch jemand, der das alles bedienen kann.",
        lambda r: sum(s in MAIN_SYSTEMS for s in r.ship.systems) >= MAX_MAIN_SYSTEMS,
    ),
    Award(
        "shields",
        "Eigenes Mausoleum",
        "Baue die Schilde voll aus.",
        "Niemand kommt hinein. Du kommst auch nicht mehr hinaus.",
        lambda r: r.ship.level("shields") >= 8,
    ),
    Award(
        "gadgets",
        "Mehr Maschine als Schiff",
        "Trage 3 Erweiterungen gleichzeitig.",
        "Der Vorbesitzer brauchte es nicht mehr. Wirklich nicht.",
        lambda r: len(r.ship.augments) >= MAX_AUGMENTS,
    ),
    Award(
        "special",
        "Der mit der Idee",
        "Gib in einer Reise 8 Spezialantworten.",
        "»Vertraut mir, ich hab das mal in einem Notruf gehört.«",
        _counted("special", 8),
    ),
    Award(
        "tourist",
        "Heimatlos",
        "Springe 60-mal in einer Reise.",
        "Sechzig Sterne besucht. Die meisten sind inzwischen aus.",
        lambda r: r.tally.jumps >= 60,
    ),
    Award(
        "final",
        "Am Ende des Lichts",
        "Erreiche Sektor 8.",
        "Hinter dir ist es dunkel. Vor dir steht, wer es ausgeschaltet hat.",
        lambda r: r.sector_index >= 8,
    ),
    Award(
        "victory",
        "Rechnung beglichen",
        "Besiege die Endabrechnung.",
        "Billionen gerettet. Danke sagen eher wenige.",
        _won,
    ),
    Award(
        "victory_normal",
        "Kaum zu töten",
        "Siege mindestens auf »Überlebenskampf«.",
        "Die ZOB führt dich jetzt als »hartnäckigen Restposten«.",
        lambda r: _won(r) and r.difficulty >= 1,
    ),
    Award(
        "victory_hard",
        "Unsterblich, vorläufig",
        "Siege auf »Himmelfahrt«.",
        "Der Tod hat deine Nummer blockiert.",
        lambda r: _won(r) and r.difficulty >= 2,
    ),
    Award(
        "family",
        "Niemand bleibt zurück",
        "Siege, ohne jemanden zu verlieren.",
        "Alle da? Durchzählen! Es sind sogar zwei zu viel. Nicht umdrehen.",
        lambda r: _won(r) and r.tally.crew_lost == 0,
    ),
    Award(
        "small_team",
        "Wir waren mal mehr",
        "Siege mit höchstens 3 Besatzungsmitgliedern.",
        "Die leeren Kojen werden trotzdem jeden Abend gemacht.",
        lambda r: _won(r) and len(r.ship.own_crew) <= 3,
    ),
)
AWARDS: dict[str, Award] = {a.id: a for a in _AWARDS}
