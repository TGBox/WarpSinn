"""System definitions, upgrade prices and descriptions."""

from __future__ import annotations

from src.core.defs import SystemDef

_ALL = [
    SystemDef(
        "shields",
        "Schilde",
        "Eine hauchdünne Blase zwischen dir und allem, was dich umbringen will. Also allem.",
        8,
        (30, 25, 40, 60, 80, 100, 120),
        125,
        levels=(
            "Halbe Schicht (schützt höchstens das Gewissen)",
            "1 Schildschicht",
            "Halbe Schicht (Schilde laden 20 % schneller)",
            "2 Schichten",
            "Halbe Schicht (Schilde laden 20 % schneller)",
            "3 Schichten",
            "Halbe Schicht (Schilde laden 20 % schneller)",
            "4 Schichten",
        ),
    ),
    SystemDef(
        "engines",
        "Triebwerke",
        (
            "Machen hinten Feuer, damit das Feuer vorne dich nicht trifft. Mehr Energie: mehr "
            "Ausweichen, schnellerer Sprung."
        ),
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
        levels=(
            "Atmen möglich",
            "Dreifach, kein Röcheln mehr",
            "Sechsfach, reicht sogar zum Schreien",
        ),
    ),
    SystemDef(
        "weapons",
        "Waffen",
        "Hier wird diplomatisch verhandelt, mit annähernd Lichtgeschwindigkeit.",
        8,
        (40, 25, 35, 50, 75, 90, 100),
        levels=tuple(f"{i} Energie für Waffen" for i in range(1, 9)),
    ),
    SystemDef(
        "drones",
        "Drohnen",
        "Kleine Helfer ohne Gewissen, Bezahlung oder Rückflugticket.",
        8,
        (10, 20, 30, 45, 60, 80, 100),
        70,
        levels=tuple(f"{i} Energie für Drohnen" for i in range(1, 9)),
    ),
    SystemDef(
        "medbay",
        "Krankenstation",
        "Heilt fast alles. Der Rest wird nebenan im Kühlraum behandelt.",
        3,
        (35, 45),
        60,
        levels=("Heilt langsam", "Heilt doppelt so schnell", "Heilt dreifach, sogar fast Tote"),
    ),
    SystemDef(
        "teleporter",
        "Teleporter",
        (
            "Beamt Besatzung auf fremde Schiffe. Technisch gesehen stirbt dabei jedes Mal jemand. "
            "Nicht darüber nachdenken."
        ),
        3,
        (30, 60),
        90,
        levels=("Abklingzeit 20 s", "Abklingzeit 15 s", "Abklingzeit 10 s"),
    ),
    SystemDef(
        "cloaking",
        "Tarnung",
        "Das Schiff tut so, als gäbe es dich nicht. Das Universum hilft gern mit.",
        3,
        (30, 50),
        150,
        levels=("5 s unsichtbar", "10 s unsichtbar", "15 s unsichtbar"),
    ),
    SystemDef(
        "hacking",
        "Hacking",
        "Schießt eine Sonde ins Gegnerschiff und flüstert seinen Systemen Zweifel ein.",
        3,
        (35, 60),
        80,
        levels=("4 s Sabotage", "7 s Sabotage", "10 s Sabotage"),
    ),
    SystemDef(
        "mind",
        "Gedankenkontrolle",
        (
            "Eine freundliche Stimme im Kopf, die nicht die eigene ist. Opfer wechseln vorübergehend "
            "die Seite."
        ),
        3,
        (30, 60),
        75,
        levels=(
            "14 s Fremdbestimmung",
            "20 s Fremdbestimmung, stärker",
            "28 s Fremdbestimmung, viel stärker",
        ),
    ),
    SystemDef(
        "pilot",
        "Cockpit",
        (
            "Steuerknüppel, Schleudersitz (klemmt), Foto der Vorgängerin. Ohne Pilot weicht hier "
            "niemand aus."
        ),
        3,
        (20, 50),
        subsystem=True,
        levels=("Nur mit Pilot", "Autopilot: halbes Ausweichen", "Autopilot: 80 % Ausweichen"),
    ),
    SystemDef(
        "sensors",
        "Sensoren",
        "Man sieht, was auf einen zukommt. Nicht jeder will das.",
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
        "Halten Feuer, Vakuum und Enterkommandos draußen. Oder drinnen, je nachdem, wo du stehst.",
        3,
        (20, 50),
        60,
        subsystem=True,
        levels=("Türen steuerbar", "Brandschutztüren", "Panzertüren, sehr endgültig"),
    ),
    SystemDef(
        "battery",
        "Notbatterie",
        "Letzte Reserve. Gesammelt aus Herzschrittmachern, die keiner mehr braucht.",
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


SHIELD_HINT = (
    "Jede weitere Person an der Konsole gibt eine Schicht dazu, höchstens eine pro Energie."
)
ODD_BAR_HINT = "Eine einzelne Energie ohne Partner lädt die Schilde 20 % schneller."
GUN_CREW_HINT = "Jede weitere Person im Raum lädt die Waffen 10 % schneller (bis zu drei Helfer)."
