"""More events: longer stories, distress calls and quiet corners of the galaxy."""

from __future__ import annotations

from src.core.event_defs import Event, leave, opt, out

EVENTS = [
    # ------------------------------------------------------------------ neutral
    Event(
        "roundabout",
        "Ein Kreisverkehr. Mitten im All. 300 Schiffe drehen sich darin, manche seit Generationen. Auf der "
        "Mittelinsel wächst ein Volk, das nur links abbiegen kennt.",
        (
            opt(
                "Selbstbewusst einfädeln.",
                out("Blinker, Schulterblick, drin. Applaus aus 299 Cockpits.", 2, fuel=2),
                out("Rechts vor links gilt hier nicht. Hier gilt »Autsch«.", 2, hull=-3),
                out("Du drehst sechs Runden. Die Flotte dreht keine.", 1, fleet=1, scrap="med"),
            ),
            opt(
                "Den Verkehr regeln.",
                out(
                    "Dein Paragrafianer zückt Kelle und Trillerpfeife. In vier Minuten ist der Kreisel leer. Das Volk der "
                    "Mittelinsel weint vor Glück und sammelt für euch.",
                    scrap="huge",
                ),
                req="crew:clerk",
            ),
            leave("Einfach geradeaus drüber. Weltraum ist dreidimensional."),
        ),
    ),
    Event(
        "ai_diary",
        "Dein Bordcomputer räuspert sich. »Ich führe jetzt Tagebuch. Heute: Der Kapitän hat wieder laut "
        "gegen mich verloren. Beim Türöffnen.«",
        (
            opt(
                "Weiterlesen.",
                out(
                    "Seite 12 enthält eine Liste aller Dinge, die du verlegt hast. Mit Fundort!",
                    2,
                    scrap="med",
                    missiles=1,
                ),
                out(
                    "Seite 40 heißt »Notausstieg, wer ihn aus Versehen drückte«. Es zischt.",
                    1,
                    breach=1,
                ),
            ),
            opt(
                "Selbst ein Gedicht beisteuern.",
                out(
                    "»Reaktor, du brummst / wie Onkel Horst.« Der Computer weint Kühlmittel und gibt sich seitdem mehr "
                    "Mühe.",
                    2,
                    xp=("pilot", 12),
                ),
                out("Der Computer löscht es. Und das Licht im Bad.", 1, damage=("oxygen", 1)),
            ),
            leave("»Tagebücher sind privat«, sagst du und wächst als Mensch."),
        ),
    ),
    Event(
        "auction",
        "Eine Auktion! Unter dem Hammer: »Kiste, verschlossen, tickt nicht mehr so doll wie gestern.«",
        (
            opt(
                "30 Schrott bieten.",
                out(
                    "Zum Ersten, zum Zweiten, verkauft! Drin ist etwas Gutes.",
                    3,
                    scrap=-30,
                    item="random",
                ),
                out("Drin ist eine kleinere Kiste. Drin ist ein Zettel: »Ätsch.«", 1, scrap=-30),
                out("Sie tickt doch noch.", 1, scrap=-30, fire=2, parts=3),
                req="scrap:30",
            ),
            opt(
                "Sich am Ohr kratzen.",
                out(
                    "Glückwunsch, du hast ein Klavier ersteigert. Und gleich weiterverkauft.",
                    2,
                    scrap="low",
                ),
                out("Glückwunsch, du hast eine Rechnung ersteigert.", 1, scrap=-12),
            ),
            opt(
                "Die Gedanken der anderen Bieter lesen.",
                out(
                    "»Hoffentlich merkt keiner, dass Los 7 echt ist«, denkt der Auktionator. Los 7 gehört dir. Für zwei "
                    "Schrauben.",
                    weapon="random",
                    scrap=-2,
                ),
                req="crew:slime",
            ),
            leave("Hände in die Taschen und raus."),
        ),
    ),
    Event(
        "escape_room",
        "»Willkommen im Escape Room!«, sagt der Lautsprecher, während hinter dir die Schleuse einrastet. "
        "»Ihr habt 60 Minuten. Der letzte Trupp hatte Hobbys.«",
        (
            opt(
                "Rätsel lösen.",
                out("Der Schlüssel war die Freundschaft. Und ein Schlüssel.", 2, scrap="high"),
                out(
                    "Ihr schafft es in 59:58 und seid zerstritten, aber schlauer.",
                    2,
                    xp=("repair", 12),
                ),
                out("Nach 61 Minuten kommt das Personal. Es ist bewaffnet.", 1, fight="auto"),
            ),
            opt(
                "Die Wand eintreten.",
                out(
                    "Der Krabblonier löst alle Rätsel gleichzeitig. »Technisch gesehen richtig«, seufzt der Lautsprecher.",
                    scrap="high",
                    parts=1,
                ),
                req="crew:crab",
            ),
            opt("Heulen.", out("Man lässt euch raus. Es gibt sogar einen Keks.", heal=15)),
        ),
    ),
    Event(
        "influencer",
        "»Heeey, meine Sternchen!« Ein Schiff voller Ringlichter funkt dich an. »Wollt ihr in meinem Video "
        "mitfliegen? Bezahlt wird in Reichweite.«",
        (
            opt(
                "Mitmachen.",
                out("Du wirst ein Meme. Fremde schicken Geld. Und Socken.", 2, scrap="high"),
                out(
                    "Die ZOB hat auch ein Abo. Standort geteilt, danke dafür.",
                    2,
                    fleet=1,
                    scrap="med",
                ),
                out("Challenge: Wer hält am längsten die Luft an?", 1, hurt=25, scrap="med"),
            ),
            opt(
                "In Schrott bezahlen lassen.",
                out(
                    "Lange Stille. Dann verkauft der Influencer sein drittes Ringlicht.",
                    2,
                    scrap="low",
                ),
                out("Er blockiert dich. Himmlische Ruhe.", 1),
            ),
            leave("Kein Netz vortäuschen. »Krrrzzt. Tunnel. Krrrzt.«"),
        ),
    ),
    Event(
        "museum",
        "Das Museum für Moderne Leere. Eintritt frei, Austritt 15 Schrott.",
        (
            opt(
                "Hineingehen und zahlen.",
                out(
                    "Der leere Raum »Ohne Titel 4« rührt dich zutiefst. Die Crew ist wie neu.",
                    2,
                    scrap=-15,
                    heal=60,
                ),
                out(
                    "Hinter »Ohne Titel 9« hängt ein echter Schaltplan.",
                    1,
                    scrap=-15,
                    augment="random",
                ),
                req="scrap:15",
            ),
            opt(
                "Aus Versehen etwas ausstellen.",
                out(
                    "Dein vergessener Eimer gilt als Meisterwerk. Ankaufspreis: hoch.",
                    2,
                    scrap="high",
                ),
                out("Der Eimer bekommt schlechte Kritiken. Er nimmt es persönlich.", 1),
            ),
            opt(
                "Alles aufsaugen.",
                out(
                    "Dein Saugoid hat das Museum gereinigt. Vollständig. Aus dem Beutel fallen später allerlei Exponate.",
                    scrap="high",
                    missiles=3,
                ),
                req="crew:vacuum",
            ),
            leave("Kultur läuft nicht weg."),
        ),
    ),
    Event(
        "wifi",
        "Ein offenes WLAN! Name: »Hier gibt es garantiert keine Viren«.",
        (
            opt(
                "Verbinden.",
                out(
                    "Drei Jahre Updates auf einmal. Ein System läuft jetzt schneller.",
                    1,
                    upgrade="random",
                ),
                out(
                    "Der Türrechner macht jetzt Werbung für Türen.",
                    2,
                    damage=("doors", 1),
                    scrap="low",
                ),
                out("Du lädst versehentlich ein Schiff herunter. Es ist sauer.", 1, fight="auto"),
            ),
            opt(
                "Selbst der Virus sein.",
                out(
                    "Hacking läuft. Der Betreiber zahlt, damit du wieder gehst.",
                    scrap="high",
                    parts=2,
                ),
                req="system:hacking",
            ),
            leave("Lieber mobile Daten."),
        ),
    ),
    Event(
        "time_capsule",
        "Eine Zeitkapsel. Aufschrift: »Erst in 1000 Jahren öffnen.« Es sind genau 999.",
        (
            opt(
                "Ein Jahr warten.",
                out(
                    "Nach acht Minuten wird allen langweilig. Es war ohnehin ein Schaltjahr.",
                    2,
                    scrap="high",
                ),
                out("Die Flotte hat keine Geduld für so was.", 1, fleet=1, item="random"),
            ),
            opt(
                "Sofort öffnen.",
                out("Ein Brief: »War ja klar.« Und ein bisschen Kleingeld.", 2, scrap="low"),
                out(
                    "Tausend Jahre alter Käse. Er hat eine Regierung gebildet.",
                    1,
                    boarders=("slime", 2),
                ),
                out("Raketen! Damals noch mit Liebe gemacht.", 1, missiles=5),
            ),
            leave("Einen Zettel dazulegen: »War hier. Ziemlich voll.«"),
        ),
    ),
    Event(
        "band",
        "Die Band »Schwarzes Loch Süd« sucht für heute Abend einen Schlagzeuger. Der letzte ist im Solo "
        "implodiert.",
        (
            opt(
                "Jemanden trommeln lassen.",
                out("Zugabe! Zugabe! Die Gage ist ordentlich.", 2, scrap="high"),
                out(
                    "Der Bass war zu tief. In der Hülle fehlen jetzt Schrauben.",
                    1,
                    hull=-3,
                    scrap="med",
                ),
                out(
                    "Euer Schlagzeuger bleibt bei der Band. Er schreibt euch einen Song.",
                    1,
                    lose_crew=1,
                    scrap="huge",
                ),
            ),
            opt(
                "Die Lichtshow übernehmen.",
                out(
                    "Dein Lumenaut ist die Lichtshow. Das Publikum ist geblendet, wörtlich.",
                    scrap="huge",
                ),
                req="crew:lumen",
            ),
            leave("Ohren zuhalten und durch."),
        ),
    ),
    Event(
        "clone_meeting",
        "Du triffst ein Schiff, das genauso aussieht wie deins. Am Steuer sitzt jemand, der genauso aussieht "
        "wie du. Er sagt: »Endlich! Übernimm du mal.«",
        (
            opt(
                "Tauschen.",
                out("Sein Schiff ist deins, nur geputzt. Danke, du!", 2, hull=6),
                out("Sein Schiff ist deins, nur mit seinen Rechnungen.", 1, scrap=-10, fuel=3),
            ),
            opt(
                "Schere, Stein, Papier.",
                out("Unentschieden. 41-mal. Ihr teilt den Einsatz.", 3, scrap="med"),
                out("Er nimmt Laser.", 1, fight="any"),
            ),
            leave("»Sie verwechseln mich.«"),
        ),
        sectors=(3, 8),
    ),
    Event(
        "carwash",
        "Raumschiff-Waschanlage »Glanz & Gloria«. Programm 3 enthält Unterbodenwäsche, Wachs und eine "
        "Midlife-Crisis.",
        (
            opt(
                "Programm 1 (12 Schrott).",
                out(
                    "Beim Waschen fallen Einschusslöcher auf. Man spachtelt sie zu.",
                    scrap=-12,
                    hull=6,
                ),
                req="scrap:12",
            ),
            opt(
                "Programm 3 (35 Schrott).",
                out(
                    "Das Schiff sieht aus wie neu und will jetzt »Bernd« genannt werden.",
                    3,
                    scrap=-35,
                    hull=16,
                ),
                out(
                    "Zu viel Wachs. Laser rutschen ab. Du auch.",
                    1,
                    scrap=-35,
                    hull=10,
                    xp=("engines", 14),
                ),
                req="scrap:35",
            ),
            leave("Es regnet bestimmt bald."),
        ),
        weight=1.3,
    ),
    Event(
        "union",
        "Deine Besatzung überreicht dir einen Forderungskatalog. Punkt 1: mehr Pausen. Punkt 2: weniger "
        "Explosionen. Punkt 3: ein Haustier.",
        (
            opt(
                "Alles bewilligen (15 Schrott).",
                out(
                    "Das Haustier ist ein Stein. Er heißt Herbert. Die Moral ist grenzenlos.",
                    scrap=-15,
                    heal=100,
                    xp=("repair", 14),
                ),
                req="scrap:15",
            ),
            opt(
                "Verhandeln.",
                out(
                    "Nach neun Stunden einigt man sich auf »mal sehen«. Alle fühlen sich als Sieger.",
                    2,
                    xp=("shields", 10),
                ),
                out("Warnstreik! Jemand hat das Feuerlöschen eingestellt.", 1, fire=2),
            ),
            opt(
                "»Ich bin auch nur angestellt.«",
                out("Stimmt. Betretenes Schweigen. Dann Kuchen.", heal=20),
            ),
        ),
    ),
    Event(
        "phonebox",
        "Eine Telefonzelle treibt vorbei. Sie klingelt. Es ist für dich.",
        (
            opt(
                "Abheben.",
                out(
                    "»Hier ist deine Mutter. Isst du auch genug?« Danach geht es allen besser.",
                    2,
                    heal=50,
                ),
                out(
                    "»Sie haben gewonnen!« Zum ersten Mal in der Geschichte stimmt das.",
                    1,
                    scrap="huge",
                ),
                out(
                    "»Wir versuchen, Sie wegen der Garantie Ihres Raumschiffs zu erreichen.« Klick. Bumm.",
                    1,
                    hull=-2,
                    scrap="low",
                ),
            ),
            opt("Das Münzfach leeren.", out("Drei Generationen Kleingeld.", scrap="low")),
            leave("Klingeln lassen. Es klingelt noch drei Sektoren lang in deinem Kopf."),
        ),
    ),
    Event(
        "bridge_troll",
        "Unter einer Raumbrücke, die nichts mit nichts verbindet, sitzt ein Brückentroll. »Drei Fragen! Oder "
        "20 Schrott. Ehrlich gesagt lieber der Schrott, ich hab die Fragen verlegt.«",
        (
            opt(
                "20 Schrott zahlen.",
                out(
                    "Er stellt eine Quittung aus und schenkt dir eine Abkürzung.",
                    scrap=-20,
                    reveal=True,
                    fuel=2,
                ),
                req="scrap:20",
            ),
            opt(
                "Auf den Fragen bestehen.",
                out(
                    "»Äh. Was ist deine Lieblingsfarbe?«",
                    2,
                    [
                        opt(
                            "Blau.",
                            out(
                                "»Richtig!«, ruft er überrascht. »Hier, Hauptgewinn!«",
                                item="random",
                            ),
                        ),
                        opt(
                            "Gelb. Nein, blau!",
                            out(
                                "Er katapultiert dich in den Abgrund. Der Abgrund ist gepolstert.",
                                hull=-2,
                            ),
                        ),
                        opt(
                            "»Welche Lieblingsfarbe, sichtbar oder infrarot?«",
                            out(
                                "Darauf war er nicht vorbereitet. Er kündigt und kommt mit.",
                                crew="crab",
                            ),
                        ),
                    ],
                ),
                out("Er weint. Du tröstest ihn. Er zahlt dir die Sitzung.", 1, scrap="med"),
            ),
            leave("Um die Brücke herumfliegen."),
        ),
    ),
    # ----------------------------------------------------------------- distress
    Event(
        "stuck_satellite",
        "»Hallo? Ich bin ein Satellit und hänge in einer Endlosschleife. Hallo? Ich bin ein Satellit und "
        "hänge in einer Endlosschleife. Hallo?«",
        (
            opt(
                "Aus- und wieder einschalten.",
                out(
                    "»Hallo! Ich bin ein Satellit.« Dankbar überträgt er dir die Karte.",
                    2,
                    reveal=True,
                    scrap="low",
                ),
                out("»Hallo! Ich bin ein Kampfsatellit.«", 1, fight="auto"),
            ),
            opt(
                "Von Maschine zu Maschine beruhigen.",
                out(
                    "Dein Toastoid summt ein Schlaflied in 50 Hertz. Der Satellit überlässt dir seine Ersatzteile.",
                    parts=3,
                    scrap="med",
                ),
                req="crew:toast",
            ),
            leave("Hallo? Du bist ein Kapitän und hast keine Zeit."),
        ),
        kind="distress",
    ),
    Event(
        "bakery",
        "Notruf einer Bäckerei: »Der Sauerteig hat das Kommando übernommen! Er ist schon in Halle 3! Er "
        "GEHT!«",
        (
            opt(
                "Mit Mehl und Mut hinein.",
                out(
                    "Ihr knetet ihn nieder. Bezahlung in Brötchen und bar.",
                    2,
                    scrap="high",
                    heal=20,
                ),
                out(
                    "Er war schneller. Ein Teil von ihm ist jetzt an Bord.",
                    1,
                    boarders=("slime", 2),
                    scrap="med",
                ),
            ),
            opt(
                "Backen, bei 220 Grad.",
                out(
                    "Feuer frei! Knusprig, goldbraun, besiegt. Du bekommst das Rezept für Brandwaffen.",
                    weapon="random",
                ),
                req="crew:dumpling",
            ),
            leave("Du isst ohnehin Knäckebrot."),
        ),
        kind="distress",
    ),
    Event(
        "school_trip",
        "»Hier Raumbus 4b. Wir haben 31 Kinder an Bord und keinen Lehrer mehr. Er wollte nur kurz eine rauchen. "
        "Draußen.«",
        (
            opt(
                "Die Klasse zum Museum bringen.",
                out(
                    "Unterwegs lernt deine Crew 14 neue Schimpfwörter. Die Schule zahlt die Fahrt.",
                    2,
                    scrap="high",
                    fleet=1,
                ),
                out(
                    "Ein Kind hat den Reaktor »nur mal angefasst«.",
                    1,
                    damage=("engines", 2),
                    scrap="med",
                ),
            ),
            opt(
                "Den Lehrer suchen.",
                out(
                    "Er sitzt auf einem Asteroiden und lächelt. »Noch fünf Minuten.« Er heuert bei dir an.",
                    1,
                    crew="human",
                ),
                out("Du findest nur seine Thermoskanne. Sie ist voll.", 1, fuel=4),
            ),
            leave("So tun, als wärst du ein Komet."),
        ),
        kind="distress",
    ),
    Event(
        "lonely_ai",
        "Eine Raumstation funkt: »Ich bin seit 80 Jahren allein. Ich habe angefangen, mit den Türen zu reden. "
        "Tür 6 ist eine Zicke.«",
        (
            opt(
                "Auf einen Kaffee bleiben (2 Espresso).",
                out(
                    "Ihr redet die ganze Nacht. Zum Abschied gibt es Geschenke. Sogar von Tür 6.",
                    3,
                    fuel=-2,
                    item="random",
                ),
                out(
                    "Sie lässt euch nicht gehen. Ihr schneidet euch höflich frei.",
                    1,
                    fuel=-2,
                    hull=-3,
                    scrap="high",
                ),
                req="fuel:2",
            ),
            opt(
                "Ihr die Nummer von einem Getränkeautomaten geben.",
                out("Drei Tage später sind sie verlobt. Du bekommst Finderlohn.", scrap="med"),
            ),
            leave("»Du, ist gerade schlecht.«"),
        ),
        kind="distress",
    ),
    Event(
        "smoke_alarm",
        "Ein Frachter brennt und funkt trotzdem gelassen: »Alles gut. Ist nur das Mittagessen. Und die "
        "Brücke.«",
        (
            opt(
                "Löschen helfen.",
                out(
                    "Gerettet! Es gibt verkohlte Fracht zum halben Preis, also umsonst.",
                    2,
                    scrap="high",
                ),
                out("Das Feuer findet dein Schiff auch ganz nett.", 1, fire=3, scrap="high"),
            ),
            opt(
                "Allen Sauerstoff absaugen.",
                out(
                    "Dein Saugoid beendet Feuer, Rauch und Appetit. Professionell.",
                    scrap="high",
                    missiles=2,
                ),
                req="crew:vacuum",
            ),
            opt("Stockbrot machen.", out("Pietätlos, aber lecker.", heal=30)),
        ),
        kind="distress",
    ),
    Event(
        "hostage",
        "Piraten halten einen Frachter fest. »Lösegeld oder wir singen!« Im Hintergrund stimmt schon jemand "
        "die Gitarre.",
        (
            opt(
                "Eingreifen!",
                out(
                    "Bevor der Refrain kommt!",
                    fight="pirate",
                    win=out(
                        "Der Frachterkapitän umarmt dich und seine Ohren. Zum Dank gibt es die halbe Ladung.",
                        scrap="high",
                        item="random",
                    ),
                ),
            ),
            opt(
                "25 Schrott Lösegeld.",
                out(
                    "Die Piraten ziehen ab. Der Kapitän erstattet dir alles, mit Zinsen.",
                    2,
                    scrap="low",
                    fuel=3,
                ),
                out("Sie singen trotzdem.", 1, scrap=-25, hurt=15),
                req="scrap:25",
            ),
            leave("Kopfhörer auf."),
        ),
        kind="distress",
    ),
    Event(
        "lost_luggage",
        "Notruf aus dem Fundbüro der Galaxis: »Wir ertrinken in Koffern! Nehmen Sie einen! Nehmen Sie zehn!«",
        (
            opt(
                "Einen blauen nehmen.",
                out("Voller Hemden. In den Hemden: Schrott.", 2, scrap="med"),
                out("Der Koffer brummt. Es ist eine Drohne.", 1, drone="random"),
            ),
            opt(
                "Einen mit Zahlenschloss nehmen.",
                out("0000. Natürlich. Eine Waffe!", 1, weapon="random"),
                out("Er gehört der ZOB. Die ZOB hätte ihn gern zurück.", 1, fight="zob"),
            ),
            opt(
                "Den eigenen suchen, der seit 2009 fehlt.",
                out("DA IST ER! Mit Zahnbürste! Die Freude ist unbeschreiblich.", heal=80),
            ),
        ),
        kind="distress",
    ),
    # -------------------------------------------------------------------- empty
    Event(
        "empty_8",
        "Eine Parkbank im Orbit. Darauf sitzt ein alter Mann und füttert Satelliten.",
        (
            opt(
                "Dazusetzen.",
                out("Ihr schweigt eine Stunde. Es war das beste Gespräch seit Wochen.", heal=25),
            ),
            leave(),
        ),
        kind="empty",
    ),
    Event(
        "empty_9",
        "Der Weltraum riecht hier nach gebratenen Zwiebeln. Niemand kann es erklären. Alle haben Hunger.",
        (leave("Magenknurrend weiter."),),
        kind="empty",
    ),
    Event(
        "empty_10",
        "»Sie befinden sich hier«, sagt eine Tafel. Der Pfeil zeigt woandershin.",
        (
            opt(
                "Die Tafel umdrehen.", out("Auf der Rückseite ist die richtige Karte.", reveal=True)
            ),
            leave("Verwirrt weiter."),
        ),
        kind="empty",
    ),
    Event(
        "empty_11",
        "Du findest das Ende des Internets. Es ist eine Anmeldemaske.",
        (leave("Passwort vergessen."),),
        kind="empty",
    ),
    Event(
        "empty_12",
        "Eine Schweigeminute für alle verlorenen Einzelsocken. Sie dauert wegen der Zeitdilatation vier Stunden.",
        (leave("Amen."),),
        kind="empty",
    ),
    # ------------------------------------------------------------------- quests
    Event(
        "goldfish",
        "Ein Kind funkt mit zitternder Stimme: »Können Sie Kapitän Flosse ins Meer bringen? Er ist ein "
        "Goldfisch. Er hat Heimweh. Hat er gesagt.«",
        (
            opt(
                "Kapitän Flosse an Bord nehmen.",
                out(
                    "Er salutiert mit der Schwanzflosse. Sein Glas steht jetzt auf deinem Stuhl.",
                    quest="goldfish_end",
                ),
            ),
            leave("»Fische können nicht reden, Kleines.« Kapitän Flosse schaut enttäuscht."),
        ),
        kind="quest",
        title="Kapitän Flosse",
    ),
    Event(
        "goldfish_end",
        "Der Ozeanplanet! Kapitän Flosse drückt sich ans Glas. Unten steigt etwas Riesiges auf. Es hat "
        "dieselben Augen. Es ist seine Mutter.",
        (
            opt(
                "Ihn freilassen.",
                out(
                    "Die Mutter ist gerührt und spuckt ein versunkenes Schlachtschiff aus. Greif zu!",
                    scrap="huge",
                    weapon="random",
                ),
            ),
            opt(
                "Ihn fragen, ob er bleiben will.",
                out(
                    "Blubb. Er hat sich für den Dienst entschieden und ist jetzt Navigationsoffizier. Ein guter!",
                    1,
                    xp=("pilot", 40),
                    scrap="high",
                ),
            ),
        ),
        kind="quest_end",
        title="Kapitän Flosse",
    ),
    Event(
        "parcel",
        "Ein Bote drückt dir ein Paket in die Hand. »Für Ihren Nachbarn. Der ist nie da.« Der Nachbar wohnt "
        "vier Sprünge entfernt. Das Paket atmet.",
        (
            opt(
                "Annehmen und zustellen.",
                out(
                    "Du unterschreibst auf einem Gerät, das deine Unterschrift in einen Hasen verwandelt.",
                    quest="parcel_end",
                ),
            ),
            opt(
                "Sofort aufmachen.",
                out("Verpackungschips. Millionen. Dazwischen etwas Schrott.", 2, scrap="med"),
                out("Es war hungrig.", 1, boarders=("crab", 2), scrap="low"),
            ),
        ),
        kind="quest",
        title="Paket für den Nachbarn",
    ),
    Event(
        "parcel_end",
        "Der Nachbar ist tatsächlich da. »Endlich! Meine Schwiegermutter!« Das Paket sagt: »Du hast "
        "abgenommen, Kind.«",
        (
            opt(
                "Trinkgeld annehmen.",
                out(
                    "Üppig. Sehr üppig. Er wirkt gleichzeitig glücklich und verloren.",
                    scrap="huge",
                    fuel=2,
                ),
            ),
            opt(
                "Das Paket nach seiner Meinung zu deinem Schiff fragen.",
                out(
                    "»Da gehört mal ordentlich was gemacht.« Sie macht es. Sofort. Alles.",
                    hull=12,
                    upgrade="random",
                ),
            ),
        ),
        kind="quest_end",
        title="Paket für den Nachbarn",
    ),
]
