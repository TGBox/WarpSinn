"""Awards: small goals that outlive a campaign and mostly exist to be laughed at."""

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
        "Erster Eindruck",
        "Gewinne einen Kampf.",
        "Für den zweiten gibt es keine Chance.",
        lambda r: r.tally.ships_destroyed >= 1,
    ),
    Award(
        "stamp",
        "Stempelkissen",
        "Besiege 20 Schiffe in einer Reise.",
        "Erledigt, erledigt, erledigt.",
        lambda r: r.tally.ships_destroyed >= 20,
    ),
    Award(
        "low_hull",
        "Auf der letzten Rille",
        "Gewinne einen Kampf mit höchstens 3 Hülle.",
        "Das Schiff besteht noch aus Klebeband.",
        _counted("low_hull_win"),
    ),
    Award(
        "clean",
        "Lackschaden? Keiner!",
        "Gewinne in einer Reise 5 Kämpfe ohne Hüllenschaden.",
        "Die Leasingfirma weint vor Glück.",
        _counted("clean_win", 5),
    ),
    Award(
        "quick",
        "Schnellabfertigung",
        "Gewinne einen Kampf in unter 20 Sekunden.",
        "Schneller als jeder Bürgerservice.",
        _counted("quick_win"),
    ),
    Award(
        "solo",
        "Alleinunterhalter",
        "Gewinne einen Kampf mit nur einem Besatzungsmitglied.",
        "Pilot, Kanonier und Betriebsrat in einem.",
        _counted("solo_win"),
    ),
    Award(
        "fleet",
        "Flottenschreck",
        "Besiege einen Elitekreuzer der ZOB-Flotte.",
        "Gegen dich läuft jetzt ein Verfahren. Oder zwölf.",
        _counted("fleet_win"),
    ),
    Award(
        "sacked",
        "Kündigungswelle",
        "Schalte in einer Reise 5 Besatzungen aus.",
        "Betriebsbedingt, versteht sich.",
        lambda r: r.tally.crews_killed >= 5,
    ),
    Award(
        "air",
        "Stoßlüften",
        "Ersticke 10 Gegner in einer Reise.",
        "Fünf Minuten, alle Fenster auf, Durchzug.",
        lambda r: r.tally.suffocated >= 10,
    ),
    Award(
        "runner",
        "Termin vergessen",
        "Flieh in einer Reise aus 8 Kämpfen.",
        "»Ich muss los, ich hab was auf dem Herd!«",
        lambda r: r.tally.escapes >= 8,
    ),
    Award(
        "pacifist",
        "Pazifist auf Probe",
        "Erreiche Sektor 3, ohne ein Schiff zu besiegen.",
        "Gewalt ist auch keine Lösung. Nur schneller.",
        lambda r: r.sector_index >= 3 and r.tally.ships_destroyed == 0,
    ),
    Award(
        "full_house",
        "Volle Bude",
        "Habe 8 Besatzungsmitglieder.",
        "Ein Klo. Acht Leute. Viel Glück.",
        lambda r: len(r.ship.own_crew) >= 8,
    ),
    Award(
        "outing",
        "Betriebsausflug",
        "Habe 5 verschiedene Spezies an Bord.",
        "Niemand einigt sich auf eine Pizza.",
        lambda r: len({c.species_id for c in r.ship.own_crew}) >= 5,
    ),
    Award(
        "rich",
        "Schrottplatzbesitzer",
        "Besitze 250 Schrott auf einmal.",
        "Reich ist, wer Schrauben hat.",
        lambda r: r.ship.res.scrap >= 250,
    ),
    Award(
        "caffeine",
        "Herzrasen",
        "Habe 30 Espresso an Bord.",
        "Niemand blinzelt mehr.",
        lambda r: r.ship.res.fuel >= 30,
    ),
    Award(
        "stranded",
        "Kaffeekasse leer",
        "Warte ohne Espresso auf Hilfe.",
        "Der Bordcomputer empfiehlt Kräutertee. Meuterei!",
        _counted("stranded"),
    ),
    Award(
        "systems",
        "Alle Häkchen gesetzt",
        "Baue 8 Hauptsysteme ein.",
        "Die Aufpreisliste ist durchgespielt.",
        lambda r: sum(s in MAIN_SYSTEMS for s in r.ship.systems) >= MAX_MAIN_SYSTEMS,
    ),
    Award(
        "shields",
        "Schildbürger",
        "Baue die Schilde voll aus.",
        "Zwiebeln haben Schichten. Du auch.",
        lambda r: r.ship.level("shields") >= 8,
    ),
    Award(
        "gadgets",
        "Zubehörsammler",
        "Trage 3 Erweiterungen gleichzeitig.",
        "Passt nicht zusammen, war aber im Angebot.",
        lambda r: len(r.ship.augments) >= MAX_AUGMENTS,
    ),
    Award(
        "special",
        "Klugscheißer",
        "Gib in einer Reise 8 Spezialantworten.",
        "»Eigentlich ist das ja so …«",
        _counted("special", 8),
    ),
    Award(
        "tourist",
        "Weltraumtourist",
        "Springe 60-mal in einer Reise.",
        "Der Kühlschrank hängt voller Magnete.",
        lambda r: r.tally.jumps >= 60,
    ),
    Award(
        "final",
        "Endstation, bitte aussteigen",
        "Erreiche Sektor 8.",
        "Bitte denken Sie an Ihr persönliches Protokoll.",
        lambda r: r.sector_index >= 8,
    ),
    Award(
        "victory",
        "Protokoll zugestellt",
        "Besiege TOP 1.",
        "Es hätte auch eine E-Mail sein können.",
        _won,
    ),
    Award(
        "victory_normal",
        "Mit Berufserfahrung",
        "Siege mindestens als Sachbearbeiter.",
        "Fünf Jahre Erfahrung, Einstiegsgehalt.",
        lambda r: _won(r) and r.difficulty >= 1,
    ),
    Award(
        "victory_hard",
        "Goldener Fallschirm",
        "Siege als Vorstand.",
        "Abfindung folgt. Dienstrakete darfst du behalten.",
        lambda r: _won(r) and r.difficulty >= 2,
    ),
    Award(
        "family",
        "Niemand bleibt zurück",
        "Siege, ohne jemanden zu verlieren.",
        "Alle da? Durchzählen! Eins, zwei, Klaus …",
        lambda r: _won(r) and r.tally.crew_lost == 0,
    ),
    Award(
        "small_team",
        "Fachkräftemangel",
        "Siege mit höchstens 3 Besatzungsmitgliedern.",
        "Stellenanzeige läuft seit Sektor 1.",
        lambda r: _won(r) and len(r.ship.own_crew) <= 3,
    ),
)
AWARDS: dict[str, Award] = {a.id: a for a in _AWARDS}
