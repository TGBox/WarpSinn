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
    tagline="Solide. Verlässlich. Schon zweimal gesunken.",
    desc=(
        "Der Allrounder der Freien Randwelten. Dreischuss-Laser, Rakete, drei Menschen. Unter dem "
        "Lack stehen noch die Namen der letzten Crew."
    ),
)
_TOASTMASTER = ShipDef(
    "toastmaster",
    "Ersatzteillager",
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
    tagline="Nichts wird weggeworfen. Niemand.",
    desc=(
        "Bergungsschiff der Schrottlinge. Legt Schilde mit Ionen lahm und lässt Drohnen die "
        "Arbeit machen. Verletzte werden repariert, ob sie wollen oder nicht."
    ),
    unlock="Besiege den ersten Zwischenboss und erreiche Sektor 3.",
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
    tagline="Kommt vorbei. Klopft nicht. Frisst.",
    desc=(
        "Enterschiff der Krabblonier mit Teleporter. Ideal für alle, die ihren Feinden gern in "
        "die Augen sehen, bevor sie sie essen."
    ),
    unlock="Schalte in einer Reise auf 3 Schiffen die gesamte Besatzung aus.",
)
_KLOSSBRUEHE = ShipDef(
    "klossbruehe",
    "Grabstein",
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
    tagline="Hier ruht bald jemand anders.",
    desc=(
        "Ein bewaffneter Felsbrocken voller Raketen. Weicht selten aus, verzeiht aber viel. Wenn "
        "es brennt, wird es drinnen erst gemütlich."
    ),
    unlock="Gewinne in einer Reise 2 Kämpfe, während auf deinem Schiff Feuer brennt.",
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
    tagline="Am Ende des Tunnels. Mit Strahlenwaffe.",
    desc=(
        "Die Lumenauten versorgen das Schiff mit ihrem eigenen Leben. Ion knackt die Schilde, der "
        "Strahl trennt den Rest in Hälften."
    ),
    unlock="Erreiche Sektor 5.",
)
_SCHNECKENPOST = ShipDef(
    "schneckenpost",
    "Fremde Gedanken",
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
    tagline="Es wusste, dass du das hier liest.",
    desc=(
        "Spionageschiff der Glibberaner. Hackt Systeme und flüstert gegnerischen Crews ein, wen "
        "sie schon immer nicht mochten."
    ),
    unlock="Durchquere 2 Nebelsektoren in einem Durchlauf.",
)
_STAUBWOLKE = ShipDef(
    "staubwolke",
    "Atemlos",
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
    tagline="Luft gibt es am Nachbarschiff.",
    desc=(
        "Die Leerlinge brauchen keine Luft und bringen auch anderen bei, darauf zu verzichten. "
        "Öffne großzügig die Türen."
    ),
    unlock="Ersticke in einer Reise 8 Gegner im Vakuum.",
)
_AMTSSCHIMMEL = ShipDef(
    "amtsschimmel",
    "Erbschleicher",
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
    tagline="Nehmen Sie Platz. Zur letzten Ruhe.",
    desc=(
        "Mobiles Nachlassgericht der Paragrafianer. Wer hier entert, hinterlässt vorher bitte "
        "eine Unterschrift."
    ),
    unlock="Besiege die Endabrechnung mit 3 verschiedenen Schiffen.",
)
_LEISETRETER = ShipDef(
    "leisetreter",
    "Fahnenflucht",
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
    tagline="Hat keine Schilde. Hat Angst.",
    desc=(
        "Gestohlenes ZOB-Tarnschiff mit drei Deserteuren. Weicht aus, versteckt sich und schläft "
        "mit offenen Augen."
    ),
    unlock="Besiege die Endabrechnung mit einem beliebigen Schiff.",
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
        desc=(
            "Vier kleine Waffen, bunt zusammengewürfelte Überlebende. Gestorben wird nach "
            "Dienstschluss."
        ),
        tagline="Tot umfallen erst nach Schichtende.",
    ),
    replace(
        _TOASTMASTER,
        id="toastmaster_b",
        name="Organspender",
        weapons=("swarm", "ion_1"),
        drones=("defense_1", "guard_1"),
        crew=("toast", "toast", "toast"),
        desc="Schrot und Ionen, dazu ein Leibwächter. Gebaut aus den Spendern der letzten Reise.",
        tagline="Dein Teil lebt weiter.",
    ),
    replace(
        _ZWICKMUEHLE,
        id="zwickmuehle_b",
        name="Letzte Häutung",
        weapons=("laser_2", "bomb_small"),
        crew=("crab", "crab", "crab", "crab"),
        systems={**_ZWICKMUEHLE.systems, "sensors": 1, "engines": 3},
        missiles=14,
        desc="Vier Krabblonier, eine Bombe, kein Rückflugplan.",
        tagline="Wer übrig bleibt, isst.",
    ),
    replace(
        _KLOSSBRUEHE,
        id="klossbruehe_b",
        name="Krematorium",
        weapons=("bomb_fire", "laser_2"),
        augments=("fire_supp",),
        crew=("dumpling", "dumpling", "dumpling", "dumpling"),
        systems={**_KLOSSBRUEHE.systems, "teleporter": 1},
        reactor=8,
        missiles=14,
        desc="Erst anzünden, dann entern. Basaltlinge gehen durchs Feuer wie andere durch Regen.",
        tagline="Asche zu Asche, Schiff zu Schlacke.",
    ),
    replace(
        _LICHTBLICK,
        id="lichtblick_b",
        name="Kernschmelze",
        weapons=("ion_heavy", "beam_pike"),
        systems={**_LICHTBLICK.systems, "weapons": 4},
        reactor=6,
        desc="Kurzes Leben, langer Strahl. Bitte Abstand halten, vor allem die eigene Crew.",
        tagline="Brennt lichterloh. Mit Absicht.",
    ),
    replace(
        _SCHNECKENPOST,
        id="schneckenpost_b",
        name="Kopfweh",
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
        desc="Lässt Schiffe ganz und Besatzungen nicht.",
        tagline="Denk jetzt nicht an deinen Tod. Zu spät.",
    ),
    replace(
        _STAUBWOLKE,
        id="staubwolke_b",
        name="Letzter Atemzug",
        weapons=("ion_stun", "hull_1"),
        crew=("vacuum", "vacuum", "vacuum", "crab"),
        missiles=4,
        desc="Betäubt, öffnet, wartet. Es wird dann von allein still.",
        tagline="Einatmen. Ausatmen. Fertig.",
    ),
    replace(
        _AMTSSCHIMMEL,
        id="amtsschimmel_b",
        name="Nachlassgericht",
        weapons=("beam_halberd", "charge_1"),
        crew=("clerk", "clerk", "lumen"),
        systems={**_AMTSSCHIMMEL.systems, "weapons": 4},
        reactor=10,
        augments=("ion_armor",),
        desc="Teilt Schiffe gerecht unter den Erben auf. Mit einem Strahl.",
        tagline="Verstorbene haben das letzte Wort. Kurz.",
    ),
    replace(
        _LEISETRETER,
        id="leisetreter_b",
        name="Letzte Kugel",
        weapons=("beam_glaive",),
        systems={**_LEISETRETER.systems, "weapons": 4, "engines": 3},
        reactor=10,
        crew=("human", "human", "slime"),
        desc="Ein einziger, endgültiger Schuss. Bis dahin: nicht gefunden werden.",
        tagline="Einmal reicht.",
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
        "ZOB-Vollstrecker",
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
        "ZOB-Räumkommando",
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
        "ZOB-Sternlöscher",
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
        "Piraten-Schaluppe »Witwenmacher«",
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
        "Piratenschiff »Offene Rechnung«",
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
        "Piratenkreuzer »Kein Zeuge«",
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
        "Schrottlings-Ausschlachter",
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
        "Schrottlings-Schredder",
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
        "Krabblonier-Schlachtkahn",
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
        "Basaltlings-Brocken",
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
        "Basaltlings-Mausoleum",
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
        "Lumenauten-Irrlicht",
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
        "Lumenauten-Supernova",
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
        "Glibber-Lauscher",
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
        "Glibber-Albtraum",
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
        "Leerlings-Hülle",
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
        "Leerlings-Schlund",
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
        "Paragrafen-Henker",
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
        "Paragrafen-Gruft",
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
        "Verwaiste Killerdrohne",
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
        "Vergessene Todesmaschine",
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

# ------------------------------------------------------------ guardians of sector exits
_JAWS = (
    "..AABBCC..",
    "..AABBCC..",
    "DDEE......",
    "DDEEFFGGQ.",
    "HHIIFFGGQ.",
    "HHII......",
    "..JJKKLL..",
    "..JJKKLL..",
)
_BLOCK = (
    "AABBCCDD..",
    "AABBCCDD..",
    "EEFFGGHHQ.",
    "EEFFGGHHQ.",
    "IIJJKKLL..",
    "IIJJKKLL..",
)
_SPINE = (
    "..AABB..CC..",
    "..AABB..CC..",
    "DDEEFFGGHHQ.",
    "DDEEFFGGHHQ.",
    "..IIJJ..KK..",
    "..IIJJ..KK..",
)
_MAP_JAWS = (
    "A:oxygen B:sensors C:weapons D:engines E:shields F:medbay G:doors H:teleporter I:hacking "
    "J:drones K:mind L:cloaking Q:pilot"
)
_MAP_BLOCK = (
    "A:engines B:oxygen C:sensors D:weapons E:hacking F:shields G:medbay H:doors I:drones "
    "J:teleporter K:mind L:cloaking Q:pilot"
)
_MAP_SPINE = (
    "A:sensors B:oxygen C:weapons D:engines E:hacking F:shields G:medbay H:doors I:drones "
    "J:teleporter K:mind Q:pilot"
)


def _guard(
    id_: str,
    name: str,
    faction: str,
    plan: tuple[tuple[str, ...], str],
    systems: dict[str, int],
    crew: tuple[str, ...],
    weapons: tuple[str, ...],
    sector: int,
    hull: int,
    **extra: object,
) -> ShipDef:
    return _enemy(
        id_,
        name,
        faction,
        *plan,
        {"sensors": 2, "doors": 2, "medbay": 1, **systems},
        crew,
        (),
        (sector, sector),
        hull,
        weapons=weapons,
        **extra,
    )


_GUARDS = [
    _guard(
        "guard_pirate",
        "Die Letzte Mahnung",
        "pirate",
        (_JAWS, _MAP_JAWS),
        {"shields": 3, "engines": 3, "weapons": 4, "teleporter": 1},
        ("human", "crab", "human", "crab", "human"),
        ("laser_2", "e_missile"),
        2,
        16,
        boards=True,
    ),
    _guard(
        "guard_zob",
        "ZOB-Pfandsiegel",
        "zob",
        (_BLOCK, _MAP_BLOCK),
        {"shields": 3, "engines": 2, "weapons": 4, "drones": 2},
        ("human", "human", "clerk", "human"),
        ("e_burst", "ion_1", "beam_mini"),
        2,
        16,
        drones=("combat_1",),
    ),
    _guard(
        "guard_toast",
        "Der Schrottpapst",
        "toast",
        (_SPINE, _MAP_SPINE),
        {"shields": 3, "engines": 2, "weapons": 4, "medbay": 2},
        ("toast",) * 5,
        ("ion_1", "laser_2", "heavy_1"),
        2,
        18,
    ),
    _guard(
        "guard_dumpling",
        "Großmutter Gebirge",
        "dumpling",
        (_BLOCK, _MAP_BLOCK),
        {"shields": 5, "engines": 3, "weapons": 6, "medbay": 2},
        ("dumpling",) * 5,
        ("missile_2", "heavy_1", "e_burst", "laser_1"),
        5,
        27,
    ),
    _guard(
        "guard_lumen",
        "Die Totensonne",
        "lumen",
        (_SPINE, _MAP_SPINE),
        {"shields": 6, "engines": 4, "weapons": 6, "hacking": 1},
        ("lumen",) * 5,
        ("laser_2", "ion_1", "beam_pike", "e_laser"),
        5,
        21,
        augments=("shield_bubble",),
    ),
    _guard(
        "guard_clerk",
        "Das Jüngste Gericht",
        "clerk",
        (_JAWS, _MAP_JAWS),
        {"shields": 5, "engines": 4, "weapons": 6, "drones": 2, "mind": 1},
        ("clerk",) * 5,
        ("flak_1", "burst_2", "e_missile", "laser_1"),
        5,
        23,
        drones=("combat_1",),
    ),
]
GUARDS: dict[str, ShipDef] = {g.id: g for g in _GUARDS}
# Ships that only appear in events
SLAVER = _enemy(
    "slaver",
    "Sklavenschiff »Humankapital«",
    "slaver",
    _CRUISER,
    _MAP_CRUISER,
    {"teleporter": 1, "medbay": 1},
    ("human", "crab", "human", "slime"),
    _MIXED + ("bomb_stun", "heavy_1"),
    (1, 8),
    12,
    boards=True,
)

BOSS = ShipDef(
    "boss",
    "Die Endabrechnung",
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
    desc="Das Flaggschiff der ZOB. Hat 212 Welten gelöscht und rechnet gerade mit dir ab.",
)

FACTION_NAMES = {
    "zob": "Zentrale Ordnungsbehörde",
    "pirate": "Piraten",
    "toast": "Schrottlinge",
    "crab": "Krabblonier",
    "dumpling": "Basaltlinge",
    "lumen": "Lumenauten",
    "slime": "Glibberaner",
    "vacuum": "Leerlinge",
    "clerk": "Paragrafianer",
    "auto": "Automaten",
}
