"""Crew species, names and what they mumble all day."""

from __future__ import annotations

from src.core.defs import SpeciesDef

_ALL = [
    SpeciesDef(
        "human", "Mensch", "Menschen",
        "In allem durchschnittlich, außer im Beschweren. Lernt dafür schneller.",
        ("Lernt 25 % schneller", "Günstig im Unterhalt"), learn=1.25, cost=45,
        names=("Uwe", "Gisela", "Torben", "Chantal", "Heinz", "Ulrike", "Jürgen", "Mandy", "Klaus-Dieter",
               "Annegret", "Ronny", "Sabine", "Detlef", "Beate", "Kevin", "Roswitha", "Horst", "Yvonne",
               "Malte", "Hannelore"),
        barks=("Ist noch Kaffee da?", "Ich hab Rücken.", "Früher war mehr Lametta.",
               "Das haben wir schon immer so gemacht.", "Wer hat meinen Joghurt gegessen?",
               "Muss ja.", "Mahlzeit!", "Ich bin nur hier wegen der Betriebsrente."),
    ),
    SpeciesDef(
        "toast", "Toastoid", "Toastoide",
        "Empfindungsfähiges Küchengerät. Repariert doppelt so schnell, kämpft aber nur mit Krümeln.",
        ("Repariert 2× so schnell", "50 % Nahkampfschaden"), repair=2.0, combat=0.5, cost=50, robot=True,
        names=("Krossi", "Bräunungsgrad 4", "Sir Toastalot", "Knusper", "Brezel", "Auftau-Olaf", "Krümelus",
               "Sandwicha", "Weißbrot-Werner", "Röstana"),
        barks=("PLING!", "Bräunungsgrad bestätigt.", "Bitte Krümelfach leeren.", "Ich fühle mich warm.",
               "Auftaustufe aktiv.", "Kein Metall einführen!"),
    ),
    SpeciesDef(
        "crab", "Krabblonier", "Krabblonier",
        "Kämpft gern, läuft schnell, geht aber nur seitlich durch Türen. Reparieren? Mit Scheren?",
        ("150 % Nahkampfschaden", "20 % schneller", "Repariert halb so schnell"), speed=1.2, repair=0.5,
        combat=1.5, cost=55,
        names=("Scherlock", "Krabbert", "Zwicki", "Schnippschnapp", "Garnela", "Kneifer-Karl", "Hummeline",
               "Scampi der Schreckliche", "Panzerine"),
        barks=("Schnipp. Schnapp.", "Seitwärts ist auch vorwärts!", "Ich könnte jemanden zwicken.",
               "Wer hat »Cocktailsoße« gesagt?", "Meine Schere juckt."),
    ),
    SpeciesDef(
        "dumpling", "Knödeloid", "Knödeloide",
        "Runde Persönlichkeit mit 150 Leben. Feuer macht ihn nur knuspriger. Rollt gemütlich.",
        ("150 Leben", "Immun gegen Feuer", "Halb so schnell"), hp=150, speed=0.55, fire_immune=True,
        cost=55,
        names=("Semmel", "Klößchen", "Kartoffel-Karl", "Dampfnudel", "Serviette", "Böhmi", "Leberta",
               "Gnocchi der Weise", "Speck-Sepp"),
        barks=("Mir ist mollig.", "Nur nicht hetzen.", "Hat jemand Soße?", "Ich ziehe noch.",
               "Innen bin ich ganz weich."),
    ),
    SpeciesDef(
        "lumen", "Lumenaut", "Lumenauten",
        "Wandelnde Glühbirne. Liefert dem Raum eine Energieeinheit und hält sich für erleuchtet.",
        ("+1 Energie im Raum", "70 Leben"), hp=70, power=1, cost=60,
        names=("Lux", "Wattilda", "Halogena", "Ampere", "Filamento", "Diodor", "E27", "Sparbert", "Neona"),
        barks=("Mir geht ein Licht auf.", "Bitte nicht reindrehen.", "Ich strahle, also bin ich.",
               "Dimmen ist Diskriminierung!", "Watt willst du?"),
    ),
    SpeciesDef(
        "slime", "Glibberaner", "Glibberaner",
        "Telepathischer Wackelpudding. Spürt Lebensformen und ist immun gegen Gedankenkontrolle.",
        ("Sieht benachbarte Räume und Lebensformen", "Immun gegen Gedankenkontrolle"), telepathic=True,
        cost=50,
        names=("Blubb", "Waldmeister", "Schlabberin", "Gelantinus", "Glibbertina", "Wabbel", "Pudding-Paul",
               "Qualle", "Schmodder"),
        barks=("Ich weiß, was du denkst. Pfui.", "Blubb.", "Nicht umrühren!", "Ich habe heute eine Haut.",
               "Du denkst schon wieder an Käse."),
    ),
    SpeciesDef(
        "vacuum", "Saugoid", "Saugoide",
        "Verwandter des Staubsaugers. Atmet nicht, saugt dafür allen anderen die Luft weg.",
        ("Braucht keinen Sauerstoff", "Saugt Sauerstoff aus dem Raum", "15 % langsamer"), speed=0.85,
        needs_air=False, drains_air=True, cost=50, robot=True,
        names=("Kobalt", "Düse", "Beutel-Bernd", "Fusselfrida", "Zyklon", "Saugfried", "Hoovard", "Teppi"),
        barks=("Hier hat ewig keiner gesaugt.", "WRRRRRRR.", "Mein Beutel ist voll.",
               "Fussel gesichtet.", "Luft wird überbewertet."),
    ),
    SpeciesDef(
        "clerk", "Paragrafianer", "Paragrafianer",
        "Lebende Aktenschränke. Gegner im selben Raum müssen erst Formulare ausfüllen und kämpfen langsamer.",
        ("Gegner im Raum: −40 % Tempo und Schaden", "120 Leben", "10 % langsamer"), hp=120, speed=0.9,
        slows_enemies=True, cost=65,
        names=("Oberrat Stempel", "Frau Durchschlag", "Aktenzeichen XII", "Referent Büroklammer",
               "Fr. Vordruck", "Herr Ablage", "Amtfried", "Paragraphia"),
        barks=("Haben Sie eine Nummer gezogen?", "Dafür bin ich nicht zuständig.", "Formular 27b fehlt.",
               "Wir schließen um zwölf.", "Das braucht einen Stempel."),
    ),
    # Robots used by drones
    SpeciesDef("bot_repair", "Hausmeisterdrohne", "Hausmeister", "", (), hp=60, speed=0.9, repair=2.0,
               combat=0.0, needs_air=False, cost=0, names=("Hausmeister",),
               barks=("*pfeift*", "Des mach i nachher.", "Wer hat des so eingebaut?"), robot=True),
    SpeciesDef("bot_guard", "Blechwachhund", "Wachhunde", "", (), hp=150, speed=1.0, repair=0.0, combat=1.3,
               needs_air=False, cost=0, names=("Rex 9000",), barks=("Wuff (metallisch).",), robot=True),
    SpeciesDef("bot_boarder", "Vertreterdrohne", "Vertreter", "", (), hp=150, speed=0.8, repair=0.0,
               combat=1.4, needs_air=False, cost=0, names=("Vertreter",),
               barks=("Haben Sie kurz Zeit?", "Nur ein Vorführgerät!", "Unverbindlich!"), robot=True),
]
SPECIES: dict[str, SpeciesDef] = {s.id: s for s in _ALL}
PLAYABLE = [s.id for s in _ALL if not s.id.startswith("bot_")]

SKILLS = {
    "pilot": "Pilot", "engines": "Triebwerke", "shields": "Schilde", "weapons": "Waffen",
    "repair": "Reparatur", "combat": "Nahkampf",
}
SKILL_XP = {"pilot": 14, "engines": 14, "shields": 45, "weapons": 55, "repair": 16, "combat": 7}

SITUATION_BARKS: dict[str, tuple[str, ...]] = {
    "fire": ("Es brennt! Wer grillt hier?!", "Riecht nach Toast. Oh nein.", "FEUER! Und keiner hat Marshmallows!",
             "Der Rauchmelder hat Urlaub."),
    "breach": ("Es zieht!", "Wer hat das Fenster offen gelassen?", "Da ist jetzt ein Loch. Ein großes."),
    "no_air": ("Kann mal wer ... lüften ...", "Die Luft ... ist raus ...", "*hust* Alles gut *hust*"),
    "fight": ("Raus aus meinem Schiff!", "Schuhe ausziehen!", "Hausfriedensbruch!", "Das gibt eine Anzeige!"),
    "hit": ("Das war Absicht!", "Mein Kaffee!", "Au! Das Schiff meine ich.", "Wer zahlt das jetzt?",
            "Die Versicherung wird das lieben."),
    "miss": ("Daneben! Hihi.", "Zack, ausgewichen!", "Üben, üben, üben!"),
    "win": ("Feierabend!", "Und wer räumt das auf?", "Schrott! Wie Weihnachten!", "Das kommt in den Lebenslauf."),
    "hurt": ("Aua. Offiziell aua.", "Ich brauche ein Pflaster. Ein großes.", "Ich melde mich krank."),
    "stun": ("Zzz ...", "Folie 38 ...", "Nur fünf Minuten ..."),
    "charm": ("Ich liebe diesen Jingle!", "Kaufen! Kaufen! Kaufen!", "La la laaa ..."),
    "jump": ("Festhalten!", "Mir wird schlecht.", "Sind wir schon da?"),
    "cloak": ("Pssst!", "Wir sind ein Busch.", "Niemand atmet!"),
}
