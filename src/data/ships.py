"""Player ships, enemy ships and the final boss.

Layouts are ASCII floor plans. Every letter is one rectangular room and the bow points right.
"""

from __future__ import annotations

from dataclasses import replace

from src.core.defs import ShipDef


def _rooms(spec: str) -> dict[str, str]:
    """Parses 'A:shields B:engines' into a mapping."""
    return dict(part.split(":") for part in spec.split())


# ------------------------------------------------------------------ player ships
_FEIERABEND = ShipDef(
    "feierabend",
    "MS Feierabend",
    "feierabend",
    (
        "..AA..BBCC...",
        "..AA..BBCC...",
        "DDEEFFGGHHIIJ",
        "DDEEFFGGHHIIJ",
        "..KK..LLMM...",
        "..KK..LLMM...",
        "..NNOOPP.....",
    ),
    _rooms(
        "A:oxygen B:weapons C:sensors D:engines E:battery F:medbay G:shields H:doors I:teleporter "
        "J:pilot K:drones L:hacking M:cloaking N:mind"
    ),
    {
        "shields": 2,
        "engines": 2,
        "oxygen": 1,
        "weapons": 3,
        "medbay": 1,
        "pilot": 1,
        "sensors": 1,
        "doors": 1,
    },
    reactor=8,
    weapons=("burst_2", "missile_1"),
    crew=("human", "human", "human"),
    missiles=8,
    airlocks=("A", "K", "D", "N"),
    tagline="Solide. Verlässlich. Riecht nach Kaffee.",
    desc="Der Allrounder der Feierabend-Föderation. Dreischuss-Laser, Rakete, drei Menschen und eine "
    "Kaffeemaschine, die älter ist als das Schiff.",
)
_TOASTMASTER = ShipDef(
    "toastmaster",
    "Toastmaster 3000",
    "toast",
    (
        "AABBCC.......",
        "AABBCC.......",
        "DDEEFFGGHH...",
        "DDEEFFGGHHIIQ",
        "JJKKLLMMNNIIQ",
        "JJKKLLMMNN...",
        "..OOPP.......",
    ),
    _rooms(
        "A:oxygen B:drones C:sensors D:engines E:medbay F:shields G:weapons H:doors I:hacking Q:pilot "
        "J:battery K:teleporter L:mind M:cloaking"
    ),
    {
        "shields": 2,
        "engines": 1,
        "oxygen": 1,
        "weapons": 3,
        "drones": 2,
        "medbay": 1,
        "pilot": 1,
        "sensors": 1,
        "doors": 1,
    },
    reactor=9,
    weapons=("ion_1", "laser_2"),
    drones=("combat_1", "repair_1"),
    augments=("drone_recovery",),
    crew=("toast", "toast", "human"),
    weapon_slots=3,
    drone_slots=3,
    missiles=2,
    drone_parts=12,
    airlocks=("A", "J", "O"),
    tagline="Vier Scheiben, zwei Drohnen, null Krümel.",
    desc="Ein Forschungsschiff der Toastoide. Legt Schilde mit Ionen lahm und lässt Drohnen die Arbeit machen.",
    unlock="Erreiche Sektor 3.",
)
_ZWICKMUEHLE = ShipDef(
    "zwickmuehle",
    "Die Zwickmühle",
    "crab",
    (
        ".......AABBB.",
        "..CCDD.AABBB.",
        "..CCDDEEFF...",
        "GGHHIIEEFFJJQ",
        "GGHHIIKKLLJJQ",
        "..MMNNKKLL...",
        "..MMNN.OOPPP.",
        ".......OOPPP.",
    ),
    _rooms(
        "A:sensors B:hacking C:oxygen D:medbay E:teleporter F:weapons G:engines H:battery I:shields "
        "J:doors Q:pilot K:drones L:cloaking M:mind"
    ),
    {
        "shields": 2,
        "engines": 2,
        "oxygen": 1,
        "weapons": 2,
        "medbay": 1,
        "teleporter": 1,
        "pilot": 1,
        "sensors": 2,
        "doors": 1,
    },
    reactor=8,
    weapons=("laser_2", "laser_1"),
    crew=("crab", "crab", "crab", "human"),
    weapon_slots=3,
    missiles=5,
    airlocks=("C", "M", "G"),
    tagline="Kommt vorbei. Klingelt nicht.",
    desc="Enterschiff der Krabblonier mit Viererteleporter. Ideal für alle, die Konflikte gern persönlich klären.",
    unlock="Besiege 3 Schiffe, indem du die gesamte Besatzung ausschaltest.",
)
_KLOSSBRUEHE = ShipDef(
    "klossbruehe",
    "Klar wie Kloßbrühe",
    "dumpling",
    (
        "....AABB....",
        "..CCDDEEFF..",
        "..CCDDEEFF..",
        "GGHHIIJJKKQ.",
        "GGHHIIJJKKQ.",
        "..LLMMNNOO..",
        "..LLMMNNOO..",
        "....PPRR....",
    ),
    _rooms(
        "A:sensors C:oxygen D:medbay E:weapons F:doors G:engines H:battery I:shields J:drones K:teleporter "
        "Q:pilot L:mind M:hacking N:cloaking"
    ),
    {
        "shields": 2,
        "engines": 1,
        "oxygen": 1,
        "weapons": 3,
        "medbay": 1,
        "pilot": 1,
        "sensors": 1,
        "doors": 1,
    },
    hull=32,
    reactor=7,
    weapons=("missile_2", "laser_2"),
    augments=("hull_plate",),
    crew=("dumpling", "dumpling", "dumpling"),
    missiles=20,
    airlocks=("C", "L", "G"),
    tagline="Rund, schwer, unaufhaltsam.",
    desc="Ein Kampfkloß voller Raketen. Weicht selten aus, verzeiht aber viel. Feuer ist hier ein Garprogramm.",
    unlock="Gewinne einen Kampf, während auf deinem Schiff Feuer brennt.",
)
_LICHTBLICK = ShipDef(
    "lichtblick",
    "Der Lichtblick",
    "lumen",
    (
        "..AAA........",
        "..BBCCDD.....",
        "..BBCCDDEE...",
        "FFGGHHIIEEJJQ",
        "FFGGHHIIKKJJQ",
        "..LLMMNNKK...",
        "..LLMMNN.....",
        "..OOO........",
    ),
    _rooms(
        "A:battery B:oxygen C:medbay D:weapons E:sensors F:engines G:mind H:shields I:drones J:doors "
        "Q:pilot K:hacking L:teleporter M:cloaking"
    ),
    {
        "shields": 2,
        "engines": 2,
        "oxygen": 1,
        "weapons": 3,
        "medbay": 1,
        "pilot": 1,
        "sensors": 1,
        "doors": 1,
    },
    reactor=5,
    weapons=("beam_halberd", "ion_1"),
    augments=("shield_bubble",),
    crew=("lumen", "lumen", "lumen", "lumen"),
    missiles=2,
    airlocks=("A", "O", "F"),
    tagline="Erleuchtung ab Werk.",
    desc="Die Lumenauten versorgen das Schiff selbst mit Strom. Ion knackt die Schilde, der Rotstift erledigt den Rest.",
    unlock="Erreiche Sektor 5.",
)
_SCHNECKENPOST = ShipDef(
    "schneckenpost",
    "Die Schneckenpost",
    "slime",
    (
        "....AABB.....",
        "..CCAABBDD...",
        "..CCEEFFDDGG.",
        "HHIIEEFFJJGGQ",
        "HHIIKKLLJJMMQ",
        "..NNKKLL..MM.",
        "..NNOOPP.....",
        "....OOPP.....",
    ),
    _rooms(
        "A:oxygen B:sensors C:battery D:hacking E:medbay F:shields G:doors H:engines I:mind J:weapons "
        "Q:pilot K:teleporter L:drones M:cloaking"
    ),
    {
        "shields": 2,
        "engines": 2,
        "oxygen": 1,
        "weapons": 3,
        "mind": 1,
        "hacking": 1,
        "medbay": 1,
        "pilot": 1,
        "sensors": 1,
        "doors": 1,
    },
    reactor=8,
    weapons=("laser_2", "beam_mini"),
    crew=("slime", "slime", "human"),
    missiles=6,
    drone_parts=6,
    airlocks=("C", "N", "H"),
    tagline="Liest deine Post, bevor du sie schreibst.",
    desc="Spionageschiff der Glibberaner. Hackt Systeme und schickt Ohrwürmer auf die Reise. Etwas klebrig.",
    unlock="Durchquere 2 Nebelsektoren in einem Durchlauf.",
)
_STAUBWOLKE = ShipDef(
    "staubwolke",
    "Staubwolke 7",
    "vacuum",
    (
        "AA......BB...",
        "AACCDD..BBEE.",
        "..CCDDFFGGEE.",
        "HHIIJJFFGGKKQ",
        "HHIIJJMMNNKKQ",
        "..OOPPMMNNLL.",
        "RROOPP..SSLL.",
        "RR......SS...",
    ),
    _rooms(
        "A:battery B:hacking C:oxygen D:medbay E:sensors F:shields G:weapons H:engines I:mind J:teleporter "
        "K:doors Q:pilot M:drones N:cloaking"
    ),
    {
        "shields": 2,
        "engines": 2,
        "oxygen": 1,
        "weapons": 3,
        "teleporter": 1,
        "medbay": 1,
        "pilot": 1,
        "sensors": 1,
        "doors": 2,
    },
    reactor=8,
    weapons=("chain", "bomb_breach"),
    crew=("vacuum", "vacuum", "vacuum", "human"),
    missiles=10,
    airlocks=("A", "R", "H", "B", "S"),
    tagline="Hier ist gleich dicke Luft. Ach nein.",
    desc="Die Saugoide brauchen keine Luft und lassen das auch andere spüren. Lüfte großzügig.",
    unlock="Ersticke 5 Gegner im Vakuum.",
)
_AMTSSCHIMMEL = ShipDef(
    "amtsschimmel",
    "Der Amtsschimmel",
    "clerk",
    (
        "AABBCCDD.....",
        "AABBCCDD.....",
        "EEFFFGGGHH...",
        "EEFFFGGGHHIIQ",
        "JJKKKLLLMMIIQ",
        "JJKKKLLLMM...",
        "NNOOPPRR.....",
        "NNOOPPRR.....",
    ),
    _rooms(
        "A:oxygen B:medbay C:battery D:sensors E:engines F:shields G:weapons H:hacking I:doors Q:pilot "
        "J:cloaking K:teleporter L:drones M:mind"
    ),
    {
        "shields": 3,
        "engines": 1,
        "oxygen": 1,
        "weapons": 3,
        "medbay": 1,
        "pilot": 1,
        "sensors": 1,
        "doors": 3,
    },
    hull=30,
    reactor=8,
    weapons=("flak_1", "missile_hull"),
    augments=("weapon_haggle",),
    crew=("clerk", "clerk", "human"),
    missiles=8,
    airlocks=("A", "N", "E"),
    tagline="Bitte nehmen Sie Platz. Für immer.",
    desc="Mobile Außenstelle der Paragrafianer. Wer hier entert, muss erst einen Termin machen.",
    unlock="Besiege die Tagesordnung mit einem beliebigen Schiff.",
)
_LEISETRETER = ShipDef(
    "leisetreter",
    "Der Leisetreter",
    "stealth",
    (
        "...AABB......",
        "CCDDEEFFGG...",
        "CCDDEEFFGGHHQ",
        "JJKKLLMMNNHHQ",
        "JJKKLLMMNN...",
        "...OOPP......",
    ),
    _rooms(
        "A:oxygen B:sensors C:engines D:medbay E:cloaking F:weapons G:doors H:hacking Q:pilot J:battery "
        "K:teleporter L:shields M:drones N:mind"
    ),
    {
        "engines": 4,
        "oxygen": 1,
        "weapons": 3,
        "medbay": 1,
        "cloaking": 1,
        "pilot": 2,
        "sensors": 2,
        "doors": 1,
    },
    reactor=8,
    weapons=("laser_2", "beam_mini"),
    augments=("long_scan",),
    crew=("human", "human", "human"),
    weapon_slots=3,
    missiles=4,
    airlocks=("C", "J"),
    tagline="Hat keine Schilde. Hat Turnschuhe.",
    desc="Tarnschiff auf Filzpantoffeln. Weicht aus, versteckt sich und hofft das Beste.",
    unlock="Springe 5-mal aus einem laufenden Kampf in einem Durchlauf.",
)

_VARIANT_B = [
    replace(
        _FEIERABEND,
        id="feierabend_b",
        name="MS Überstunde",
        weapons=("laser_1",) * 3 + ("bomb_small",),
        crew=("human", "toast", "crab"),
        missiles=6,
        systems={**_FEIERABEND.systems, "weapons": 4},
        reactor=8,
        desc="Vier kleine Waffen, bunte Besatzung, ungeklärter Freizeitausgleich.",
        tagline="Bezahlt wird das natürlich nicht.",
    ),
    replace(
        _TOASTMASTER,
        id="toastmaster_b",
        name="Sandwichmaker Deluxe",
        weapons=("swarm", "ion_1"),
        drones=("defense_1", "guard_1"),
        crew=("toast", "toast", "toast"),
        desc="Schrot und Ionen, dazu ein Türsteher. Beidseitig geröstet.",
        tagline="Drückt fest zu.",
    ),
    replace(
        _ZWICKMUEHLE,
        id="zwickmuehle_b",
        name="Der Taschenkrebs",
        weapons=("laser_2", "bomb_small"),
        crew=("crab", "crab", "crab", "crab"),
        systems={**_ZWICKMUEHLE.systems, "sensors": 1, "engines": 3},
        missiles=14,
        desc="Vier Krabblonier, eine Bombe, kein Plan.",
        tagline="Plan? Welcher Plan?",
    ),
    replace(
        _KLOSSBRUEHE,
        id="klossbruehe_b",
        name="Gulaschkanone",
        weapons=("bomb_fire", "laser_2"),
        augments=("fire_supp",),
        crew=("dumpling", "dumpling", "dumpling", "dumpling"),
        systems={**_KLOSSBRUEHE.systems, "teleporter": 1},
        reactor=8,
        missiles=14,
        desc="Erst anzünden, dann entern. Knödel mögen es heiß.",
        tagline="Heute: Eintopf.",
    ),
    replace(
        _LICHTBLICK,
        id="lichtblick_b",
        name="Kronleuchter",
        weapons=("ion_heavy", "beam_pike"),
        systems={**_LICHTBLICK.systems, "weapons": 4},
        reactor=6,
        desc="Großer Auftritt, langer Strahl, wackelige Aufhängung.",
        tagline="Nicht hin- und herschwingen.",
    ),
    replace(
        _SCHNECKENPOST,
        id="schneckenpost_b",
        name="Einschleimer",
        weapons=("laser_2", "beam_bio"),
        crew=("slime", "slime", "slime", "crab"),
        systems={
            "shields": 2,
            "engines": 2,
            "oxygen": 1,
            "weapons": 3,
            "teleporter": 1,
            "pilot": 1,
            "sensors": 1,
            "doors": 1,
            "mind": 1,
            "medbay": 1,
        },
        desc="Verletzt ausschließlich Gefühle. Und Besatzungen.",
        tagline="Schöne Frisur übrigens!",
    ),
    replace(
        _STAUBWOLKE,
        id="staubwolke_b",
        name="Beutellos",
        weapons=("ion_stun", "hull_1"),
        crew=("vacuum", "vacuum", "vacuum", "crab"),
        missiles=4,
        desc="Ganz ohne Folgekosten. Betäubt, lüftet, wartet.",
        tagline="Nie wieder Saugkraftverlust.",
    ),
    replace(
        _AMTSSCHIMMEL,
        id="amtsschimmel_b",
        name="Widerspruchsstelle",
        weapons=("beam_halberd", "charge_1"),
        crew=("clerk", "clerk", "lumen"),
        systems={**_AMTSSCHIMMEL.systems, "weapons": 4},
        reactor=10,
        augments=("ion_armor",),
        desc="Korrigiert Schiffe mit rotem Strahl.",
        tagline="Frist: gestern.",
    ),
    replace(
        _LEISETRETER,
        id="leisetreter_b",
        name="Der Filzpantoffel",
        weapons=("beam_glaive",),
        systems={**_LEISETRETER.systems, "weapons": 4, "engines": 3},
        reactor=10,
        crew=("human", "human", "slime"),
        desc="Ein einziger, endgültiger Bescheid. Bis dahin: verstecken.",
        tagline="Geduld ist eine Waffe.",
    ),
]
_VARIANT_B = [
    replace(v, unlock="Erreiche mit der A-Version Sektor 6.", sprite=v.id.removesuffix("_b"))
    for v in _VARIANT_B
]
_VARIANTS_A = [
    _FEIERABEND,
    _TOASTMASTER,
    _ZWICKMUEHLE,
    _KLOSSBRUEHE,
    _LICHTBLICK,
    _SCHNECKENPOST,
    _STAUBWOLKE,
    _LEISETRETER,
    _AMTSSCHIMMEL,
]
PLAYER_SHIPS: dict[str, ShipDef] = {
    s.id: replace(s, sprite=s.sprite or s.id) for s in [*_VARIANTS_A, *_VARIANT_B]
}
HANGAR_ORDER = [s.id for s in _VARIANTS_A]

# ------------------------------------------------------------------- enemy ships
_SCOUT = ("..AABB..", "CCAABB..", "CCDDFFQ.", "GGDDFFQ.", "GGHHII..", "..HHII..")
_FIGHTER = (".AABB...", ".AABB...", "CCDDEEQ.", "CCDDEEQ.", ".FFGG...", ".FFGG...")
_CRUISER = ("AABB......", "AABBCCDD..", "EEFFCCDDQ.", "EEFFGGHHQ.", "IIJJGGHH..", "IIJJ......")
_LONG = ("..AABB.....", "CCAABBDDEE.", "CCFFGGDDEEQ", "IIFFGGHHJJQ", "IIKKLLHHJJ.", "..KKLL.....")
_FORK = (
    "AABBCC....",
    "AABBCC....",
    "DDEE......",
    "DDEEFFGGQ.",
    "HHIIFFGGQ.",
    "HHII......",
    "JJKKLL....",
    "JJKKLL....",
)

_MAP_SCOUT = "A:weapons B:sensors C:oxygen D:shields F:doors G:engines H:medbay I:drones Q:pilot"
_MAP_FIGHTER = "A:weapons B:sensors C:engines D:shields E:doors F:oxygen G:drones Q:pilot"
_MAP_CRUISER = (
    "A:oxygen B:sensors C:shields D:weapons E:engines F:medbay G:drones H:teleporter I:cloaking "
    "J:hacking Q:pilot"
)
_MAP_LONG = (
    "A:oxygen B:sensors C:engines F:shields G:weapons D:drones H:teleporter E:hacking J:mind I:cloaking "
    "K:medbay L:doors Q:pilot"
)
_MAP_FORK = (
    "A:oxygen B:weapons C:sensors D:engines E:shields F:doors G:hacking H:cloaking I:medbay J:drones "
    "K:teleporter L:mind Q:pilot"
)

_LASERS = ("e_laser", "laser_1", "laser_2", "e_burst", "heavy_1", "burst_2")
_MIXED = ("e_laser", "e_missile", "laser_2", "e_burst", "ion_1", "beam_mini", "missile_1")


def _enemy(
    id_: str,
    name: str,
    faction: str,
    layout: tuple[str, ...],
    rooms: str,
    systems: dict[str, int],
    crew: tuple[str, ...],
    pool: tuple[str, ...],
    tier: tuple[int, int],
    hull: int = 10,
    **extra: object,
) -> ShipDef:
    base = {"shields": 2, "engines": 1, "oxygen": 1, "weapons": 2, "pilot": 1, "sensors": 1}
    return ShipDef(
        id_,
        name,
        faction,
        layout,
        _rooms(rooms),
        {**base, **systems},
        hull=hull,
        reactor=30,
        crew=crew,
        weapon_pool=pool,
        tier=tier,
        faction=faction,
        sprite=id_,
        **extra,
    )  # type: ignore[arg-type]


_ENEMIES = [
    # ZOB, the central authority for order (main antagonists)
    _enemy(
        "zob_scout",
        "ZOB-Kontrolleur",
        "zob",
        _SCOUT,
        _MAP_SCOUT,
        {},
        ("human", "human", "human"),
        _MIXED,
        (1, 5),
        9,
    ),
    _enemy(
        "zob_fighter",
        "ZOB-Mahnwache",
        "zob",
        _FIGHTER,
        _MAP_FIGHTER,
        {"engines": 2},
        ("human",) * 3,
        _LASERS,
        (1, 6),
        10,
    ),
    _enemy(
        "zob_cruiser",
        "ZOB-Ausschuss",
        "zob",
        _CRUISER,
        _MAP_CRUISER,
        {"drones": 2},
        ("human",) * 4,
        _MIXED,
        (3, 8),
        13,
        drone_pool=("combat_1", "defense_1", "beam_1"),
    ),
    _enemy(
        "zob_long",
        "ZOB-Untersuchungsausschuss",
        "zob",
        _LONG,
        _MAP_LONG,
        {"hacking": 1, "medbay": 1},
        ("human", "human", "clerk", "human"),
        _LASERS + ("beam_pike", "missile_2"),
        (5, 8),
        15,
    ),
    # Pirates
    _enemy(
        "pirate_scout",
        "Piraten-Schaluppe »Leihwagen«",
        "pirate",
        _FIGHTER,
        _MAP_FIGHTER,
        {},
        ("human", "crab", "human"),
        _MIXED + ("missile_1",),
        (1, 5),
        9,
    ),
    _enemy(
        "pirate_raider",
        "Piratenschiff »Rostlaube«",
        "pirate",
        _CRUISER,
        _MAP_CRUISER,
        {"teleporter": 1},
        ("human", "crab", "human", "human"),
        _MIXED + ("bomb_small",),
        (2, 7),
        11,
        boards=True,
    ),
    _enemy(
        "pirate_big",
        "Piratenkreuzer »Steuerflucht«",
        "pirate",
        _FORK,
        _MAP_FORK,
        {"cloaking": 1},
        ("human", "slime", "dumpling", "human"),
        _MIXED + ("missile_2", "heavy_1"),
        (4, 8),
        14,
    ),
    # Species ships
    _enemy(
        "toast_bomber",
        "Toastoiden-Frühstücksbomber",
        "toast",
        _SCOUT,
        _MAP_SCOUT,
        {"drones": 2},
        ("toast", "toast", "toast"),
        ("ion_1", "ion_heavy", "laser_1", "e_laser"),
        (1, 6),
        9,
        drone_pool=("combat_1", "beam_1", "ion_1"),
    ),
    _enemy(
        "toast_cruiser",
        "Toastoiden-Backstraße",
        "toast",
        _CRUISER,
        _MAP_CRUISER,
        {"drones": 4, "medbay": 1},
        ("toast",) * 4,
        ("ion_1", "ion_heavy", "laser_2", "e_burst"),
        (4, 8),
        13,
        drone_pool=("combat_1", "combat_2", "defense_1"),
    ),
    _enemy(
        "crab_scout",
        "Krabblonier-Kneifer",
        "crab",
        _FIGHTER,
        _MAP_FIGHTER,
        {"engines": 3},
        ("crab", "crab", "crab"),
        ("laser_1", "laser_2", "e_laser", "heavy_1"),
        (1, 6),
        9,
    ),
    _enemy(
        "crab_boarder",
        "Krabblonier-Kutter",
        "crab",
        _CRUISER,
        _MAP_CRUISER,
        {"teleporter": 2, "engines": 3},
        ("crab",) * 5,
        ("laser_1", "laser_2", "e_burst", "bomb_small"),
        (3, 8),
        13,
        boards=True,
    ),
    _enemy(
        "dumpling_scout",
        "Knödel-Kombüse",
        "dumpling",
        _SCOUT,
        _MAP_SCOUT,
        {},
        ("dumpling",) * 3,
        ("missile_1", "e_missile", "missile_2"),
        (1, 6),
        11,
    ),
    _enemy(
        "dumpling_big",
        "Knödel-Großküche",
        "dumpling",
        _LONG,
        _MAP_LONG,
        {"medbay": 1},
        ("dumpling",) * 4,
        ("missile_1", "missile_2", "heavy_1", "bomb_fire", "e_burst"),
        (4, 8),
        17,
    ),
    _enemy(
        "lumen_scout",
        "Lumenauten-Laterne",
        "lumen",
        _FIGHTER,
        _MAP_FIGHTER,
        {"shields": 2},
        ("lumen",) * 3,
        ("beam_mini", "ion_1", "laser_1"),
        (2, 6),
        8,
        augments=("shield_bubble",),
    ),
    _enemy(
        "lumen_big",
        "Lumenauten-Leuchtturm",
        "lumen",
        _FORK,
        _MAP_FORK,
        {"shields": 4},
        ("lumen",) * 4,
        ("beam_pike", "ion_heavy", "laser_2", "beam_halberd"),
        (4, 8),
        13,
        augments=("shield_bubble",),
    ),
    _enemy(
        "slime_scout",
        "Glibber-Gleiter",
        "slime",
        _SCOUT,
        _MAP_SCOUT,
        {"medbay": 1},
        ("slime",) * 3,
        ("laser_1", "beam_mini", "ion_1", "e_missile"),
        (1, 6),
        9,
    ),
    _enemy(
        "slime_big",
        "Glibber-Gala",
        "slime",
        _LONG,
        _MAP_LONG,
        {"mind": 2, "hacking": 1},
        ("slime",) * 4,
        ("laser_2", "e_burst", "beam_pike", "ion_heavy"),
        (3, 8),
        13,
    ),
    _enemy(
        "vacuum_scout",
        "Saugoiden-Handgerät",
        "vacuum",
        _FIGHTER,
        _MAP_FIGHTER,
        {},
        ("vacuum",) * 3,
        ("laser_1", "bomb_breach", "e_laser", "hull_1"),
        (2, 7),
        10,
    ),
    _enemy(
        "vacuum_big",
        "Saugoiden-Industriesauger",
        "vacuum",
        _CRUISER,
        _MAP_CRUISER,
        {"teleporter": 1, "hacking": 1},
        ("vacuum",) * 4,
        ("hull_1", "laser_2", "bomb_breach", "e_burst"),
        (4, 8),
        14,
        boards=True,
    ),
    _enemy(
        "clerk_scout",
        "Paragrafen-Reiter",
        "clerk",
        _SCOUT,
        _MAP_SCOUT,
        {"shields": 3},
        ("clerk",) * 3,
        ("flak_1", "swarm", "e_laser", "e_missile"),
        (2, 7),
        11,
    ),
    _enemy(
        "clerk_big",
        "Paragrafen-Dschungel",
        "clerk",
        _FORK,
        _MAP_FORK,
        {"shields": 4, "medbay": 1},
        ("clerk",) * 4,
        ("flak_1", "missile_hull", "burst_2", "beam_pike"),
        (5, 8),
        16,
    ),
    # Automated
    _enemy(
        "auto_scout",
        "Automatische Umfrage",
        "auto",
        _FIGHTER,
        _MAP_FIGHTER,
        {"engines": 3, "oxygen": 1},
        (),
        ("e_laser", "laser_1", "laser_2", "e_missile"),
        (1, 6),
        8,
    ),
    _enemy(
        "auto_big",
        "Warteschleife 24/7",
        "auto",
        _SCOUT,
        _MAP_SCOUT,
        {"shields": 4, "drones": 2},
        (),
        ("e_burst", "beam_mini", "laser_2", "heavy_1", "missile_1"),
        (4, 8),
        12,
        drone_pool=("combat_1",),
    ),
]
ENEMIES: dict[str, ShipDef] = {e.id: e for e in _ENEMIES}

BOSS = ShipDef(
    "boss",
    "TOP 1 – Die Große Dauerbesprechung",
    "boss",
    (
        "WW.AABB.XX...",
        "WW.AABB.XX...",
        "CCDDEEFFGG...",
        "CCDDEEFFGGHHQ",
        "IIJJKKLLMMHHQ",
        "IIJJKKLLMM...",
        "YY.NNOO.ZZ...",
        "YY.NNOO.ZZ...",
    ),
    _rooms(
        "A:oxygen B:sensors C:engines D:medbay E:shields F:weapons G:drones H:doors Q:pilot I:cloaking "
        "J:teleporter K:mind L:hacking W:artillery_1 X:artillery_2 Y:artillery_3 Z:artillery_4"
    ),
    {
        "shields": 6,
        "engines": 4,
        "oxygen": 2,
        "weapons": 4,
        "medbay": 1,
        "pilot": 3,
        "sensors": 2,
        "doors": 3,
    },
    hull=22,
    reactor=40,
    crew=("human", "human", "clerk", "clerk", "human", "human", "crab"),
    weapons=("boss_laser", "boss_missile", "boss_beam", "boss_ion"),
    faction="zob",
    sprite="boss",
    desc="Das Flaggschiff der ZOB. Drei Tagesordnungspunkte trennen dich vom Feierabend.",
)

FACTION_NAMES = {
    "zob": "Zentrale Ordnungsbehörde",
    "pirate": "Piraten",
    "toast": "Toastoide",
    "crab": "Krabblonier",
    "dumpling": "Knödeloide",
    "lumen": "Lumenauten",
    "slime": "Glibberaner",
    "vacuum": "Saugoide",
    "clerk": "Paragrafianer",
    "auto": "Automaten",
}
