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
        "Restposten-Kolonien",
        "civil",
        (
            "Siedlungen, die noch nicht abgewickelt sind. Die Leute grüßen freundlich und packen "
            "nebenbei."
        ),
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
        "Schrottlings-Friedhof",
        "civil",
        "Eine Million Wracks. Nachts stehen manche auf und suchen passende Beine.",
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
        "Lumenauten-Sterbelicht",
        "civil",
        "Sterne, die nur noch für ein paar Jahre reichen. Niemand hier plant länger.",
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
        "Nachlassbezirk 7G",
        "civil",
        "Hier wird das Erbe toter Welten verwaltet. Gute Läden, fast neue Ware.",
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
        "Galgenküste",
        "hostile",
        "Piratennester zwischen aufgeknüpften Wracks. Man wird schnell Teil der Kulisse.",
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
        "Millionen Eier, alle hungrig. Es klackert. Überall klackert es.",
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
        "Gürtel der Schlafenden",
        "hostile",
        "Nicht jeder Asteroid hier ist einer. Bitte nicht wecken.",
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
        "Hier parkt die Flotte, die Sterne ausknipst. Atmen nur mit Berechtigungsschein.",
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
        "Die Große Leere",
        "hostile",
        "Hier standen einmal vierzig Sonnen. Etwas hat sie nicht aufgegessen, nur weggeräumt.",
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
        "Der Nebel denkt mit. Meistens an dich. Bremst die ZOB-Flotte.",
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
        "Nebel ohne Wiederkehr",
        "nebula",
        "Auf der Karte steht nur: »Bitte nicht nachsehen«. Bremst die ZOB-Flotte.",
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
        (
            "Das Flaggschiff »Die Endabrechnung« nimmt Kurs auf das Hauptquartier der Randwelten. "
            "Halte es auf."
        ),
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
    "Diese Galaxis ist pleite. Die Zentrale Ordnungsbehörde (ZOB) wickelt sie ab, ordentlich "
    "und Stern für Stern. Planeten werden gelöscht, Bewohner als Restposten verbucht.\n\nAn "
    "Bord deines Schiffs liegt der originale Löschbefehl. Darin steht eine andere Galaxis: "
    "unbewohnt, drei Türen weiter. Jemand hat zwei Ziffern vertauscht. Billionen Leben, ein "
    "Tippfehler.\n\nBring den Beweis durch acht Sektoren zum Hauptquartier der Freien "
    "Randwelten. Die ZOB-Flotte folgt dir und macht hinter dir das Licht aus. Fehler gibt sie "
    "grundsätzlich nicht zu."
)
VICTORY = (
    "Die Endabrechnung zerbricht. Mit zitternder Stimme verliest jemand den originalen "
    "Löschbefehl, bis zur vertauschten Ziffer.\n\nDie Flotte hält an. Irgendwo klickt ein "
    "Schalter, und hinter dir geht ein Stern wieder an. Nur einer. Aber es ist ein "
    "Anfang.\n\nDie ZOB bedauert 212 gelöschte Welten. Dir schickt sie eine Rechnung für das "
    "Flaggschiff."
)
DEFEATS = (
    "Dein Schiff wurde abgewickelt. In der Akte steht: »keine besonderen Vorkommnisse«.",
    "Der Löschbefehl ist verloren. Hinter dir geht ein Stern aus. Dann der nächste.",
    "Im All hört dich niemand schreien. Ein Schrottling hört aber, wie gut sich dein Rumpf zerlegen lässt.",
    "Du bekommst eine Gedenktafel. Mit Tippfehler. Die ZOB lernt einfach nichts dazu.",
    "Deine letzten Worte waren: »Das sieht schlimmer aus, als es ist.« Es war schlimmer, als es aussah.",
    "Ihr treibt jetzt sehr friedlich. In mehrere Richtungen.",
)
HAZARD_TEXT = {
    "asteroids": "Asteroidenfeld: Es hagelt Grabsteine",
    "sun": "Sonnennähe: Regelmäßig bricht Feuer aus",
    "pulsar": "Pulsar: Ionenblitze legen Systeme lahm",
    "ion_storm": "Ionensturm: Reaktor auf halber Kraft",
    "nebula": "Nebel: Sensoren sind blind",
}
