"""All ship weapons."""

from __future__ import annotations

from src.core.defs import WeaponDef

RED = (255, 84, 84)
ORANGE = (255, 160, 60)
CYAN = (90, 210, 255)
GREEN = (120, 255, 140)
PINK = (255, 110, 220)
YELLOW = (255, 230, 90)
VIOLET = (180, 120, 255)

_ALL = [
    # Lasers
    WeaponDef("laser_1", "Höflicher Laser", "laser", 1, 9, 20,
              "Ein Schuss. Entschuldigt sich beim Einschlag.", fire=0.1, color=RED),
    WeaponDef("laser_2", "Zwiegespräch", "laser", 1, 11, 45,
              "Zwei Schüsse, damit sich der erste nicht einsam fühlt.", shots=2, fire=0.1, color=RED),
    WeaponDef("burst_2", "Dreisatz", "laser", 2, 12, 70,
              "Drei Schüsse. Mathematisch einwandfrei, menschlich fragwürdig.", shots=3, fire=0.1,
              color=RED),
    WeaponDef("burst_3", "Fünf-Minuten-Terrine", "laser", 4, 18, 95,
              "Fünf Schüsse. Dauert zum Glück nur 18 Sekunden.", shots=5, fire=0.1, color=RED, rarity=3),
    WeaponDef("heavy_1", "Dicke Berta-Diode", "laser", 1, 9, 55,
              "Ein Schuss mit doppelter Wucht und halbem Feingefühl.", damage=2, fire=0.3, breach=0.3,
              color=ORANGE),
    WeaponDef("heavy_2", "Doppelter Hammer", "laser", 3, 13, 70,
              "Zwei schwere Schüsse. Der Handwerker kommt zwischen 8 und 18 Uhr.", damage=2, shots=2,
              fire=0.3, breach=0.3, color=ORANGE, rarity=2),
    WeaponDef("hull_1", "Hüllentratsch", "laser", 2, 14, 55,
              "Zwei Schüsse. Doppelter Hüllenschaden in Räumen ohne System. Lästert über Tapeten.",
              shots=2, hull_bonus=True, breach=0.2, color=YELLOW),
    WeaponDef("hull_2", "Abrissbirne 3000", "laser", 3, 15, 75,
              "Drei Schüsse gegen leere Räume. Hasst Gästezimmer.", shots=3, hull_bonus=True,
              breach=0.3, color=YELLOW, rarity=3),
    WeaponDef("charge_1", "Sparschwein-Laser", "laser", 1, 6, 55,
              "Speichert bis zu zwei Schüsse. Danach wird geschlachtet.", charges=2, fire=0.1, color=PINK,
              rarity=2),
    WeaponDef("charge_2", "Bausparvertrag", "laser", 3, 5.5, 75,
              "Speichert bis zu vier Schüsse. Zuteilungsreif nach 22 Sekunden.", charges=4, fire=0.1,
              color=PINK, rarity=3),
    WeaponDef("chain", "Kettenbrief", "laser", 2, 15, 65,
              "Zwei Schüsse. Lädt nach jeder Salve schneller. Sende ihn an zehn Schiffe weiter!",
              shots=2, fire=0.1, color=PINK, rarity=3),
    # Ion
    WeaponDef("ion_1", "Statikpulli", "ion", 1, 8, 30,
              "Einmal über den Teppich schlurfen und anfassen. Legt Systeme kurz lahm.", damage=0, ion=1,
              color=CYAN),
    WeaponDef("ion_2", "Kaltes Wetter Mk II", "ion", 3, 6.5, 70,
              "Schnelle Ionenschüsse. Der Gegner bekommt Frisurprobleme.", damage=0, ion=1, color=CYAN,
              rarity=3),
    WeaponDef("ion_heavy", "Steuerprüfung", "ion", 2, 13, 45,
              "Zwei Ionenschaden. Danach geht erst mal gar nichts mehr.", damage=0, ion=2, color=CYAN),
    WeaponDef("ion_stun", "Montagmorgen", "ion", 1, 10, 35,
              "Ion plus zehn Sekunden Betäubung. Niemand ist darauf vorbereitet.", damage=0, ion=1,
              stun=10, color=CYAN, rarity=2),
    WeaponDef("ion_charge", "Angestaute Gefühle", "ion", 2, 6, 60,
              "Speichert bis zu drei Ionenschüsse. Reden wäre auch gegangen.", damage=0, ion=1,
              charges=3, color=CYAN, rarity=3),
    # Beams (never miss, are weakened by shields)
    WeaponDef("beam_mini", "Laserpointer", "beam", 1, 12, 20,
              "Kurzer Strahl. Katzen auf dem Zielschiff drehen durch.", damage=1, length=2, color=ORANGE),
    WeaponDef("beam_pike", "Textmarker", "beam", 2, 16, 55,
              "Langer, dünner Strahl. Alles ist wichtig!", damage=1, length=6, color=YELLOW),
    WeaponDef("beam_halberd", "Rotstift", "beam", 3, 17, 65,
              "Zwei Schaden pro Raum. Korrigiert auch Panzerung.", damage=2, length=4, fire=0.1, color=RED,
              rarity=2),
    WeaponDef("beam_glaive", "Endgültiger Bescheid", "beam", 4, 25, 95,
              "Drei Schaden pro Raum. Widerspruch zwecklos.", damage=3, length=4, fire=0.1, color=PINK,
              rarity=4),
    WeaponDef("beam_fire", "Raclette-Strahl", "beam", 2, 20, 50,
              "Macht keinen Schaden, aber alles schön warm. Setzt jeden Raum in Brand.", damage=0,
              length=4, fire=1.0, color=ORANGE, rarity=2),
    WeaponDef("beam_bio", "Montagslaune", "beam", 2, 16, 50,
              "Verschont das Schiff, verletzt nur Gefühle. Und Besatzung. 60 Schaden.", damage=0,
              length=4, crew_damage=60, color=GREEN, rarity=3),
    WeaponDef("beam_hull", "Tapetenlöser", "beam", 2, 14, 65,
              "Doppelter Schaden in Räumen ohne System.", damage=1, length=4, hull_bonus=True,
              color=YELLOW, rarity=3),
    # Missiles (ignore shields)
    WeaponDef("missile_1", "Beschwerdebrief", "missile", 1, 9, 20,
              "Durchdringt Schilde und Spamfilter.", damage=2, pierce=9, ammo=1, fire=0.1, breach=0.1,
              color=ORANGE),
    WeaponDef("missile_2", "Einschreiben mit Rückschein", "missile", 1, 11, 38,
              "Drei Schaden. Muss persönlich angenommen werden.", damage=3, pierce=9, ammo=1, fire=0.3,
              breach=0.1, color=ORANGE),
    WeaponDef("missile_3", "Paketbombe (Nachbar)", "missile", 3, 14, 65,
              "Zwei Raketen mit je zwei Schaden. Wurde beim Nachbarn abgegeben.", damage=2, shots=2,
              pierce=9, ammo=1, fire=0.2, breach=0.2, color=ORANGE, rarity=3),
    WeaponDef("missile_breach", "Frischluftzufuhr", "missile", 3, 22, 65,
              "Vier Schaden und ein garantiertes Loch. Stoßlüften!", damage=4, pierce=9, ammo=1,
              fire=0.3, breach=1.0, color=RED, rarity=4),
    WeaponDef("missile_hull", "Wurfzelt", "missile", 2, 15, 50,
              "Zwei Schaden, doppelt in leeren Räumen. Passt nie wieder in die Tüte.", damage=2,
              pierce=9, ammo=1, hull_bonus=True, breach=0.3, color=YELLOW, rarity=2),
    # Bombs (teleport straight into the room, ignore shields)
    WeaponDef("bomb_small", "Tischfeuerwerk", "bomb", 1, 13, 30,
              "Erscheint im Raum. Zwei Systemschaden, kein Hüllenschaden, viel Konfetti.", damage=0,
              system_damage=2, crew_damage=30, ammo=1, pierce=9, color=YELLOW),
    WeaponDef("bomb_fire", "Fondue-Bombe", "bomb", 2, 15, 45,
              "Setzt den Raum in Brand. Wer sein Brot verliert, muss singen.", damage=0, crew_damage=30,
              ammo=1, pierce=9, fire=3.0, color=ORANGE),
    WeaponDef("bomb_breach", "Locher XXL", "bomb", 2, 9, 50,
              "Reißt ein sauberes Loch, zwei Systemschaden. DIN-gerecht.", damage=0, system_damage=1,
              crew_damage=15, ammo=1, pierce=9, breach=1.0, color=RED, rarity=2),
    WeaponDef("bomb_ion", "Stromausfall to go", "bomb", 1, 22, 55,
              "Vier Ionenschaden direkt am Verbraucher.", damage=0, ion=4, crew_damage=0, ammo=1,
              pierce=9, color=CYAN, rarity=2),
    WeaponDef("bomb_heal", "Hustenbonbon-Granate", "bomb", 1, 18, 40,
              "Heilt eigene Besatzung im Zielraum. Schmeckt nach Oma.", damage=0, crew_damage=-60,
              ammo=1, pierce=9, color=GREEN, rarity=3),
    WeaponDef("bomb_repair", "Heimwerker-Wurfset", "bomb", 1, 14, 40,
              "Repariert zwei Balken im Zielraum. Ja, auch beim Gegner. Bitte aufpassen.", damage=0,
              system_damage=-2, crew_damage=0, ammo=1, pierce=9, color=GREEN, rarity=3),
    WeaponDef("bomb_stun", "Powerpoint-Granate", "bomb", 1, 15, 45,
              "Alle im Raum schlafen 15 Sekunden lang ein. Folie 1 von 148.", damage=0, stun=15,
              crew_damage=0, ammo=1, pierce=9, color=VIOLET, rarity=2),
    # Flak
    WeaponDef("flak_1", "Konfettikanone", "flak", 2, 10, 65,
              "Drei Splitter mit großer Streuung. Muss hinterher jemand auffegen.", shots=3,
              color=VIOLET),
    WeaponDef("flak_2", "Besteckschublade", "flak", 3, 21, 80,
              "Sieben Splitter: Gabeln, Löffel, ein Korkenzieher.", shots=7, color=VIOLET, rarity=3),
    WeaponDef("swarm", "Kaffeesatz-Schrot", "flak", 1, 9, 40,
              "Zwei Splitter Arabica. Weckt Tote und Schildgeneratoren.", shots=2, color=VIOLET),
    # Enemy exclusives
    WeaponDef("e_laser", "Dienstlaser", "laser", 1, 11, 20, "Standardausführung, Farbe grau.",
              color=RED, rarity=0),
    WeaponDef("e_burst", "Dienstlaser in dreifacher Ausfertigung", "laser", 2, 15, 50,
              "Original, Durchschlag, Ablage.", shots=3, color=RED, rarity=0),
    WeaponDef("e_missile", "Mahnschreiben", "missile", 1, 15, 20, "Letzte Mahnung.", damage=2, pierce=9,
              ammo=1, breach=0.1, color=ORANGE, rarity=0),
    # Boss artillery
    WeaponDef("boss_laser", "Tagesordnung", "laser", 1, 13, 0, "Punkt eins bis drei.", shots=3,
              color=RED, rarity=0),
    WeaponDef("boss_missile", "Protokollrakete", "missile", 1, 17, 0, "Drei Exemplare.", damage=2,
              shots=2, pierce=9, color=ORANGE, rarity=0),
    WeaponDef("boss_beam", "Overheadprojektor", "beam", 1, 22, 0, "Blendet alle.", damage=1, length=6,
              color=YELLOW, rarity=0),
    WeaponDef("boss_ion", "Mikrofonrückkopplung", "ion", 1, 9, 0, "Fiiiiiep.", damage=0, ion=1,
              color=CYAN, rarity=0),
    WeaponDef("boss_surge", "Sonstiges", "laser", 1, 26, 0,
              "Der Punkt, an dem alle dachten, es sei vorbei.", shots=8, color=PINK, rarity=0),
]

WEAPONS: dict[str, WeaponDef] = {w.id: w for w in _ALL}
KIND_NAMES = {
    "laser": "Laser", "ion": "Ionenwaffe", "beam": "Strahl", "missile": "Rakete", "bomb": "Bombe",
    "flak": "Splitter",
}


def stats_text(w: WeaponDef) -> list[str]:
    """Human readable stat lines for tooltips and shops."""
    lines = [f"{KIND_NAMES[w.kind]} · {w.power} Energie · {w.cooldown:g} s Ladezeit"]
    parts = []
    if w.damage:
        parts.append(f"{w.damage} Schaden" + (f" × {w.shots}" if w.shots > 1 else ""))
    elif w.shots > 1:
        parts.append(f"{w.shots} Schüsse")
    if w.system_damage > 0:
        parts.append(f"{w.system_damage} Systemschaden")
    if w.system_damage < 0:
        parts.append(f"repariert {-w.system_damage}")
    if w.ion:
        parts.append(f"{w.ion} Ionenschaden")
    if w.crew_damage:
        parts.append(f"{w.crew_damage:g} Besatzungsschaden" if w.crew_damage > 0
                     else f"heilt {-w.crew_damage:g}")
    if w.length:
        parts.append(f"Strahllänge {w.length}")
    if w.charges > 1:
        parts.append(f"speichert {w.charges} Schüsse")
    if parts:
        lines.append(" · ".join(parts))
    extras = []
    if w.pierce:
        extras.append("ignoriert Schilde")
    if w.fire:
        extras.append(f"Brand {min(100, int(w.fire * 100))} %")
    if w.breach:
        extras.append(f"Hüllenbruch {int(w.breach * 100)} %")
    if w.stun:
        extras.append(f"betäubt {w.stun:g} s")
    if w.hull_bonus:
        extras.append("Leerraum-Bonus")
    if w.ammo:
        extras.append(f"braucht {w.ammo} Rakete")
    if extras:
        lines.append(" · ".join(extras))
    return lines
