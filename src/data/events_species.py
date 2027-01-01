"""Events that belong to a species, a faction or a type of sector."""

from __future__ import annotations

from src.core.event_defs import Event, leave, opt, out

EVENTS = [
    # --------------------------------------------------------------- scraplings
    Event(
        "toast_wedding",
        "Zwei Schrottlinge heiraten. Dabei tauschen sie traditionell je ein lebenswichtiges Bauteil. Es fehlt noch ein "
        "Trauzeuge mit Lötkolben.",
        (
            opt(
                "Trauzeuge sein.",
                out(
                    "Der Kreislauf schließt sich. Beide laufen. Zum Dank bekommst du das Teil, das übrig war.",
                    2,
                    parts=3,
                    scrap="med",
                ),
                out(
                    "Es war ein wichtiges Teil übrig. Die Braut nimmt es mit Humor, der Bräutigam nimmt es gar nicht mehr. Du erbst.",
                    1,
                    scrap="high",
                ),
            ),
            opt(
                "Unseren Schrottling löten lassen.",
                out(
                    "Perfekte Naht. Man bietet ihm drei Ehen und dir eine Aufrüstung an.",
                    upgrade="random",
                ),
                req="crew:toast",
            ),
            leave("Funken werfen und weiter."),
        ),
        tags=("toast",),
        portrait="toast",
    ),
    Event(
        "toast_lab",
        "In einer Werkstatt der Schrottlinge liegen Schiffbrüchige auf Regalen, sauber nach Teilen sortiert. »Wir "
        "reparieren sie! Meistens zu etwas Nützlichem.«",
        (
            opt(
                "Jemanden zusammenbauen lassen (30 Schrott).",
                out(
                    "{Er|Sie} besteht aus vier Leuten und kommt trotzdem gut mit sich aus.",
                    3,
                    scrap=-30,
                    crew="toast",
                ),
                out(
                    "Er besteht aus vier Leuten, und die hassen sich.",
                    1,
                    scrap=-30,
                    boarders=("human", 1),
                    parts=3,
                ),
                req="scrap:30",
            ),
            opt(
                "Eigene Verletzte abgeben.",
                out(
                    "Alle kommen heil zurück. Bei zweien piept es jetzt, wenn sie lügen.",
                    2,
                    heal=100,
                ),
                out(
                    "Alle heil. Einer war gar nicht verletzt. Jetzt hat er Rollen.",
                    1,
                    heal=60,
                    xp=("engines", 16),
                ),
            ),
            leave("Alle Finger behalten."),
        ),
        tags=("toast",),
        portrait="toast",
    ),
    Event(
        "toast_warranty",
        "»Ihr Schiff nähert sich dem Ende der Garantie«, meldet ein Schrottling und hält schon die Säge. »Wir würden dann "
        "die Teile abholen.«",
        (
            opt(
                "Garantie verlängern (25 Schrott).",
                out(
                    "Er steckt die Säge weg, sichtlich enttäuscht, und zieht dafür alle Schrauben nach.",
                    scrap=-25,
                    hull=9,
                ),
                req="scrap:25",
            ),
            opt(
                "»Es fliegt noch.«",
                out(
                    "»NOCH«, notiert er. Er wartet in Sichtweite. Sein Vorschuss ist aber echt.",
                    2,
                    scrap="low",
                ),
                out("Er misst das nach. Mit Geschützen.", 1, fight="toast"),
            ),
        ),
        tags=("toast",),
        portrait="toast",
        kind="distress",
    ),
    # -------------------------------------------------------------------- crabs
    Event(
        "crab_duel",
        "Ein Krabblonier-Häuptling fordert dich zum Duell. »Bis zum Tod! Oder bis zur ersten Häutung, ich habe um vier "
        "noch einen Termin.«",
        (
            opt(
                "Annehmen.",
                out(
                    "Du verlierst Blut, er ein Bein. Er hat noch neun. Respekt, Gelächter, Geschenke.",
                    2,
                    hurt=35,
                    scrap="high",
                    weapon="random",
                ),
                out(
                    "Er stirbt versehentlich. Laut Brauch bist du jetzt Häuptling. Du trittst zurück, bevor das Ei geliefert wird.",
                    1,
                    scrap="huge",
                    hurt=20,
                ),
                out("Er schummelt. Seine Verwandten auch.", 1, fight="crab"),
            ),
            opt(
                "Unseren Krabblonier schicken.",
                out(
                    "Drei Minuten Klackern, dann umarmen sie sich. Einer lässt dabei einen Arm da. Trophäe!",
                    scrap="huge",
                ),
                req="crew:crab",
            ),
            leave("Den Termin um vier vorziehen."),
        ),
        tags=("crab",),
        portrait="crab",
    ),
    Event(
        "crab_nursery",
        "Ein Brutschiff der Krabblonier. Zehntausend Eier, ein müder Vater. »Neun Tage noch. Dann fressen sie mich. Es ist "
        "die schönste Zeit im Leben.«",
        (
            opt(
                "Einen Tag lang aufpassen.",
                out(
                    "Nur zwölf schlüpfen. Nur vier beißen. Eins folgt dir bis aufs Schiff.",
                    2,
                    crew="crab",
                    hurt=20,
                ),
                out(
                    "Alle schlüpfen. Ihr überlasst dem Vater die Ehre und flieht mit der Haushaltskasse.",
                    1,
                    scrap="high",
                ),
            ),
            opt(
                "Einen Knochen dalassen.",
                out(
                    "Das gibt ihm zwei Stunden. Er zahlt dafür, was er hat. Er braucht es nicht mehr.",
                    scrap="med",
                    hurt=10,
                ),
            ),
            leave("Alles Gute wünschen. Es sind neun gute Tage."),
        ),
        tags=("crab",),
        portrait="crab",
        kind="distress",
    ),
    Event(
        "crab_buffet",
        "Einladung zum Festmahl der Krabblonier. Auf der Karte steht »Überraschungsgast«. Der Stuhl hat Riemen.",
        (
            opt(
                "Trotzdem hinsetzen.",
                out(
                    "Der Überraschungsgast ist jemand anders. Er war köstlich. Ihr fragt nicht.",
                    2,
                    heal=60,
                    scrap="med",
                ),
                out(
                    "Ihr seid gar nicht der Gast. Ihr seid die Beilage.",
                    1,
                    boarders=("crab", 2),
                    scrap="low",
                ),
            ),
            opt(
                "Lieber einen Gefangenen freikaufen (25 Schrott).",
                out(
                    "»Der ist aber schon mariniert.« Er riecht noch wochenlang gut.",
                    scrap=-25,
                    crew="human:m",
                ),
                req="scrap:25",
            ),
            leave("Leider schon gegessen worden."),
        ),
        tags=("crab",),
        portrait="crab",
    ),
    # ------------------------------------------------------------------ basalts
    Event(
        "dumpling_oma",
        "Eine Basaltling-Großmutter, 40.000 Jahre alt, mustert euch. »Ihr Weichen. Kaum lernt man eure Namen, seid ihr "
        "schon wieder tot.«",
        (
            opt(
                "Zu ihr setzen.",
                out(
                    "Sie erzählt eine Geschichte. Sie dauert zwei Tage und war die Einleitung. Danach hält alles besser, auch ihr.",
                    2,
                    hull=8,
                    fleet=1,
                ),
                out(
                    "Sie gibt jedem einen Splitter von sich selbst. Er ist warm und heilt.",
                    2,
                    heal=100,
                ),
            ),
            opt(
                "Ihren Enkel mitnehmen.",
                out(
                    "»Bring ihn zurück, bevor die Sonne ausgeht.« Er ist 3000 und fragt alle zwei Minuten, ob ihr schon tot seid.",
                    crew="dumpling:m",
                    scrap=-20,
                ),
                req="scrap:20",
            ),
            leave("»Bis gleich«, sagt sie. Sie meint: nie."),
        ),
        tags=("dumpling",),
        portrait="dumpling",
    ),
    Event(
        "dumpling_mine",
        "Eine Mine der Menschen in einem schlafenden Basaltling. Er hat die Größe einer Stadt. Seit gestern zuckt er im "
        "Schlaf.",
        (
            opt(
                "Schnell noch mitgraben.",
                out(
                    "Ihr holt Erz aus der Hüfte. Er seufzt und dreht sich nicht um. Glück gehabt.",
                    2,
                    scrap="huge",
                ),
                out(
                    "Er dreht sich um. Die Mine ist jetzt ein Fleck, ihr beinahe auch.",
                    1,
                    hull=-6,
                    scrap="high",
                ),
            ),
            opt(
                "Die Bergleute herausholen.",
                out(
                    "Alle sind draußen, bevor er gähnt. Die Bergleute zahlen in Rohdiamanten und Panik.",
                    2,
                    scrap="high",
                ),
                out("Einer will bleiben, bei dir.", 1, crew="human:m", scrap="low"),
            ),
            leave("Auf Zehenspitzen vorbei."),
        ),
        tags=("dumpling",),
        kind="distress",
    ),
    Event(
        "dumpling_sauce",
        "Zwei Basaltlinge streiten seit 900 Jahren um einen Satz Schachfiguren. Sie bitten dich, den nächsten Zug zu "
        "machen, weil Weiß inzwischen verwittert ist.",
        (
            opt(
                "Für Weiß ziehen.",
                out(
                    "Matt in einem Zug. Schwarz hatte es seit 700 Jahren kommen sehen. Beide sind frei und verschenken das Brett aus Panzerstahl.",
                    2,
                    scrap="high",
                    hull=4,
                ),
                out("Der Springer war gar kein Springer. Er war ihr Bruder.", 1, fight="dumpling"),
            ),
            opt(
                "Das Brett umwerfen.",
                out(
                    "Stille. Dann das erste Lachen seit 900 Jahren. Ein Mond zerbricht davon. Es liegen jetzt überall gute Steine herum.",
                    scrap="med",
                    hull=-2,
                ),
            ),
            leave("Du kommst in 100 Jahren wieder."),
        ),
        tags=("dumpling",),
        portrait="dumpling",
    ),
    # ------------------------------------------------------------------- lumens
    Event(
        "lumen_blackout",
        "Eine Lumenauten-Station erlischt langsam. »Wir leben nur zwölf Jahre, aber sehr hell«, flackert ihr Sprecher. »Bei "
        "uns ist heute Elfter Dreizehnter.«",
        (
            opt(
                "Zwei Brennzellen spenden.",
                out(
                    "Sie leuchten auf wie am ersten Tag. Jemand kommt mit, um in der kurzen Zeit noch etwas zu sehen.",
                    2,
                    fuel=-2,
                    crew="lumen",
                ),
                out(
                    "Sie leuchten auf, feiern und bezahlen mit ihrer Rente. Die braucht dort nie jemand.",
                    2,
                    fuel=-2,
                    scrap="huge",
                ),
                req="fuel:2",
            ),
            opt(
                "Beim Erlöschen dabei sein.",
                out(
                    "Es ist wunderschön. Sie vermachen euch die Kondensatoren.",
                    scrap="med",
                    parts=2,
                ),
            ),
            leave("Das Licht ausmachen? Machen sie selbst."),
        ),
        tags=("lumen",),
        portrait="lumen",
        kind="distress",
    ),
    Event(
        "lumen_quiz",
        "Ein Orden der Lumenauten bewacht einen toten Stern. »Beantworte die Frage, Sterblicher: Was bleibt, wenn das "
        "Licht geht?«",
        (
            opt(
                "»Die Stromrechnung.«",
                out(
                    "Der Orden schweigt. Dann flackert jemand vor Lachen. Du bekommst, was sie bewachen. Sie brauchten nur einen Grund.",
                    2,
                    augment="random",
                ),
                out("Das war die falsche Religion für diesen Witz.", 1, fight="lumen"),
            ),
            opt(
                "»Die Dunkelheit.«",
                out(
                    "»Richtig. Und jetzt haben alle schlechte Laune.« Immerhin ein kleines Preisgeld.",
                    scrap="med",
                ),
            ),
            opt(
                "Unseren Lumenauten antworten lassen.",
                out(
                    "»Ich.« Eine Minute Ehrfurcht. Dann laden sie euch die Zellen bis zum Rand.",
                    fuel=5,
                    scrap="med",
                ),
                req="crew:lumen",
            ),
        ),
        tags=("lumen",),
        portrait="lumen",
    ),
    Event(
        "lumen_moths",
        "Schwarmwesen aus dem Dunkel fressen eine Lumenauten-Kolonie auf, Licht für Licht. Das letzte Haus funkt sehr "
        "leise.",
        (
            opt(
                "Alle Scheinwerfer an!",
                out(
                    "Der Schwarm kommt zu dir statt zu ihnen. Die Hülle ist angeknabbert, die Kolonie rettet dich und zahlt.",
                    2,
                    hull=-4,
                    scrap="huge",
                ),
                out("Der Schwarm hat einen Hirten. Er ist nicht erfreut.", 1, fight="slime"),
            ),
            opt(
                "Auch das Licht ausmachen und warten.",
                out(
                    "Es wird sehr still. Am Morgen gehört dir, was das letzte Haus nicht mehr braucht. Ihr redet nie darüber.",
                    scrap="high",
                ),
            ),
            leave("Unbeleuchtet weiter."),
        ),
        tags=("lumen",),
        kind="distress",
    ),
    # ------------------------------------------------------------------- slimes
    Event(
        "slime_poker",
        "Vier Glibberaner spielen Karten. Alle kennen alle Blätter. Es geht seit Jahren nur noch darum, wer zuerst weint.",
        (
            opt(
                "Mitspielen (20 Schrott).",
                out(
                    "Du denkst fest an dein schlimmstes Erlebnis. Alle vier brechen zusammen. Der Topf gehört dir.",
                    2,
                    scrap="huge",
                ),
                out("Sie denken gemeinsam zurück. Du weinst drei Tage.", 1, scrap=-20, hurt=15),
                req="scrap:20",
            ),
            opt(
                "Den Leerling mitspielen lassen.",
                out(
                    "In seinem Kopf ist nichts. Absolut nichts. Die Glibberaner verlassen schreiend den Tisch.",
                    scrap="huge",
                ),
                req="crew:vacuum",
            ),
            leave("»Wir wussten, dass du kneifst.«"),
        ),
        tags=("slime",),
        portrait="slime",
    ),
    Event(
        "slime_therapy",
        "Ein Glibberaner bietet Gedächtnisreinigung an. »Ich esse schlimme Erinnerungen. Heute besonders gern Kriege und "
        "Kindheiten.«",
        (
            opt(
                "Alle zur Reinigung.",
                out(
                    "Alle sind wie neu. Niemand weiß mehr, warum die Tür zu Kabine 4 zugeschweißt ist.",
                    2,
                    heal=100,
                ),
                out(
                    "Er hat sich vergriffen. Jemand hat seinen Namen vergessen und seinen Vertrag.",
                    1,
                    lose_crew=1,
                    scrap="high",
                ),
            ),
            opt(
                "Ihm eine Erinnerung verkaufen.",
                out(
                    "Er kaut lange. »Du hast das getan? Und lachst darüber?« Er zahlt und rückt ein Stück ab.",
                    scrap="high",
                ),
            ),
            leave("Die Albträume sind das Einzige, was hier noch dir gehört."),
        ),
        tags=("slime",),
        portrait="slime",
    ),
    Event(
        "slime_trap",
        "Ein Notruf mit der Stimme deiner Mutter. Sie kennt deinen Spitznamen. Sie ist seit neun Jahren tot.",
        (
            opt(
                "Hinfliegen.",
                out(
                    "Ein junger Glibberaner, allein, hat nach etwas Vertrautem gesucht und sich vertan. Er kommt mit.",
                    1,
                    crew="slime:m",
                ),
                out(
                    "Sie hat zwei Freundinnen mitgebracht.",
                    1,
                    fight="slime",
                    win=out(
                        "In ihrem Wrack: Hunderte Stimmen auf Band. Und die Wertsachen dazu.",
                        scrap="huge",
                    ),
                ),
            ),
            opt(
                "»Du hast mich nie so genannt.«",
                out(
                    "Pause. »Stimmt. Verzeihung.« Sie überweist dir eine Entschädigung.",
                    scrap="med",
                ),
            ),
            leave("Weiter. Nicht umdrehen."),
        ),
        tags=("slime",),
        kind="distress",
    ),
    # ------------------------------------------------------------------ hollows
    Event(
        "vacuum_parking",
        "Hunderte leere Raumanzüge stehen in Reih und Glied im All und starren in dieselbe Richtung. Jetzt starren sie zu "
        "dir.",
        (
            opt(
                "Zurückstarren.",
                out(
                    "Nach einer Stunde nickt einer und steigt ein. Er ist angenehm still und unangenehm leer.",
                    2,
                    crew="vacuum:m",
                ),
                out("Du blinzelst zuerst.", 1, boarders=("vacuum", 2), scrap="med"),
            ),
            opt(
                "Unseren Leerling fragen.",
                out(
                    "»Bushaltestelle«, erklärt er. Sie teilen ihren Proviant mit euch: Es sind Brennzellen. Hoffentlich.",
                    fuel=5,
                ),
                req="crew:vacuum",
            ),
            leave("Rückwärts hinaus."),
        ),
        tags=("vacuum",),
        portrait="vacuum",
    ),
    Event(
        "vacuum_hole",
        "Ein Loch im Weltraum. Kein Schwarzes. Einfach eins, wo nichts mehr ist, nicht einmal Entfernung. Jemand hat "
        "eine Leiter hineingestellt.",
        (
            opt(
                "Hinuntersteigen.",
                out(
                    "Unten liegt alles, was je verloren ging. Socken kaum, Flotten viele.",
                    2,
                    item="random",
                    scrap="high",
                ),
                out(
                    "Einer steigt hinunter. Zwei steigen herauf. Beide sind überzeugt, der Richtige zu sein, und einer hat recht.",
                    1,
                    crew="human:m",
                    hurt=25,
                ),
                out("Die Leiter war ein Köder.", 1, lose_crew=1, scrap="huge"),
            ),
            opt(
                "Die Leiter mitnehmen.",
                out("Unten ruft jemand. Gute Leiter, reines Titan.", scrap="med"),
            ),
            leave("Abdecken und weiter."),
        ),
        tags=("vacuum",),
    ),
    # ----------------------------------------------------------------- lawyers
    Event(
        "clerk_permit",
        "»Laut Akte sind Sie seit Dienstag verstorben«, sagt ein Paragrafianer. »Mein Beileid. Ihr Schiff geht an die "
        "Erben. Also an uns.«",
        (
            opt(
                "Widerspruch einlegen (15 Schrott).",
                out(
                    "Leben genehmigt, befristet bis Ende des Quartals. Die Erbmasse wird anteilig erstattet.",
                    2,
                    scrap="med",
                ),
                out(
                    "Abgelehnt. »Tote sind nicht antragsberechtigt.« Die Pfändung beginnt.",
                    1,
                    scrap=-15,
                    fight="clerk",
                ),
                req="scrap:15",
            ),
            opt(
                "Spuken.",
                out(
                    "Laut Vorschrift stehen Gespenstern Sonderzahlungen zu. Es gibt ein Formular. Es gibt immer ein Formular.",
                    2,
                    scrap="high",
                ),
                out("Der Exorzist ist verbeamtet und sehr gründlich.", 1, hurt=30),
            ),
            opt(
                "Unseren Paragrafianer vorschicken.",
                out("Er lässt den Beamten für tot erklären. Du erbst.", scrap="huge"),
                req="crew:clerk",
            ),
        ),
        tags=("clerk",),
        portrait="clerk",
    ),
    Event(
        "clerk_queue",
        "Eine Warteschlange im All, elf Lichtminuten lang. Die vorderen sind Skelette. Sie sind bald dran.",
        (
            opt(
                "Anstellen.",
                out(
                    "Nach vier Stunden stirbt genug vor euch weg. Der Schalter gibt euch, was der Vorletzte beantragt hatte: ein Waffensystem.",
                    2,
                    weapon="random",
                    fleet=1,
                ),
                out("Am Schalter: »Mittagspause bis zum Hitzetod des Universums.«", 1, scrap="low"),
            ),
            opt(
                "Die Vorderen um ihre Wartemarken bitten.",
                out("Niemand widerspricht. In den Taschen ist noch Kleingeld.", scrap="high"),
            ),
            leave("So viel Leben hast du nicht."),
        ),
        tags=("clerk",),
    ),
    Event(
        "clerk_lost",
        "Ein junger Paragrafianer treibt in einem Rettungsboot. Er sollte ein Todesurteil zustellen und hat sich verflogen. "
        "Es ist auf deinen Namen.",
        (
            opt(
                "Annahme verweigern.",
                out(
                    "»Oh. Dann muss ich das zurückgeben. Dann muss ich zurück.« Er weint Tinte. Er bleibt lieber bei dir.",
                    crew="clerk:m",
                ),
            ),
            opt(
                "Die Adresse ändern.",
                out(
                    "Es geht jetzt an den Absender. Der Junge ist begeistert, wie flexibel das Recht ist, und teilt sein Porto.",
                    scrap="high",
                ),
            ),
            leave("Winken und nicht unterschreiben."),
        ),
        tags=("clerk",),
        portrait="clerk",
        kind="distress",
    ),
    # ------------------------------------------------------------------ pirates
    Event(
        "pirate_toll",
        "»Schutzgeld!«, ruft ein Pirat. »Wovor?« »Vor mir!« Ehrlichkeit ist selten hier draußen.",
        (
            opt(
                "20 Schrott zahlen.",
                out(
                    "Er beschützt dich gewissenhaft vor sich selbst und nennt dir eine sichere Route.",
                    scrap=-20,
                    reveal=True,
                ),
                req="scrap:20",
            ),
            opt(
                "»Und wer schützt dich vor mir?«",
                out("Er rechnet kurz. Dann zahlt er.", 1, scrap="med"),
                out("Er rechnet falsch.", 2, fight="pirate"),
            ),
            leave("Gas geben. Er verfolgt dich noch eine Weile halbherzig."),
        ),
        tags=("pirate",),
        portrait="human",
    ),
    Event(
        "pirate_school",
        "Eine Piratenakademie. Abschlussprüfung heute: Entern eines fahrenden Schiffs. Die Dozentin zeigt auf deins.",
        (
            opt(
                "Mitspielen.",
                out(
                    "Ihr verteilt Noten und Platzwunden. Die Akademie zahlt Lehrauftrag.",
                    2,
                    boarders=("human", 2),
                    scrap="high",
                ),
                out(
                    "Zwei Durchgefallene bewerben sich bei dir. Einer überlebt das Gespräch.",
                    1,
                    crew="human:m",
                ),
            ),
            opt(
                "Die Dozentin herausfordern.",
                out(
                    "Lehrstunde beginnt.",
                    fight="pirate",
                    win=out(
                        "Du bist jetzt Dekan. Du plünderst den Fachbereich und trittst zurück.",
                        scrap="huge",
                        weapon="random",
                    ),
                ),
            ),
            leave("Entschuldigt fehlen."),
        ),
        tags=("pirate", "hostile"),
    ),
    Event(
        "pirate_market",
        "Schwarzmarkt in einem ausgehöhlten Schlachtschiff. Es gibt alles: Waffen, Pässe, Vorbesitzer.",
        (
            opt(
                "Eine Waffe kaufen (45 Schrott).",
                out("Seriennummer weggefeilt, Blut nur halb.", scrap=-45, weapon="random"),
                req="scrap:45",
            ),
            opt(
                "Eine Erweiterung kaufen (40 Schrott).",
                out(
                    "Aus einem ZOB-Kreuzer gerissen. Ein Stück Kreuzer hängt noch dran.",
                    scrap=-40,
                    augment="random",
                ),
                req="scrap:40",
            ),
            opt(
                "Etwas klauen.",
                out(
                    "Niemand merkt es. Alle klauen hier, es gleicht sich aus.",
                    2,
                    scrap="med",
                    missiles=2,
                ),
                out("Der Vorbesitzer merkt es. Er ist noch in der Kiste.", 1, hurt=30),
            ),
            leave("Taschen festhalten und raus."),
        ),
        tags=("pirate", "hostile"),
        weight=1.2,
    ),
    Event(
        "pirate_temp_work",
        "Ein Kopfgeldjäger hält neben dir und vergleicht dein Gesicht mit einem Steckbrief. »Tot oder lebendig«, liest er. "
        "»Tot zahlt besser. Sie verstehen das.«",
        (
            opt(
                "Vollstes Verständnis. Feuer!",
                out(
                    "Er hatte auch einen Steckbrief. Deutlich höher.",
                    fight="pirate",
                    win=out("Du kassierst sein Kopfgeld. Mit Kopf.", scrap="huge"),
                ),
            ),
            opt(
                "Das Kopfgeld überbieten (35 Schrott).",
                out(
                    "Er isst deinen Steckbrief vor deinen Augen auf und verrät dir, wer sonst noch einen hat.",
                    scrap=-35,
                    reveal=True,
                    missiles=3,
                ),
                req="scrap:35",
            ),
            opt(
                "Eine Verwechslung behaupten.",
                out("»Das sagen alle. Aber die anderen schwitzen dabei.« Er fliegt weiter.", 1),
                out("Du schwitzt.", 1, fight="pirate"),
            ),
        ),
        tags=("pirate", "hostile"),
        sectors=(2, 8),
    ),
    # ---------------------------------------------------------------------- ZOB
    Event(
        "zob_checkpoint",
        "ZOB-Kontrollpunkt. »Reiseziel? Reisedauer? Gewünschte Todesart?«",
        (
            opt(
                "»Altersschwäche.«",
                out(
                    "»Haha. Der ist gut.« Der Beamte lacht so sehr, dass er die Kontrolle vergisst.",
                    2,
                ),
                out("»Nicht im Angebot.«", 1, fight="zob"),
            ),
            opt(
                "Bestechen (25 Schrott).",
                out(
                    "»Dieses Schiff habe ich nie gesehen. Und diese Beschlagnahmten auch nicht.« Er zwinkert und schiebt eine Kiste herüber.",
                    scrap=-25,
                    item="random",
                ),
                req="scrap:25",
            ),
            opt(
                "Durchbrechen!",
                out("Schranke kaputt, Lack kaputt, Stimmung gut.", 1, hull=-3),
                out("Es gab eine zweite Schranke. Sie hat Kanonen.", 1, fight="zob"),
            ),
        ),
        tags=("zob", "civil"),
    ),
    Event(
        "zob_deserter",
        "Ein Beamter der ZOB funkt heimlich: »Ich habe heute einen Planeten abgehakt. Sechs Milliarden. Es war ein sehr "
        "kleines Häkchen.« Er will weg.",
        (
            opt(
                "An Bord nehmen.",
                out(
                    "Er schläft schlecht, schießt gut und kennt alle Patrouillen.",
                    2,
                    crew="human:m",
                    reveal=True,
                ),
                out("Es war ein Test. Seine Tränen sind genormt.", 1, fight="zob"),
            ),
            opt(
                "Nur seine Zugangscodes nehmen.",
                out(
                    "Er bleibt und sabotiert ab jetzt von innen. Zumindest die Kantine.",
                    scrap="high",
                    fleet=-1,
                ),
            ),
            leave("Zu riskant."),
        ),
        tags=("zob", "civil"),
        portrait="human",
        kind="distress",
    ),
    Event(
        "zob_depot",
        "Ein ZOB-Depot voller beschlagnahmter Habseligkeiten abgewickelter Welten. Bewacht von einem Automaten und einem "
        "sehr schlechten Gewissen.",
        (
            opt(
                "Einbrechen.",
                out(
                    "Schmuck, Spielzeug, Raketen. Ihr nehmt das Nützliche und starrt eine Weile auf das Spielzeug.",
                    2,
                    scrap="huge",
                    missiles=3,
                ),
                out(
                    "Der Automat hat kein schlechtes Gewissen.",
                    1,
                    fight="auto",
                    win=out("Freie Auswahl.", scrap="huge", item="random"),
                ),
            ),
            opt(
                "Die Drohnen umprogrammieren.",
                out(
                    "Sie halten jetzt dich für die Behörde und salutieren mit Beute.",
                    scrap="huge",
                    parts=3,
                ),
                req="system:hacking",
            ),
            leave("Es gehört Toten. Noch."),
        ),
        tags=("zob",),
        sectors=(2, 8),
    ),
    Event(
        "zob_relay",
        "Eine Relaisstation überträgt den Abwicklungsplan. Dein aktueller Aufenthaltsort steht auf Platz drei der heutigen "
        "Liste.",
        (
            opt(
                "Die Liste ändern.",
                out(
                    "Platz drei ist jetzt ein Parkplatz der ZOB. Es gibt ein sehr schönes Feuerwerk und die Flotte sucht den Fehler.",
                    2,
                    fleet=-2,
                ),
                out(
                    "Die Station bemerkt den Tippfehler. Ironisch, wenn man bedenkt, was du transportierst.",
                    1,
                    fight="zob",
                ),
            ),
            opt(
                "Die Station ausschlachten.",
                out("Sie hört mitten im Wort »Vernich« auf.", scrap="high"),
            ),
            leave("Schnell weg von Platz drei."),
        ),
        tags=("zob", "hostile"),
        sectors=(3, 8),
    ),
    # -------------------------------------------------------------------- civil
    Event(
        "neighbour",
        "Eine Siedlung feiert Erntedank. Morgen wird ihr Planet abgewickelt. »Wir haben beschlossen, heute noch nicht traurig "
        "zu sein«, sagt die Bürgermeisterin.",
        (
            opt(
                "Mitfeiern.",
                out(
                    "Man tanzt, man lacht, man schenkt dir, was morgen verglüht. Die Musik hört man noch zwei Sprünge lang.",
                    2,
                    heal=60,
                    scrap="high",
                ),
                out("Jemand fragt leise, ob noch eine Koje frei ist.", 1, crew="random"),
            ),
            opt(
                "Beim Evakuieren helfen.",
                out(
                    "Zwei Schiffe voll schaffen es. Mehr Schiffe gibt es nicht. Sie geben euch, was sie haben.",
                    scrap="huge",
                    fleet=1,
                ),
            ),
            leave("Du hältst das gerade nicht aus."),
        ),
        tags=("civil",),
        portrait="human",
    ),
    Event(
        "last_radio",
        "»Hier ist Radio Restleben mit den größten Hits vor dem Einschlag! Hörer 5 gewinnt einen Platz im Bunker!«",
        (
            opt(
                "Anrufen.",
                out(
                    "Du bist Hörer 5! Der Bunker ist ausgebucht, es gibt den Gegenwert in Waren.",
                    1,
                    scrap="high",
                ),
                out("Du bist Hörer 4. Hörer 5 schreit vor Glück.", 2),
            ),
            opt(
                "Einen Gruß an die Flotte bestellen.",
                out("Die ZOB hört auch zu. Drei Kreuzer streiten sich, wer gemeint war.", fleet=-1),
            ),
            leave("Lauter drehen und weiter."),
        ),
        tags=("civil", "human"),
    ),
    Event(
        "generation_ship",
        "Ein Generationenschiff ist nach 400 Jahren am Ziel. Das Ziel wurde vor 390 Jahren überholt, besiedelt, ausgebeutet "
        "und gesprengt. Jemand müsste es ihnen sagen.",
        (
            opt(
                "Es ihnen sagen.",
                out(
                    "Lange Stille. Dann fragt der Älteste, ob es dort wenigstens Parkplätze gab. Sie schenken dir das Willkommensgeschenk.",
                    2,
                    scrap="high",
                    augment="random",
                ),
                out(
                    "Sie erschießen aus Tradition den Boten. Du bist zum Glück schlecht zu treffen.",
                    1,
                    hull=-4,
                    scrap="med",
                ),
            ),
            opt(
                "»Noch 400 Jahre, geradeaus.«",
                out(
                    "Jubel! Es gibt wieder etwas zu tun. Du bekommst Reiseproviant.",
                    fuel=3,
                    scrap="low",
                ),
            ),
            leave("Jemand anders sagt es ihnen."),
        ),
        tags=("civil", "human"),
        sectors=(2, 8),
    ),
    # ------------------------------------------------------------------- nebula
    Event(
        "fog_lost",
        "Im Nebel fliegt seit Stunden ein Schiff exakt neben dir. Gleiche Form. Gleiche Kratzer. Dein Spiegelbild winkt eine "
        "Sekunde zu spät.",
        (
            opt(
                "Funken.",
                out(
                    "»Wer von uns ist echt?« »Münzwurf?« Du gewinnst. Es löst sich auf und lässt seine Fracht da. Sie ist echt.",
                    2,
                    scrap="high",
                    missiles=2,
                ),
                out(
                    "Du verlierst den Münzwurf. Es akzeptiert das nur bedingt.",
                    1,
                    hull=-4,
                    scrap="med",
                ),
            ),
            leave("Nicht mehr hinsehen."),
        ),
        tags=("nebula",),
    ),
    Event(
        "fog_voice",
        "»Bitte folgen Sie meiner Stimme«, sagt der Nebel. Er klingt wie eine Stewardess. Unter euch glitzern Wracks. "
        "Viele sind dieser Stimme gefolgt.",
        (
            opt(
                "Zu den Wracks, nicht zur Stimme.",
                out(
                    "Gute Beute. »Schade«, sagt der Nebel. »Beim nächsten Mal nehmen Sie doch bitte Platz.«",
                    2,
                    scrap="huge",
                ),
                out(
                    "Einige der Passagiere sitzen noch angeschnallt da. Zwei schnallen sich ab.",
                    1,
                    boarders=("vacuum", 2),
                    scrap="high",
                ),
            ),
            opt(
                "Der Stimme folgen.",
                out(
                    "Die Notausgänge befinden sich links und rechts. Du nimmst links. Überraschend: Es war ein Notausgang.",
                    1,
                    fuel=3,
                    reveal=True,
                ),
                out("Bitte legen Sie sich die Sauerstoffmasken an. Jetzt.", 1, breach=2),
            ),
            leave("Kopfhörer auf, blind geradeaus."),
        ),
        tags=("nebula",),
    ),
    Event(
        "fog_teeth",
        "Der Nebel hat Zähne. Das ist keine Metapher, der Arzt hat einen aus der Hülle gezogen.",
        (
            opt(
                "Weitere Zähne ziehen.",
                out(
                    "Reiner Schmelz, härter als Panzerstahl. Der Nebel wimmert.",
                    2,
                    scrap="high",
                    hull=3,
                ),
                out("Es waren Milchzähne. Die Mutter ist da.", 1, hull=-6, scrap="high"),
            ),
            opt(
                "Dem Nebel etwas zu essen geben.",
                out(
                    "Er nimmt den Müll, zwei Kisten und beinahe den Koch. Danach schnurrt er und schiebt euch voran.",
                    scrap=-10,
                    fleet=-1,
                ),
                req="scrap:10",
            ),
            leave("Kleine Schlucke, denkst du. Flieg weiter."),
        ),
        tags=("nebula",),
        kind="distress",
    ),
    # -------------------------------------------------------------------- final
    Event(
        "final_repair",
        "Ein Außenposten der Freien Randwelten, halb zerschossen. »Wir haben Schweißgeräte, Verbandszeug und keine Hoffnung. "
        "Schweißgerät gefällig?«",
        (
            opt(
                "Reparieren lassen.",
                out(
                    "Alle packen mit an. Jemand ritzt die Namen der Gefallenen in die Hülle und lässt vorsorglich Platz.",
                    hull=12,
                    heal=100,
                    fuel=2,
                ),
            ),
        ),
        kind="special",
        tags=("final",),
    ),
    Event(
        "final_supply",
        "Der letzte Versorger der Randwelten. »Nehmt alles. Entweder ihr gewinnt, oder wir brauchen es auch nicht mehr.«",
        (
            opt(
                "Danke.",
                out(
                    "Raketen, Drohnenteile, Brennzellen. Und ein Kinderbild von eurem Schiff. Es explodiert darauf, aber sehr bunt.",
                    missiles=6,
                    parts=3,
                    fuel=3,
                    scrap="high",
                ),
            ),
        ),
        kind="special",
        tags=("final",),
    ),
]
