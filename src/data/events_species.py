"""Events tied to certain sectors, species and factions."""

from __future__ import annotations

from src.core.event_defs import Event, leave, opt, out

EVENTS = [
    # ------------------------------------------------------------------ Toastoide
    Event(
        "toast_wedding",
        "Eine Toastoiden-Hochzeit! Zwei Vierschlitz-Modelle geben sich das Stromkabel. Der Pfarrer "
        "ist ein Waffeleisen.",
        (
            opt(
                "Ein Geschenk überreichen (15 Schrott).",
                out(
                    "Es ist das siebte identische Besteckset, aber sie freuen sich und schenken dir eine Drohne.",
                    scrap=-15,
                    drone="random",
                ),
                req="scrap:15",
            ),
            opt(
                "Den Brautstrauß fangen.",
                out(
                    "Es ist ein Bund Schnittlauch. Ein Cousin schließt sich dir an.",
                    1,
                    crew="toast",
                ),
                out(
                    "Du rempelst die Schwiegermutter (Industriebackofen) um. Skandal!",
                    1,
                    fight="toast",
                ),
            ),
            opt(
                "Deinen Toastoiden die Rede halten lassen.",
                out(
                    "»PLING.« Kein Auge bleibt trocken. Ihr werdet mit Geschenken überhäuft.",
                    scrap="high",
                    parts=3,
                ),
                req="crew:toast",
            ),
            leave("Leise durch die Hintertür."),
        ),
        tags=("toast",),
        portrait="toast",
    ),
    Event(
        "toast_lab",
        "Toastoiden-Forscher präsentieren stolz: »Wir haben Brot erfunden, das sich selbst toastet!« "
        "Es hat das Labor übernommen.",
        (
            opt(
                "Das Brot bekämpfen.",
                out("Nach zähem Ringen ist es Croûtons.", 2, scrap="med", parts=2),
                out("Es war hartes Brot.", 1, hurt=35, scrap="med"),
            ),
            opt(
                "Aushungern: Alle Butter entfernen.",
                out("Es wird trocken und gibt auf. Geniale Taktik.", scrap="med"),
            ),
            opt(
                "Einen Knödel als Diplomaten schicken.",
                out(
                    "Teigwaren unter sich. Es wird Frieden geschlossen und ein Handelsabkommen für Soße.",
                    scrap="high",
                    augment="random",
                ),
                req="crew:dumpling",
            ),
        ),
        tags=("toast",),
        kind="distress",
        portrait="toast",
    ),
    Event(
        "toast_warranty",
        "Ein Toastoid funkt verzweifelt: »Meine Garantie läuft in fünf Minuten ab!«",
        (
            opt(
                "Mit Vollgas zum Kundendienst.",
                out(
                    "Geschafft! In letzter Sekunde. Der Dank: ein Ersatzteilpaket.",
                    2,
                    parts=3,
                    fuel=-1,
                ),
                out(
                    "Zu spät. Er ist jetzt ein Oldtimer und möchte die Welt sehen.",
                    1,
                    crew="toast",
                    fuel=-1,
                ),
                req="fuel:1",
            ),
            opt(
                "Selbst reparieren.",
                out("Zwei Schrauben bleiben übrig. Er läuft trotzdem besser.", scrap="med"),
                req="system:drones",
            ),
            leave("»Garantiert nicht mein Problem.«"),
        ),
        tags=("toast", "civil"),
        kind="distress",
        portrait="toast",
    ),
    # ---------------------------------------------------------------- Krabblonier
    Event(
        "crab_duel",
        "Ein Krabblonier-Häuptling versperrt den Weg. »Ein Zweikampf! Schere gegen, äh, was auch immer "
        "das da an deinen Armen ist.«",
        (
            opt(
                "Annehmen.",
                out(
                    "Überraschend: Du gewinnst durch Schnick, Schnack, Schnuck. Er hat immer Schere.",
                    2,
                    scrap="high",
                ),
                out("Es wird unschön.", 1, lose_crew=1),
                out(
                    "Unentschieden nach Erschöpfung. Ihr teilt euch Algenchips.",
                    1,
                    scrap="low",
                    hurt=30,
                ),
            ),
            opt(
                "Deinen Krabblonier schicken.",
                out(
                    "Schnipp. Vorbei. Der Häuptling überreicht dir ehrfürchtig seine Bordkanone.",
                    weapon="random",
                    scrap="med",
                ),
                req="crew:crab",
            ),
            opt(
                "Knoblauchbutter vorzeigen.",
                out("Panik bricht aus. Sie lassen beim Fliehen alles fallen.", scrap="med"),
                req="crew:dumpling",
            ),
            opt("Ablehnen.", out("»Feigling! Dann eben alle!«", fight="crab")),
        ),
        tags=("crab", "hostile"),
        portrait="crab",
    ),
    Event(
        "crab_nursery",
        "Du landest versehentlich in einem Krabblonier-Kindergarten. Vierzig kleine Scheren drehen "
        "sich zu dir um. »SPIELEN!«",
        (
            opt(
                "Fangen spielen.",
                out(
                    "Du wurdest gefangen. Vierzigmal. Die Erzieherin gibt dir ein Fleißsternchen und Schrott.",
                    2,
                    hurt=30,
                    scrap="med",
                ),
                out(
                    "Eines der Kleinen hat sich im Frachtraum versteckt und ist jetzt, nun ja, ausgewachsen.",
                    1,
                    crew="crab",
                ),
            ),
            opt(
                "Eine Geschichte vorlesen.",
                out(
                    "»Die kleine Raupe Nimmersatt gegen Godzilla«. Riesenerfolg.",
                    scrap="low",
                    heal=30,
                ),
            ),
            leave("Rückwärts hinausgehen. Nein, seitwärts."),
        ),
        tags=("crab",),
        portrait="crab",
    ),
    Event(
        "crab_buffet",
        "Ein Krabblonier-Restaurant wirbt mit »All you can zwick«. Hinten in der Küche ruft jemand "
        "um Hilfe.",
        (
            opt(
                "Die Küche stürmen.",
                out("Du befreist den Tellerwäscher. Er schließt sich dir an.", 2, crew="random"),
                out(
                    "Es war der Koch. Er rief: »Hilfe, der Nudelauflauf ist zu gut!« Peinlich.",
                    1,
                    scrap=-10,
                    fight="crab",
                ),
            ),
            opt(
                "Das Buffet stürmen.",
                out("Vier Teller später bist du im Frieden mit der Galaxis.", heal=100, scrap=-8),
                req="scrap:8",
            ),
            leave(),
        ),
        tags=("crab",),
        kind="distress",
        portrait="crab",
    ),
    # ------------------------------------------------------------------ Knödeloide
    Event(
        "dumpling_oma",
        "Eine uralte Knödeloidin funkt dich an: »Ihr seid ja ganz dünn! Kommt sofort essen!« Es ist "
        "keine Bitte.",
        (
            opt(
                "Essen kommen.",
                out(
                    "Nach neun Portionen darfst du gehen. Du bekommst Reste mit. Die Reste wiegen 200 Kilo und "
                    "dichten die Hülle ab.",
                    3,
                    heal=100,
                    hull=6,
                ),
                out("Du sagst »danke, ich bin satt«. Totenstille. Fehler.", 1, fight="dumpling"),
            ),
            opt(
                "Nach dem Rezept fragen.",
                out(
                    "Sie flüstert es nur deinem Knödeloiden zu. Er weint. Danach ist er ein anderer Kloß.",
                    augment="nano_med",
                ),
                req="crew:dumpling",
            ),
            leave("Höflich ablehnen und sehr schnell fliegen."),
        ),
        tags=("dumpling", "civil"),
        portrait="dumpling",
    ),
    Event(
        "dumpling_mine",
        "Knödeloide bauen Semmelbrösel ab. Der Stollen ist eingestürzt, drei Bergleute sind "
        "paniert.",
        (
            opt(
                "Mit Lasern freischießen.",
                out("Knusprig, aber am Leben! Sie teilen die Ausbeute.", 2, scrap="high"),
                out(
                    "Zu heiß. Jetzt sind sie frittiert. Man ist geteilter Meinung.", 1, scrap="low"
                ),
            ),
            opt(
                "Einen Knödel hineinrollen.",
                out(
                    "Er drückt den Schutt einfach weg. Mit dem Bauch. Einer der Kumpel kommt mit.",
                    crew="dumpling",
                    scrap="med",
                ),
                req="crew:dumpling",
            ),
            leave(),
        ),
        tags=("dumpling",),
        kind="distress",
        portrait="dumpling",
    ),
    Event(
        "dumpling_sauce",
        "Ein Tanker mit 40.000 Litern Bratensoße hat ein Leck. Drei Fraktionen streiten bereits "
        "um die Pfütze.",
        (
            opt(
                "Abdichten helfen.",
                out("Die Reederei zahlt gut. Der Geruch bleibt für immer im Schiff.", scrap="high"),
            ),
            opt(
                "Einen Löffel nehmen.",
                out("Exzellent. Die Besatzung ist gestärkt.", 1, heal=60),
                out("Man hat dich gesehen. SOSSENDIEB!", 1, fight="dumpling"),
            ),
            opt(
                "Alles aufsaugen.",
                out(
                    "Dein Saugoid ist voll. Sehr voll. Und sehr glücklich. Du verkaufst den "
                    "Beutel.",
                    scrap="high",
                    fuel=2,
                ),
                req="crew:vacuum",
            ),
        ),
        tags=("dumpling", "hostile"),
        portrait="dumpling",
    ),
    # ------------------------------------------------------------------- Lumenauten
    Event(
        "lumen_blackout",
        "Stromausfall bei den Lumenauten. Eine ganze Stadt sitzt im Dunkeln und erzählt sich "
        "Gruselgeschichten über Energiesparmodi.",
        (
            opt(
                "Die Notbatterie anschließen.",
                out(
                    "Es werde Licht! Sie überhäufen dich mit Dankesstrahlen.",
                    scrap="high",
                    upgrade="random",
                ),
                req="system:battery",
            ),
            opt(
                "Kurbeln.",
                out("Sechs Stunden Handkurbel. Muskelkater, aber Ruhm.", scrap="med", fleet=1),
            ),
            opt(
                "Deinen Lumenauten eine Rede halten lassen.",
                out(
                    "»Freunde, das Licht war immer in uns.« Alle gehen an. Einer kommt mit.",
                    crew="lumen",
                ),
                req="crew:lumen",
            ),
            leave("Im Dunkeln ist gut munkeln."),
        ),
        tags=("lumen",),
        kind="distress",
        portrait="lumen",
    ),
    Event(
        "lumen_quiz",
        "Ein Lumenaut in Robe: »Beantworte meine Frage und sei erleuchtet: Wie viele von uns braucht "
        "man, um einen Menschen einzuschrauben?«",
        (
            opt("»Einen.«", out("»Pragmatisch.« Er gibt dir Kleingeld.", scrap="low")),
            opt(
                "»Keinen. Er schraubt sich selbst rein.«",
                out(
                    "Schallendes Klirren. Er lacht, bis ihm ein Glühdraht "
                    "reißt, und schenkt dir Ausrüstung.",
                    item="random",
                ),
            ),
            opt(
                "»Das ist Diskriminierung.«",
                out(
                    "»Richtig!« Er umarmt dich. Du hast jetzt leichte Verbrennungen.",
                    1,
                    hurt=15,
                    scrap="high",
                ),
                out("»ALLES IST DISKRIMINIERUNG!« Er wird sehr hell.", 1, fight="lumen"),
            ),
        ),
        tags=("lumen", "civil"),
        portrait="lumen",
    ),
    Event(
        "lumen_moths",
        "Ein Lumenauten-Frachter wird von weltraumgroßen Motten verfolgt. »HILFE, SIE LIEBEN MICH!«",
        (
            opt(
                "Die Motten vertreiben.",
                out("Du wedelst mit einem Handtuch. Überraschend wirksam.", 2, scrap="med", fuel=2),
                out(
                    "Die Motten fressen ein Loch in deine Hülle. Sie dachten, es sei Kaschmir.",
                    1,
                    breach=1,
                    scrap="med",
                ),
            ),
            opt(
                "Die Beleuchtung tarnen.",
                out("Licht aus, Motten weg. Der Frachter ist begeistert.", scrap="high"),
                req="system:cloaking",
            ),
            leave("Wahre Liebe soll man nicht stören."),
        ),
        tags=("lumen", "civil"),
        kind="distress",
        portrait="lumen",
    ),
    # ------------------------------------------------------------------ Glibberaner
    Event(
        "slime_poker",
        "Ein Glibberaner lädt zum Pokern. »Keine Sorge, ich lese KEINE Gedanken«, sagt er, bevor du "
        "etwas denken konntest.",
        (
            opt(
                "Mitspielen (20 Schrott).",
                out(
                    "Du denkst die ganze Zeit an Elefanten in Tutus. Er verliert die Fassung und das Spiel.",
                    1,
                    scrap="high",
                ),
                out(
                    "Er nennt deine Karten, deine Kontonummer und deinen Schulschwarm.",
                    2,
                    scrap=-20,
                ),
                req="scrap:20",
            ),
            opt(
                "Deinen Glibberaner spielen lassen.",
                out(
                    "Beide starren sich eine Stunde lang an. Dann seufzt er "
                    "und schiebt dir alles rüber.",
                    scrap="high",
                    augment="random",
                ),
                req="crew:slime",
            ),
            leave("»Ich weiß, dass du gehst.« Ja, tschüss."),
        ),
        tags=("slime", "nebula"),
        portrait="slime",
    ),
    Event(
        "slime_therapy",
        "Eine Glibberaner-Praxis im Nebel: »Therapie. Wir wissen schon, was los ist.«",
        (
            opt(
                "Einen Termin nehmen (15 Schrott).",
                out(
                    "»Es ist deine Mutter.« Alle fühlen sich besser und lernen etwas über sich.",
                    scrap=-15,
                    heal=100,
                    xp=("combat", 5),
                ),
                req="scrap:15",
            ),
            opt(
                "Im Wartezimmer Zeitschriften lesen.",
                out(
                    "Ausgabe von 1987. Darin: ein Gutschein und eine Sternenkarte.",
                    reveal=True,
                    scrap="low",
                ),
            ),
            leave("»Ablehnung. Interessant.«"),
        ),
        tags=("slime", "nebula"),
        portrait="slime",
    ),
    Event(
        "slime_trap",
        "»Hilfe, wir sind ganz harmlos und in Not!«, blubbert es aus dem Nebel. »Und wir haben "
        "GARANTIERT keine Waffen!«",
        (
            opt(
                "Hinfliegen und helfen.",
                out("Überraschung: Sie hatten Waffen.", 2, fight="slime", hazard="nebula"),
                out(
                    "Überraschung: Es stimmt! Sie schämen sich für ihre Formulierung und belohnen dich.",
                    1,
                    scrap="high",
                ),
            ),
            opt(
                "Zurückdenken: »Ich weiß Bescheid.«",
                out("»Oh. Peinlich.« Sie zahlen Schweigegeld.", scrap="med"),
                req="crew:slime",
            ),
            leave("Winken und weiter."),
        ),
        tags=("slime", "nebula"),
        kind="distress",
        portrait="slime",
    ),
    # --------------------------------------------------------------------- Saugoide
    Event(
        "vacuum_parking",
        "Ein Saugoid saugt einen Parkplatz. Der Parkplatz ist 9.000 Kilometer lang. »Nur noch die "
        "Ecken!«, ruft er seit drei Jahrhunderten.",
        (
            opt(
                "Beim Saugen helfen.",
                out("Zwischen den Fugen: Münzen aus sieben Epochen!", 2, scrap="high", fleet=1),
                out(
                    "Du hast einen Teppichfaden erwischt. Der Parkplatz ribbelt sich auf.",
                    1,
                    hull=-3,
                    scrap="med",
                ),
            ),
            opt(
                "Den Beutel wechseln.",
                out("Er weint Staub. »So nett war noch keiner.« Er kommt mit.", crew="vacuum"),
                req="parts:1",
            ),
            leave("Vorsichtig drüberfliegen, ist noch feucht."),
        ),
        tags=("vacuum",),
        portrait="vacuum",
    ),
    Event(
        "vacuum_hole",
        "Kein schwarzes Loch. Nur ein sehr ehrgeiziger Saugoid auf Stufe 9.",
        (
            opt(
                "Vollschub weg!",
                out("Knapp. Eine Antenne ist weg.", 2, hull=-2),
                out("Ein Teil deiner Vorräte ist jetzt in seinem Beutel.", 1, missiles=-3),
            ),
            opt(
                "Den Stecker ziehen.",
                out(
                    "Stille. Ganz viel Stille. Und ein Berg Zeug, das er eingesaugt hatte.",
                    scrap="high",
                    missiles=3,
                ),
                req="system:teleporter",
            ),
            opt(
                "Einen Teppich hinwerfen.",
                out(
                    "Er verschluckt sich. Du nutzt die Gelegenheit zum Angriff. Er leider auch.",
                    fight="vacuum",
                ),
            ),
        ),
        tags=("vacuum", "hostile"),
        portrait="vacuum",
    ),
    # ----------------------------------------------------------------- Paragrafianer
    Event(
        "clerk_permit",
        "»Haben Sie eine Genehmigung für diese Genehmigung?« Eine Schranke mitten im All. Links und "
        "rechts davon: unendlich viel Platz.",
        (
            opt(
                "Die Gebühr zahlen (18 Schrott).",
                out(
                    "Du bekommst einen Stempel. Er ist wunderschön. Dahinter "
                    "liegt eine sichere Route.",
                    scrap=-18,
                    fleet=-2,
                ),
                req="scrap:18",
            ),
            opt(
                "Einfach außen herum fliegen.",
                out("Hinter dir hörst du jemanden hyperventilieren.", 2),
                out("»ORDNUNGSWIDRIGKEIT!«", 1, fight="clerk"),
            ),
            opt(
                "Formular 27b vorlegen.",
                out(
                    "Dein Paragrafianer hat IMMER ein Formular 27b dabei. Applaus im "
                    "gesamten Amt. Man erstattet dir Gebühren zurück.",
                    scrap="high",
                ),
                req="crew:clerk",
            ),
        ),
        tags=("clerk", "zob", "civil"),
        portrait="clerk",
    ),
    Event(
        "clerk_queue",
        "Eine Warteschlange zieht sich durch drei Sonnensysteme. Niemand weiß, wofür. Alle sind sich "
        "einig, dass es sich lohnt.",
        (
            opt(
                "Anstellen.",
                out(
                    "Nach neun Stunden bist du dran. Es gibt kostenlose Kugelschreiber! Und eine Waffe.",
                    2,
                    weapon="random",
                    fleet=2,
                ),
                out("Du bist dran. »Wir schließen jetzt.«", 1, fleet=2),
            ),
            opt(
                "»Ich hab nur eine kurze Frage!«",
                out("Niemand wagt zu widersprechen. Du bekommst alles sofort.", 1, item="random"),
                out("Die Menge wird zum Mob.", 1, fight="clerk"),
            ),
            leave("Weg hier, bevor man dir eine Nummer gibt."),
        ),
        tags=("clerk",),
        portrait="clerk",
    ),
    Event(
        "clerk_lost",
        "Ein junger Paragrafianer schwebt vor seinem Amt. Man hat ihn suspendiert, weil er einem "
        "Bürger geholfen hat.",
        (
            opt(
                "Ihn anheuern.",
                out(
                    "»Ich darf helfen? Einfach so? OHNE FORMULAR?« Er zittert vor Glück.",
                    crew="clerk",
                ),
            ),
            opt(
                "Seinen Chef zur Rede stellen.",
                out(
                    "Der Chef sucht noch nach dem Beschwerdeformular, als du seinen Schreibtisch ausräumst.",
                    1,
                    scrap="high",
                ),
                out("Der Chef hat ein Beschwerdeformular. Und einen Kreuzer.", 1, fight="clerk"),
            ),
            leave(),
        ),
        tags=("clerk",),
        kind="distress",
        portrait="clerk",
    ),
    # ------------------------------------------------------------------------ Piraten
    Event(
        "pirate_toll",
        "»Harr! Schutzgeld! Wir schützen dich vor, äh, uns!« Der Piratenkapitän liest vom Zettel ab.",
        (
            opt(
                "Zahlen (20 Schrott).",
                out("»Harr, danke! Beleg gibt's per Post.«", scrap=-20),
                req="scrap:20",
            ),
            opt("Kämpfen.", out("»Harr! Das steht nicht auf dem Zettel!«", fight="pirate")),
            opt(
                "Nach der Gewerbeanmeldung fragen.",
                out(
                    "Er wird blass. »G-Gewerbe...?« Er zahlt DIR etwas, damit du niemandem etwas sagst.",
                    scrap="med",
                ),
                req="crew:clerk",
            ),
            opt(
                "Ihn mit dem Jingle beschallen.",
                out(
                    "»Seitenbacher ... Müsli ... von ...« Er steuert summend "
                    "in einen Asteroiden. Du sammelst den Rest ein.",
                    scrap="high",
                ),
                req="system:mind",
            ),
        ),
        tags=("pirate", "civil", "hostile"),
        portrait="human",
    ),
    Event(
        "pirate_school",
        "Eine Piratenschule auf Klassenfahrt. Lehrerin: »Kinder, was sagt man, wenn man ein Schiff "
        "überfällt?« Chor: »BIT-TE!«",
        (
            opt(
                "Sich pädagogisch wertvoll überfallen lassen.",
                out(
                    "Sie nehmen zwölf Schrott und bedanken sich brav. Die Lehrerin steckt dir heimlich mehr zu.",
                    scrap="med",
                ),
            ),
            opt(
                "Den Kindern Kämpfen beibringen.",
                out("Ihr lernt voneinander. Die Kinder beißen.", hurt=20, xp=("combat", 7)),
            ),
            leave("Sehr schnell die Türen verriegeln."),
        ),
        tags=("pirate",),
        portrait="human",
    ),
    Event(
        "pirate_market",
        "Ein Flohmarkt für Piraten. Alles garantiert »vom Laster gefallen«. Der Laster steht "
        "daneben und brennt.",
        (
            opt(
                "Eine Überraschungskiste kaufen (30 Schrott).",
                out("Eine Waffe, noch warm!", 2, scrap=-30, weapon="random"),
                out("Eine Drohne mit Kindersitz.", 1, scrap=-30, drone="random"),
                out(
                    "Eine Kiste voller kleinerer Kisten. In der letzten: ein Zettel mit »Haha«.",
                    1,
                    scrap=-30,
                ),
                req="scrap:30",
            ),
            opt(
                "Feilschen, bis alle weinen.",
                out("Der Verkäufer zahlt am Ende dafür, dass du gehst.", scrap="med", missiles=3),
                req="crew:human",
            ),
            leave("Nur gucken."),
        ),
        tags=("pirate", "hostile"),
        portrait="human",
    ),
    Event(
        "pirate_temp_work",
        "Ein Piratenschiff mit Aufschrift »ZEITARBEIT« bietet dir »hochmotiviertes Personal« an. "
        "Aus dem Laderaum klopft es sehr motiviert.",
        (
            opt(
                "Kämpfen und alle befreien.",
                out(
                    "»Moment, wir haben einen Tarifvertrag!« Haben sie nicht.",
                    fight="pirate",
                    win=out(
                        "Die Befreiten jubeln. Jemand bleibt gleich bei dir, bei voller Bezahlung.",
                        crew="random",
                        scrap="med",
                    ),
                ),
            ),
            opt(
                "Die Leute freikaufen (45 Schrott).",
                out("Du zerreißt den Vertrag. Alle Seiten.", scrap=-45, crew="random"),
                req="scrap:45",
            ),
            leave("Wegsehen.", "Das Klopfen verfolgt dich noch lange."),
        ),
        tags=("pirate", "hostile", "nebula"),
        portrait="human",
    ),
    # ------------------------------------------------------------------------- ZOB
    Event(
        "zob_checkpoint",
        "ZOB-Kontrolle. »Fahrzeugpapiere, Warndreieck, Verbandskasten. Und warum haben Sie das "
        "nicht im Kalender eingetragen?«",
        (
            opt(
                "Das Warndreieck vorzeigen.",
                out("Es ist abgelaufen. Dreiecke laufen ab. Kampf!", 2, fight="zob"),
                out("»Vorbildlich.« Er ist so gerührt, dass er dich durchwinkt.", 1, fleet=-1),
            ),
            opt(
                "»Ich bin in einem Funkloch *krrrzzz*«",
                out("Er wartet höflich, bis du wieder Empfang hast. Du bist längst weg.", 1),
                out("»Ich kann Sie sehen.«", 1, fight="zob"),
            ),
            opt(
                "Tarnen.",
                out("Du bist weg. Er schreibt einen Strafzettel an niemanden.", scrap="low"),
                req="system:cloaking",
            ),
        ),
        tags=("zob", "civil", "hostile"),
        portrait="human",
    ),
    Event(
        "zob_deserter",
        "Ein ZOB-Beamter funkt flüsternd: »Ich habe heute 14 Besprechungen gehabt. In einer ging es "
        "um die Farbe der Besprechungen. Holt mich hier raus.«",
        (
            opt(
                "Ihn aufnehmen.",
                out(
                    "Er kommt mit einem Karton voller Büromaterial und Geheimdokumenten.",
                    3,
                    crew="human",
                    fleet=-1,
                ),
                out("Es war eine Falle! Die 15. Besprechung bist DU.", 1, fight="zob"),
            ),
            opt(
                "Nur die Dokumente nehmen.",
                out("Baupläne, Flottenrouten, ein Speiseplan.", reveal=True, fleet=-2),
            ),
            leave("»Viel Kraft.«"),
        ),
        tags=("zob", "civil", "nebula"),
        kind="distress",
        portrait="human",
    ),
    Event(
        "zob_depot",
        "Ein unbewachtes ZOB-Lager. Am Tor: »Zutritt nur für Befugte, siehe Anhang 4.« Anhang 4 fehlt.",
        (
            opt(
                "Einbrechen.",
                out(
                    "Büroklammern, Büroklammern, Raketen, Büroklammern!", 2, missiles=6, scrap="med"
                ),
                out(
                    "Der Alarm ist eine PowerPoint-Präsentation. Sie ist tödlich.",
                    1,
                    hurt=30,
                    scrap="med",
                ),
                out("Der Nachtwächter ist pünktlich.", 1, fight="zob"),
            ),
            opt(
                "Anhang 4 nachreichen.",
                out(
                    "Dein Paragrafianer verfasst ihn aus dem Stand. Man hilft euch beim Tragen.",
                    missiles=6,
                    scrap="high",
                    parts=2,
                ),
                req="crew:clerk",
            ),
            leave(),
        ),
        tags=("zob", "hostile"),
        portrait="human",
    ),
    Event(
        "zob_relay",
        "Ein Funkmast der ZOB sendet Kalendereinladungen in alle Richtungen. Deine Crew hat schon 312 "
        "Termine.",
        (
            opt(
                "Den Mast sprengen (1 Rakete).",
                out(
                    "Ruhe. Himmlische Ruhe. Die Flotte findet dich nicht mehr so leicht.",
                    missiles=-1,
                    fleet=-2,
                ),
                req="missiles:1",
            ),
            opt(
                "Alle Termine auf »nie« verschieben.",
                out(
                    "Die gesamte ZOB hat plötzlich frei und weiß nicht, was sie tun soll. Panik!",
                    fleet=-3,
                    scrap="med",
                ),
                req="system:hacking",
            ),
            opt(
                "Einen Termin annehmen.",
                out("Es gibt Kekse! Und eine Verhaftung.", heal=30, fight="zob"),
            ),
        ),
        tags=("zob", "hostile", "civil"),
        portrait="",
    ),
    # ------------------------------------------------------------------- civil/human
    Event(
        "neighbour",
        "»Entschuldigung, Ihr Antrieb ist zu laut. Es ist Mittagsruhe.« Ein Rentner im Bademantel steht "
        "auf seinem Asteroiden.",
        (
            opt(
                "Sich entschuldigen und leise weiterschweben.",
                out(
                    "Er schenkt dir Zucchini aus eigenem Anbau. Sie sind so groß, dass sie als Raketen "
                    "durchgehen.",
                    missiles=4,
                ),
            ),
            opt(
                "Hupen.",
                out("Er hat eine Dashcam. Und einen Anwalt. Und eine Flakstellung.", 1, hull=-3),
                out(
                    "Er hupt zurück. Ihr hupt eine Weile. Es entsteht Freundschaft.", 1, scrap="med"
                ),
            ),
            opt(
                "Mit ihm über früher reden.",
                out(
                    "Dein Mensch und er schimpfen zwei Stunden über alles. Beide "
                    "strahlen. Er gibt dir seinen Dachbodenfund.",
                    item="random",
                    fleet=1,
                ),
                req="crew:human",
            ),
        ),
        tags=("human", "civil"),
        portrait="human",
    ),
    Event(
        "garden_gnome",
        "Ein Gartenzwerg-Kollektiv fordert Unabhängigkeit und einen Mindestlohn. Sie haben Angeln und "
        "sind bereit, sie einzusetzen.",
        (
            opt(
                "Vermitteln.",
                out(
                    "Einigung! Sie bekommen einen eigenen Vorgarten. Du bekommst Provision.",
                    2,
                    scrap="high",
                ),
                out("Beide Seiten sind unzufrieden. Also ein echter Kompromiss.", 1, scrap="low"),
            ),
            opt(
                "Sich der Revolution anschließen.",
                out("Der Vorgarten brennt! Und du auch ein bisschen.", fire=2, scrap="high"),
            ),
            leave("Zipfelmütze lüften und weiter."),
        ),
        tags=("human", "civil"),
    ),
    Event(
        "flea_market",
        "Sternenflohmarkt! Eine Dame verkauft »Kram, 5 Schrott«, »Zeug, 15 Schrott« und »Dings, "
        "40 Schrott«.",
        (
            opt(
                "Kram kaufen.",
                out("Ein Glas voller Knöpfe. Und zwei Espressotassen, voll.", scrap=-5, fuel=2),
                req="scrap:5",
            ),
            opt(
                "Zeug kaufen.",
                out("Praktisches Zeug! Drohnenteile und Raketen.", scrap=-15, parts=2, missiles=2),
                req="scrap:15",
            ),
            opt(
                "Dings kaufen.",
                out(
                    "Niemand weiß, was es ist. Aber es passt perfekt ins Schiff.",
                    scrap=-40,
                    augment="random",
                ),
                req="scrap:40",
            ),
            leave("»Nur schauen, danke.«"),
        ),
        tags=("human", "civil"),
    ),
    # ------------------------------------------------------------------------ nebula
    Event(
        "fog_lost",
        "Im Dunst triffst du ein Schiff, das seit 40 Jahren nach dem Weg fragt, es aber nicht zugeben "
        "will.",
        (
            opt(
                "Unauffällig den Weg zeigen.",
                out("»Das wusste ich.« Er wirft dir trotzdem etwas zu.", scrap="med", fuel=1),
            ),
            opt(
                "Gemeinsam verirren.",
                out("Ihr findet ein vergessenes Depot!", 1, item="random", scrap="low"),
                out("Ihr findet euch. Innerlich. Äußerlich nicht.", 1, fuel=-1, heal=50),
            ),
            leave(),
        ),
        tags=("nebula",),
    ),
    Event(
        "fog_voice",
        "Eine Stimme aus dem Nebel: »Marco!«",
        (
            opt(
                "»Polo!«",
                out("Kichern. Eine Kiste treibt heran.", 2, scrap="med", missiles=2),
                out("»HAB DICH!«", 1, boarders=("slime", 2)),
            ),
            opt(
                "Schweigen.",
                out("»... Marco?« Es klingt traurig. Du fliegst mit schlechtem Gewissen weiter."),
            ),
            opt(
                "Die Sensoren hochfahren.",
                out(
                    "Ein automatisches Spielzeugschiff aus einem vergangenen Jahrhundert, "
                    "randvoll mit Batterien.",
                    parts=3,
                    scrap="med",
                ),
                req="system:sensors:2",
            ),
        ),
        tags=("nebula",),
    ),
    # --------------------------------------------------------------------- final sector
    Event(
        "final_repair",
        "Ein Außenposten der Feierabend-Föderation. »Wir haben Schraubenschlüssel, Suppe und "
        "Hoffnung. Die Suppe ist aus.«",
        (
            opt(
                "Reparieren lassen.",
                out(
                    "Alle packen mit an. Jemand klebt einen Glückskeks an die Hülle.",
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
        "Ein Versorgungsschiff der Föderation: »Nehmt alles! Für den Feierabend!«",
        (
            opt(
                "Danke!",
                out(
                    "Raketen, Teile, Espresso und ein selbst gemalter Glücksdrache.",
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
