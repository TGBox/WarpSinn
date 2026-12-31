"""System definitions, upgrade prices and descriptions."""

from __future__ import annotations

from src.core.defs import SystemDef

_ALL = [
    SystemDef(
        "shields",
        "Schilde",
        "Eine Seifenblase mit Jurastudium: Sie lässt nichts durch und widerspricht allem.",
        8,
        (30, 25, 40, 60, 80, 100, 120),
        125,
        levels=(
            "Halbe Blase (nutzlos, aber hübsch)",
            "1 Schildschicht",
            "Halbe Schicht (Vorarbeit für die nächste Stufe)",
            "2 Schichten",
            "Halbe Schicht (Vorarbeit für die nächste Stufe)",
            "3 Schichten",
            "Halbe Schicht (Vorarbeit für die nächste Stufe)",
            "4 Schichten",
        ),
    ),
    SystemDef(
        "engines",
        "Triebwerke",
        "Machen hinten Feuer, damit es vorne weitergeht. Mehr Energie: mehr Ausweichen, schnellerer Sprung.",
        8,
        (10, 15, 30, 40, 60, 80, 120),
        levels=("5 % Ausweichen", "10 %", "15 %", "20 %", "25 %", "28 %", "31 %", "35 %"),
    ),
    SystemDef(
        "oxygen",
        "Sauerstoff",
        "Luft. Wird allgemein unterschätzt, bis sie fehlt.",
        3,
        (25, 50),
        60,
        levels=("Atmen möglich", "Dreifach frische Brise", "Sechsfach, riecht nach Alpen"),
    ),
    SystemDef(
        "weapons",
        "Waffen",
        "Hier werden Meinungsverschiedenheiten in Lichtgeschwindigkeit ausgetragen.",
        8,
        (40, 25, 35, 50, 75, 90, 100),
        levels=tuple(f"{i} Energie für Waffen" for i in range(1, 9)),
    ),
    SystemDef(
        "drones",
        "Drohnen",
        "Praktikanten mit Propellern. Unbezahlt, aber motiviert.",
        8,
        (10, 20, 30, 45, 60, 80, 100),
        70,
        levels=tuple(f"{i} Energie für Drohnen" for i in range(1, 9)),
    ),
    SystemDef(
        "medbay",
        "Krankenstation",
        "Heilt fast alles mit Pflastern und passiver Aggression.",
        3,
        (35, 45),
        60,
        levels=("Heilt langsam", "Heilt doppelt so schnell", "Heilt dreifach, mit Lolli"),
    ),
    SystemDef(
        "teleporter",
        "Teleporter",
        "Beamt Besatzung auf fremde Schiffe. Socken kommen gelegentlich später nach.",
        3,
        (30, 60),
        90,
        levels=("Abklingzeit 20 s", "Abklingzeit 15 s", "Abklingzeit 10 s"),
    ),
    SystemDef(
        "cloaking",
        "Tarnung",
        "Das Schiff hält sich die Augen zu. Erstaunlicherweise funktioniert das.",
        3,
        (30, 50),
        150,
        levels=("5 s unsichtbar", "10 s unsichtbar", "15 s unsichtbar"),
    ),
    SystemDef(
        "hacking",
        "Hacking",
        "Schickt eine Sonde los, die gegnerische Systeme zu einem Update zwingt.",
        3,
        (35, 60),
        80,
        levels=("4 s Zwangsupdate", "7 s Zwangsupdate", "10 s Zwangsupdate"),
    ),
    SystemDef(
        "mind",
        "Gedankenkontrolle",
        "Sendet einen Werbejingle, den man nie wieder loswird. Opfer wechseln vorübergehend die Seite.",
        3,
        (30, 60),
        75,
        levels=("14 s Ohrwurm", "20 s Ohrwurm, stärker", "28 s Ohrwurm, viel stärker"),
    ),
    SystemDef(
        "pilot",
        "Cockpit",
        "Lenkrad, Hupe, Wackeldackel. Ohne Pilot weicht hier niemand aus.",
        3,
        (20, 50),
        subsystem=True,
        levels=("Nur mit Pilot", "Autopilot: halbes Ausweichen", "Autopilot: 80 % Ausweichen"),
    ),
    SystemDef(
        "sensors",
        "Sensoren",
        "Neugier als Schiffssystem.",
        3,
        (25, 40),
        40,
        subsystem=True,
        levels=(
            "Eigenes Schiff sehen",
            "Gegnerisches Schiff sehen",
            "Gegnerische Waffenladung sehen",
        ),
    ),
    SystemDef(
        "doors",
        "Türen",
        "Halten Feuer, Vakuum und Vertreter draußen.",
        3,
        (20, 50),
        60,
        subsystem=True,
        levels=("Türen steuerbar", "Brandschutztüren", "Panzertüren mit Türsteher"),
    ),
    SystemDef(
        "battery",
        "Notbatterie",
        "Vierhundert AA-Batterien und ein Traum.",
        2,
        (50,),
        35,
        subsystem=True,
        levels=("+2 Energie für 30 s", "+4 Energie für 30 s"),
    ),
]

SYSTEMS: dict[str, SystemDef] = {s.id: s for s in _ALL}
MAIN_SYSTEMS = [s.id for s in _ALL if not s.subsystem]
SUBSYSTEMS = [s.id for s in _ALL if s.subsystem]
MAX_MAIN_SYSTEMS = 8

EVASION = (0, 5, 10, 15, 20, 25, 28, 31, 35)


def upgrade_cost(system_id: str, level: int) -> int | None:
    """Price for going from ``level`` to ``level + 1`` or None at the maximum."""
    definition = SYSTEMS[system_id]
    if level >= definition.max_level:
        return None
    return definition.upgrade_costs[level - 1]


def reactor_cost(level: int) -> int | None:
    """Price for the next reactor bar."""
    if level >= 25:
        return None
    return 20 + (max(0, level - 5) // 5) * 5 + (5 if level < 10 else 0)
