"""Sector types and the campaign frame."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SectorDef:
    id: str
    name: str
    kind: str  # civil, hostile, nebula, final
    desc: str
    factions: tuple[str, ...]
    tags: tuple[str, ...]
    tier: tuple[int, int] = (2, 7)
    hazards: tuple[str, ...] = ()
    backdrop: str = "blue"
    fights: float = 0.42  # share of beacons with a fight
    stores: int = 3


_ALL = [
    SectorDef(
        "suburb",
        "Reihenhaus-Nebenarm",
        "civil",
        "Ordentliche Asteroiden, gestutzte Hecken, neugierige Nachbarn.",
        ("pirate", "zob", "auto"),
        ("civil", "human"),
        (1, 7),
        ("asteroids",),
        "blue",
        0.36,
        3,
    ),
    SectorDef(
        "toast_home",
        "Toastoiden-Heimat",
        "civil",
        "Hier geht die Sonne mit einem »Pling« auf.",
        ("toast", "pirate", "zob"),
        ("civil", "toast"),
        (2, 7),
        ("sun",),
        "amber",
        0.36,
        3,
    ),
    SectorDef(
        "lumen_home",
        "Lumenauten-Lichthof",
        "civil",
        "Es ist immer an. Niemand findet den Schalter.",
        ("lumen", "zob", "pirate"),
        ("civil", "lumen"),
        (2, 7),
        ("pulsar",),
        "green",
        0.38,
        3,
    ),
    SectorDef(
        "clerk_home",
        "Verwaltungsbezirk 7G",
        "civil",
        "Ein Sektor aus Warteräumen. Gute Läden, schlechte Laune.",
        ("clerk", "zob", "auto"),
        ("civil", "clerk"),
        (3, 7),
        ("asteroids",),
        "gray",
        0.4,
        4,
    ),
    SectorDef(
        "pirate_riviera",
        "Piraten-Riviera",
        "hostile",
        "Sonne, Strand, Schutzgeld. Bewertung: zwei von fünf Haken.",
        ("pirate",),
        ("hostile", "pirate"),
        (2, 7),
        ("sun", "asteroids"),
        "red",
        0.52,
        2,
    ),
    SectorDef(
        "crab_home",
        "Krabblonier-Laichgründe",
        "hostile",
        "Es klackert. Überall klackert es.",
        ("crab", "pirate"),
        ("hostile", "crab"),
        (3, 7),
        ("asteroids",),
        "red",
        0.54,
        2,
    ),
    SectorDef(
        "dumpling_belt",
        "Der Knödelgürtel",
        "hostile",
        "Asteroiden aus Teig. Seit Jahrtausenden nicht umgerührt.",
        ("dumpling", "pirate"),
        ("hostile", "dumpling"),
        (2, 7),
        ("asteroids", "sun"),
        "amber",
        0.5,
        3,
    ),
    SectorDef(
        "zob_core",
        "ZOB-Sperrbezirk",
        "hostile",
        "Parken verboten. Atmen nur mit Berechtigungsschein.",
        ("zob", "auto", "clerk"),
        ("hostile", "zob"),
        (3, 7),
        ("pulsar",),
        "gray",
        0.56,
        2,
    ),
    SectorDef(
        "vacuum_void",
        "Die Große Saugleere",
        "hostile",
        "Hier war mal was. Jetzt ist es sauber.",
        ("vacuum", "auto"),
        ("hostile", "vacuum"),
        (4, 7),
        ("pulsar",),
        "violet",
        0.5,
        2,
    ),
    SectorDef(
        "slime_nebula",
        "Glibbernebel",
        "nebula",
        "Klebrig, lila, liest mit. Bremst die ZOB-Flotte.",
        ("slime", "pirate"),
        ("nebula", "slime"),
        (2, 7),
        ("nebula", "ion_storm"),
        "violet",
        0.46,
        2,
    ),
    SectorDef(
        "fog",
        "Unerforschter Dunst",
        "nebula",
        "Die Karte sagt nur: »Äh«. Bremst die ZOB-Flotte.",
        ("pirate", "zob", "auto", "slime"),
        ("nebula",),
        (2, 7),
        ("nebula", "ion_storm"),
        "green",
        0.46,
        2,
    ),
    SectorDef(
        "final",
        "Die Letzte Instanz",
        "final",
        "Irgendwo hier tagt TOP 1. Beende die Sitzung, bevor sie das Feierabend-Hauptquartier erreicht.",
        ("zob", "clerk"),
        ("zob", "final"),
        (8, 8),
        ("asteroids",),
        "red",
        0.6,
        1,
    ),
]
SECTORS: dict[str, SectorDef] = {s.id: s for s in _ALL}
FINAL_SECTOR = 8

INTRO = (
    "Die Zentrale Ordnungsbehörde (ZOB) plant die Große Dauerbesprechung: ein verpflichtendes Meeting für das "
    "gesamte Universum. Ohne Pause. Ohne Kekse. Für immer.\n\n"
    "An Bord deines Schiffs liegt der einzige Beweis, der das noch verhindern kann: ein Protokoll, das zeigt, dass "
    "die ganze Sache auch eine E-Mail hätte sein können.\n\n"
    "Bring es durch acht Sektoren zum Hauptquartier der Feierabend-Föderation. Die ZOB-Flotte ist dir auf den "
    "Fersen. Sie hat Klemmbretter."
)
VICTORY = (
    "Das Flaggschiff zerfällt in seine Unterpunkte. Auf allen Kanälen herrscht Stille, dann, ganz leise, hört man "
    "Milliarden Stühle, die gleichzeitig zurückgeschoben werden.\n\n"
    "Das Protokoll wird verlesen: »Hätte eine E-Mail sein können.« Das Universum hat Feierabend.\n\n"
    "Du wirst zum Ehrenbürger ernannt und bekommst einen Gutschein für ein Heißgetränk. Er ist seit gestern abgelaufen."
)
DEFEATS = (
    "Dein Schiff wurde ordnungsgemäß zerlegt, sortiert und in die gelbe Tonne gegeben.",
    "Das Protokoll ist verloren. Irgendwo räuspert sich jemand und sagt: »Können mich alle hören?«",
    "Die Versicherung teilt mit: Weltraum ist nicht mitversichert.",
    "Du bekommst eine Gedenktafel. Mit Tippfehler.",
    "Die Crew bewertet diese Reise mit einem von fünf Sternen: »Luft hätte besser sein können.«",
)
HAZARD_TEXT = {
    "asteroids": "Asteroidenfeld: Es hagelt Steine",
    "sun": "Sonnennähe: Regelmäßig bricht Feuer aus",
    "pulsar": "Pulsar: Ionenblitze legen Systeme lahm",
    "ion_storm": "Ionensturm: Reaktor auf halber Kraft",
    "nebula": "Nebel: Sensoren sind blind",
}
