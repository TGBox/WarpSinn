"""Fight introductions, victory lines, surrenders and quests."""

from __future__ import annotations

from src.core.event_defs import Event, leave, opt, out

FIGHT_INTROS: dict[str, tuple[str, ...]] = {
    "zob": (
        (
            "Ein ZOB-Schiff schaltet das Blaulicht ein. »Sie haben die Einladung zur Dauerbesprechung nicht beantwortet. "
            "Schweigen gilt als Zusage.«"
        ),
        "»Allgemeine Klemmbrettkontrolle!« Ein ZOB-Schiff fährt die Waffen aus, streng nach Dienstvorschrift.",
        "Ein ZOB-Beamter liest deine Rechte vor. Es sind keine.",
        "»Hier spricht die Zentrale Ordnungsbehörde. Ihr Schiff ist zu bunt.« Kampf.",
        "Das ZOB-Schiff wirft dir einen Strafzettel an die Scheibe. Er ist mit einer Rakete beschwert.",
    ),
    "pirate": (
        "»Harr! Geld oder Leben! Kartenzahlung ist möglich!«",
        "Piraten! Ihre Flagge zeigt einen Totenkopf, der sehr freundlich lächelt. Offenbar ein Druckfehler.",
        "Ein Piratenschiff mit Aufkleber »Baby an Bord« nimmt Kurs auf dich.",
        "»Wir sind die gefürchtetsten Piraten der Galaxis!« Im Hintergrund: »Kevin, hast du den Tank zugemacht?«",
        "Die Piraten entern erst mal den Funkkanal und spielen Akkordeon.",
    ),
    "toast": (
        "Ein Toastoiden-Schiff hält dich für eine Scheibe Vollkorn. Die Verwechslung ist nicht aufzuklären.",
        "»BRÄUNUNGSGRAD: MAXIMUM.« Die Toastoiden heizen ihre Waffen vor.",
        "»Sie haben unser Krümelfach beleidigt!« Hast du? Zu spät.",
    ),
    "crab": (
        "Krabblonier! Sie kommen seitlich angeflogen und klackern bedrohlich.",
        "»SCHNIPP SCHNAPP, SCHILDE AB!« Reimen können sie. Kämpfen leider auch.",
        "Ein Krabblonier-Schiff winkt mit einer Schere. Das ist kein Winken.",
    ),
    "dumpling": (
        "Ein Knödeloiden-Schiff rollt gemächlich in Schussposition. »Nur nicht hetzen. Ihr seid gleich dran.«",
        "»Ihr habt Ketchup an Bord. Wir riechen es. Ketzer!«",
        "Die Knödeloiden eröffnen das Feuer. Zwischen zwei Salven gibt es eine kurze Brotzeit.",
    ),
    "lumen": (
        "»Ihr strahlt nicht richtig!« Ein Lumenauten-Schiff blendet auf.",
        "Ein Lumenauten-Schiff fordert dich auf, dein Licht auszumachen. Dein Lebenslicht.",
        "»Wir bringen Erleuchtung. In Form von Strahlen. Sehr heißen Strahlen.«",
    ),
    "slime": (
        "»Wir wissen, dass ihr gerade ›Oh nein, Glibberaner‹ denkt.« Oh nein, Glibberaner.",
        "Ein Glibberaner-Schiff schmatzt heran. »Euer Passwort ist übrigens unsicher.«",
        "»Wir spüren Angst. Und Hunger. Und dass jemand die Herdplatte angelassen hat.«",
    ),
    "vacuum": (
        "Ein Saugoiden-Schiff rauscht heran. »FUSSEL ENTDECKT.« Du bist der Fussel.",
        "»Bitte Füße heben!« Die Saugoiden meinen es ernst.",
        "WRRRRRRRRRRRR. Mehr sagen sie nicht. Mehr müssen sie nicht sagen.",
    ),
    "clerk": (
        "»Ihr Antrag auf Weiterexistenz wurde abgelehnt.« Die Paragrafianer vollstrecken selbst.",
        "»Bitte füllen Sie dieses Formular aus, bevor wir Sie beschießen.« Ihnen fehlt ein Durchschlag. Zu spät.",
        "Ein Paragrafianer-Schiff rammt dir ein Aktenzeichen in die Flanke.",
    ),
    "auto": (
        "Ein unbemanntes Schiff: »Bitte bleiben Sie in der Leitung. Ihr Beschuss ist uns wichtig.«",
        "»Zum Beschossenwerden drücken Sie die Eins.« Du hast nichts gedrückt. »Sie haben die Eins gewählt.«",
        "Eine automatische Drohne: »Sind Sie ein Mensch? Wählen Sie alle Bilder mit Ampeln aus.« Das wird Krieg.",
    ),
}

VICTORY_LINES = (
    "Das gegnerische Schiff zerfällt in handliche Einzelteile.",
    "Bumm. Sehr viel Bumm. Du sammelst ein, was nicht mehr brennt.",
    "Von ihrem Schiff bleibt eine Türklingel übrig. Sie klingelt noch. Unheimlich.",
    "Die Trümmer treiben malerisch auseinander. Jemand macht ein Foto.",
    "Sieg! Die Bordkapelle (eine Mundharmonika) spielt einen Tusch.",
    "Der Gegner hat jetzt sehr viele Fenster und keine Wände.",
    "Du hinterlässt einen Zettel: »Sorry für den Kratzer.«",
)
CREW_KILL_LINES = (
    "Auf dem Schiff ist es still. Nur der Kühlschrank brummt noch. Ihr räumt ihn aus. Und alles andere auch.",
    "Ohne Besatzung ist es nur noch ein sehr großer Schrottkorb. Ihr nehmt alles mit, sogar die Tapete.",
    "Die Besatzung ist weg, das Schiff ist ganz. Das ist quasi ein Gebrauchtwagen.",
)
ESCAPE_LINES = (
    "Der Gegner springt davon und ruft noch: »Ihr hattet nur Glück!«",
    "Weg ist er. Ohne Verabschiedung. Unhöflich.",
)
SURRENDER_LINES = (
    "»STOPP! Wir geben auf! Hier, nehmt alles, auch die gute Tischdecke!«",
    "Eine weiße Unterhose wird aus der Luftschleuse geschwenkt.",
    "»Können wir das nicht wie Erwachsene lösen? Hier ist Schrott.«",
    "»Wir haben Kinder! Also, irgendwann mal. Vielleicht. Hier, Schrott!«",
)
FLEET_INTRO = (
    "Die ZOB-Flotte hat dich eingeholt. Hunderte Schiffe, alle mit Namensschild. Ein Elite-Jäger löst sich aus der "
    "Formation: »Schön, dass Sie es einrichten konnten.« Hier gibt es nichts zu holen, nur zu überleben. Lade den "
    "Sprungantrieb und verschwinde!"
)
BOSS_INTROS = (
    (
        "Da ist es: TOP 1, das Flaggschiff der ZOB. Ein fliegender Konferenzraum mit eigener Klimazone.\n\n"
        "»Willkommen zur Großen Dauerbesprechung. Tagesordnungspunkt eins: Begrüßung und Vernichtung.«"
    ),
    (
        "TOP 1 hat sich hinter eine Flipchart zurückgezogen und kommt nun mit Drohnen und Enterkommando wieder.\n\n"
        "»Tagesordnungspunkt zwei: Wir teilen uns jetzt in Kleingruppen auf.«"
    ),
    (
        "Halb zerfallen, aber wild entschlossen dreht TOP 1 bei. Die Lichter flackern. Die Beamerlampe glüht.\n\n"
        "»Letzter Tagesordnungspunkt: Sonstiges.« Alle an Bord halten den Atem an. Sonstiges dauert immer am längsten."
    ),
)
BOSS_BETWEEN = (
    (
        "Das Flaggschiff verliert einen Flügel und verschwindet in einer Wolke aus Handouts. Es ist noch nicht vorbei. "
        "Repariere, was du kannst, und jage es!"
    ),
    "»Wir machen eine kurze Pause. Fünf Minuten.« Es flieht erneut. Einmal noch!",
)

QUESTS = [
    Event(
        "quest_teapot",
        "Eine Dame in einem Ohrensessel (mit Triebwerken) bittet dich, ihre Teekanne zu ihrer "
        "Schwester zu bringen. »Vorsicht, die ist aus der Zeit vor dem Urknall. Der Henkel ist geklebt.«",
        (
            opt(
                "Die Kanne mitnehmen.",
                out(
                    "Du polsterst sie mit Socken. Ein Ziel erscheint auf der Karte.",
                    quest="quest_teapot_end",
                ),
            ),
            opt("»Ich bin kein Paketdienst.«", out("»Das sagen die auch immer.«")),
        ),
        kind="quest",
    ),
    Event(
        "quest_teapot_end",
        "Die Schwester öffnet. Sie sieht die Kanne. Sie sieht dich. Sie sieht den Henkel.",
        (
            opt(
                "Überreichen.",
                out(
                    "Sie weint vor Glück. Die Kanne enthielt das Familienvermögen, in Zuckerwürfeln aus reinem "
                    "Schrott.",
                    3,
                    scrap="huge",
                    augment="random",
                ),
                out(
                    "Der Henkel bricht. Sie zuckt mit den Schultern: »War eh Kitsch.« Du bekommst trotzdem etwas.",
                    1,
                    scrap="high",
                ),
            ),
        ),
        kind="quest_end",
        portrait="human",
    ),
    Event(
        "quest_band",
        "Eine Rockband hat ihren Tourbus verloren. Drei Musiker, ein Schlagzeug und ein Ego brauchen "
        "eine Mitfahrgelegenheit.",
        (
            opt(
                "Alle mitnehmen.",
                out(
                    "Dein Schiff ist jetzt laut. Ein Ziel erscheint auf der Karte.",
                    quest="quest_band_end",
                ),
            ),
            opt("»Ich höre nur Klassik.«", out("Sie spielen Klassik. Schlecht. Du fliehst.")),
        ),
        kind="quest",
    ),
    Event(
        "quest_band_end",
        "Das Konzert! 80.000 Fans. Der Bassist ist seekrank. »Kannst DU spielen? Es sind nur vier "
        "Töne!«",
        (
            opt(
                "Den Bass nehmen.",
                out(
                    "Du spielst drei davon richtig. Legendär! Man wirft dir Schrott, Rosen und eine Kanone zu.",
                    2,
                    scrap="high",
                    weapon="random",
                ),
                out(
                    "Du spielst alle vier. Gleichzeitig. Es entsteht ein neues Genre.",
                    1,
                    scrap="huge",
                ),
            ),
            opt(
                "Einen Krabblonier ans Schlagzeug setzen.",
                out(
                    "Vier Arme, zwei Scheren, null Gnade. Das Publikum tobt.",
                    scrap="huge",
                    drone="random",
                ),
                req="crew:crab",
            ),
        ),
        kind="quest_end",
        portrait="human",
    ),
    Event(
        "quest_egg",
        "Du findest ein riesiges Ei. Es tickt. Ein Schild sagt: »Bitte warm halten und nicht "
        "schütteln. Abholung nebenan.«",
        (
            opt(
                "Warm halten.",
                out(
                    "Deine Besatzung brütet abwechselnd. Ein Ziel erscheint auf der Karte.",
                    quest="quest_egg_end",
                ),
            ),
            opt(
                "Rührei.",
                out("Es war eine Eieruhr. Eine sehr große. Du verkaufst die Feder.", scrap="med"),
            ),
        ),
        kind="quest",
    ),
    Event(
        "quest_egg_end",
        "Am Zielort wartet ein zwei Kilometer großes Huhn. Es trägt eine Lesebrille und sieht "
        "besorgt aus.",
        (
            opt(
                "Das Ei zurückgeben.",
                out(
                    "Es schlüpft! Das Küken hält dich für seine Mutter, die Mutter hält dich für einen Helden. Sie "
                    "legt dir etwas Goldenes hin.",
                    2,
                    scrap="huge",
                    hull=5,
                ),
                out(
                    "Das Huhn umarmt dein Schiff. Es knackt. Aber es war lieb gemeint.",
                    1,
                    hull=-3,
                    scrap="huge",
                ),
            ),
            opt(
                "Lösegeld verlangen.",
                out(
                    "Ein zwei Kilometer großes Huhn ist kein guter Verhandlungsgegner.",
                    fight="pirate",
                ),
            ),
        ),
        kind="quest_end",
    ),
    Event(
        "quest_spy",
        "Ein Mann im Trenchcoat, unter dem offensichtlich zwei Toastoide übereinanderstehen, flüstert: "
        "»Der Aal fliegt um Mitternacht.«",
        (
            opt(
                "»Aber die Marmelade friert im Mai.«",
                out(
                    "»Bei allen Krümeln, du bist es!« Geheime Koordinaten "
                    "erscheinen auf deiner Karte.",
                    quest="quest_spy_end",
                ),
            ),
            opt(
                "»Seid ihr zwei Toaster?«",
                out(
                    "»NEIN.« Der obere fällt herunter. Sie laufen weg und lassen den "
                    "Mantel da. In der Tasche: Geld.",
                    scrap="low",
                ),
            ),
        ),
        kind="quest",
    ),
    Event(
        "quest_spy_end",
        "Das Geheimversteck! Tarnnetze, Codewörter und ein Prototyp unter einem Tischtuch.",
        (
            opt(
                "Das Tischtuch wegziehen.",
                out(
                    "Das Geschirr bleibt stehen! Applaus. Und darunter: modernste Technik.",
                    2,
                    augment="random",
                    upgrade="random",
                ),
                out(
                    "Die ZOB war schneller. Sie sitzt unter dem Tisch.",
                    1,
                    fight="zob",
                    win=out("Der Prototyp gehört dir.", augment="random", weapon="random"),
                ),
            ),
        ),
        kind="quest_end",
        portrait="toast",
    ),
    Event(
        "quest_lost_soul",
        "Ein Rekrut der Feierabend-Föderation hat sich verflogen. »Ich sollte Milch holen. Das war "
        "vor vier Jahren.«",
        (
            opt(
                "Ihm den Heimweg zeigen.",
                out(
                    "»Folgt mir, ich kenne eine Abkürzung!« Kennt er nicht. Ein Ziel "
                    "erscheint auf der Karte.",
                    quest="quest_milk",
                ),
            ),
            opt(
                "Ihm Milch geben.",
                out(
                    "Er salutiert mit Tränen in den Augen und gibt dir das Wechselgeld von "
                    "vier Jahren, mit Zinsen.",
                    scrap="med",
                ),
            ),
        ),
        kind="quest",
        portrait="human",
    ),
    Event(
        "quest_milk",
        "Eine Kuh im Weltraum. Sie trägt einen Helm. Der Rekrut flüstert: »Das ist sie.«",
        (
            opt(
                "Melken.",
                out(
                    "Du erhältst Milch, Ruhm und die Loyalität eines sehr verwirrten Rekruten.",
                    2,
                    crew="human",
                    scrap="high",
                ),
                out(
                    "Die Kuh gehört Piraten. Natürlich tut sie das.",
                    1,
                    fight="pirate",
                    win=out(
                        "Die Kuh muht dankbar und gibt dir Flankenschutz. Und Milch.",
                        crew="human",
                        scrap="high",
                        hull=5,
                    ),
                ),
            ),
        ),
        kind="quest_end",
        portrait="human",
    ),
]

UNLOCK_LINE = "Neues Schiff im Hangar: {name}!"
MISC = [
    Event(
        "store_ad",
        "Ein Lautsprecher plärrt: »Heute im Angebot: ALLES. Gestern auch.«",
        (leave(),),
        kind="empty",
    ),
]
