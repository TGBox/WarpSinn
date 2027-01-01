"""Drones and augments."""

from __future__ import annotations

from src.core.defs import AugmentDef, DroneDef

_DRONES = [
    DroneDef(
        "combat_1",
        "Wespe",
        "combat",
        2,
        50,
        (
            "Umkreist den Gegner und sticht. Wurde für Schädlingsbekämpfung gebaut. Ihr seid nur "
            "zufällig auf derselben Seite."
        ),
        9,
    ),
    DroneDef(
        "combat_2",
        "Hornisse",
        "combat",
        4,
        75,
        "Wie die Wespe, nur doppelt so schnell und mit persönlichen Gründen.",
        5,
        rarity=3,
    ),
    DroneDef(
        "beam_1",
        "Schneidbrenner",
        "beam",
        2,
        50,
        "Zieht kleine Strahlen über die Hülle. Im Dunkeln fast romantisch, von innen weniger.",
        12,
        rarity=2,
    ),
    DroneDef(
        "ion_1",
        "Herzstillstand",
        "ion",
        2,
        55,
        "Schießt Ionen auf zufällige Systeme und nennt das Diagnose.",
        11,
        rarity=3,
    ),
    DroneDef(
        "defense_1",
        "Leibwächter",
        "defense",
        2,
        50,
        "Schießt Raketen ab. Hat bisher jeden Klienten überlebt.",
        9,
    ),
    DroneDef(
        "defense_2",
        "Leibwächter mit Trauma",
        "defense",
        3,
        70,
        "Schießt Raketen und Laser ab. Schläft nie wieder.",
        6,
        rarity=3,
    ),
    DroneDef(
        "repair_1",
        "Flickschuster",
        "repair",
        1,
        30,
        "Repariert Systeme im Schiff, notfalls mit Teilen des Vorgängers.",
    ),
    DroneDef(
        "guard_1", "Kettenhund", "guard", 2, 35, "Beißt Eindringlinge. Apportiert danach Stücke."
    ),
    DroneDef(
        "boarder_1",
        "Geldeintreiber",
        "boarder",
        3,
        70,
        "Bohrt sich ins Gegnerschiff und treibt Schulden ein, die nie jemand gemacht hat.",
        rarity=2,
    ),
    DroneDef(
        "hull_1",
        "Leichenflicker",
        "hull",
        2,
        85,
        (
            "Repariert im Kampf bis zu drei Hüllenpunkte pro Einsatz. Danach sind die Wrackteile "
            "alle."
        ),
        7,
        rarity=3,
    ),
    DroneDef(
        "shield_1",
        "Totenhemd",
        "shield",
        2,
        60,
        "Webt langsam eine Zusatzschicht um die Schilde. Hat bisher jedem gepasst.",
        14,
        rarity=2,
    ),
]
DRONES: dict[str, DroneDef] = {d.id: d for d in _DRONES}

_AUGMENTS = [
    AugmentDef(
        "scrap_arm",
        "Leichenfledderer-Arm",
        50,
        "10 % mehr Schrott. Greift in Taschen, in die du nicht greifen willst.",
        {"scrap": 0.1},
        stackable=True,
    ),
    AugmentDef(
        "reloader",
        "Nervöser Abzug",
        40,
        "Waffen laden 10 % schneller.",
        {"reload": 0.1},
        2,
        True,
    ),
    AugmentDef(
        "shield_boost",
        "Panischer Generator",
        45,
        "Schilde laden 15 % schneller.",
        {"shield_recharge": 0.15},
        1,
        True,
    ),
    AugmentDef(
        "stealth_wpn",
        "Schalldämpfer",
        60,
        "Waffen beenden die Tarnung nicht vorzeitig. Im All hört dich ohnehin niemand.",
        {"silent": 1},
        3,
    ),
    AugmentDef(
        "pre_igniter",
        "Böse Vorahnung",
        110,
        "Waffen starten jeden Kampf fertig geladen. Irgendwer ist hier immer der Feind.",
        {"preload": 1},
        4,
    ),
    AugmentDef(
        "repair_arm",
        "Hand des Vorgängers",
        40,
        (
            "Nach jedem Kampf und Fund wird für etwas Schrott 1 Hülle repariert. Sie macht einfach "
            "weiter."
        ),
        {"repair_arm": 1},
        2,
    ),
    AugmentDef(
        "long_scan",
        "Verfolgungswahn",
        30,
        "Zeigt auf der Karte, wo Schiffe und Gefahren lauern. Sie SIND hinter dir her.",
        {"scan": 1},
    ),
    AugmentDef(
        "jump_recharger",
        "Fluchtinstinkt",
        50,
        "Sprungantrieb lädt 25 % schneller.",
        {"jump": 0.25},
        1,
        True,
    ),
    AugmentDef(
        "drone_recovery",
        "Drohnen-Heimweh",
        45,
        "Drohnenteile kommen nach dem Kampf zurück, wenn die Drohne überlebt.",
        {"drone_back": 1},
        2,
    ),
    AugmentDef(
        "missile_saver",
        "Zwillingszünder",
        45,
        "50 % Chance, keine Rakete zu verbrauchen. Der andere Zwilling weiß es nicht.",
        {"missile_save": 0.5},
        2,
    ),
    AugmentDef(
        "lifeform",
        "Herzschlag-Detektor",
        40,
        "Zeigt Lebensformen auf dem Gegnerschiff. Und wann sie aufhören.",
        {"lifeforms": 1},
    ),
    AugmentDef(
        "o2_masks",
        "Letzte-Atemzug-Masken",
        45,
        "Besatzung verliert ohne Sauerstoff nur halb so viel Leben.",
        {"masks": 0.5},
        2,
    ),
    AugmentDef(
        "fire_supp",
        "Weinende Decke",
        55,
        "Löscht Feuer automatisch, wenn auch langsam.",
        {"sprinkler": 1},
        2,
    ),
    AugmentDef(
        "weapon_haggle",
        "Erpresserfotos",
        35,
        "Läden sind 15 % billiger. Jeder Händler hat etwas zu verbergen.",
        {"discount": 0.15},
    ),
    AugmentDef(
        "nano_med",
        "Nanomaden",
        60,
        "Besatzung heilt überall langsam. Es kribbelt. Nicht hinsehen.",
        {"regen": 0.6},
        3,
    ),
    AugmentDef(
        "hull_plate",
        "Sargdeckel-Panzerung",
        55,
        "15 % Chance, einen Hüllentreffer zu ignorieren.",
        {"plating": 0.15},
        2,
    ),
    AugmentDef(
        "tele_heal",
        "Fehlerkorrektur",
        50,
        "Teleportieren heilt 25 Leben. Der Neue ist gesünder als das Original.",
        {"tele_heal": 25},
        2,
    ),
    AugmentDef(
        "ion_armor",
        "Erdung ohne Erde",
        50,
        "50 % Chance, Ionenschaden zu ignorieren.",
        {"ion_resist": 0.5},
        2,
    ),
    AugmentDef(
        "fuel_saver",
        "Geiziger Reaktor",
        40,
        "20 % Chance, beim Sprung keinen Treibstoff zu verbrauchen.",
        {"fuel_save": 0.2},
        2,
    ),
    AugmentDef(
        "shield_bubble",
        "Aufgeschobenes Ende",
        65,
        "Beginnt jeden Kampf mit einer Zusatzschicht der Stärke 3.",
        {"supershield": 3},
        3,
    ),
]
AUGMENTS: dict[str, AugmentDef] = {a.id: a for a in _AUGMENTS}
MAX_AUGMENTS = 3


def drone_effect(drone: DroneDef) -> str:
    """What a drone does, in numbers."""
    every = f"alle {drone.cooldown:g} s"
    return {
        "combat": f"Laser auf einen zufälligen Raum, 1 Schaden {every}",
        "beam": f"Kurzer Strahl über zwei Räume, 1 Schaden {every}",
        "ion": f"1 Ionenschaden auf einen zufälligen Raum {every}",
        "defense": (
            "Fängt Raketen ab"
            if drone.id == "defense_1"
            else "Fängt Raketen, Laser, Ionen und Flak ab"
        )
        + f", eine {every}",
        "repair": "Repariert Systeme, löscht Feuer und flickt Lecks im eigenen Schiff",
        "guard": "Bekämpft Eindringlinge im eigenen Schiff",
        "boarder": "Entert den Gegner, kämpft dort und zerstört Systeme",
        "hull": f"Repariert 1 Hülle {every}, bis zu 3 pro Einsatz",
        "shield": f"1 Zusatzschicht {every}, höchstens 5",
    }[drone.kind]
