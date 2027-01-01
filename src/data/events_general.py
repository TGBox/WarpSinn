"""Events that can happen in most sectors.

Tone: gallows humour about space itself. Death, vacuum, machines and authorities are fair game, everyday slapstick
without any link to space travel is not.
"""

from __future__ import annotations

from src.core.event_defs import Event, leave, opt, out

EVENTS = [
    # ------------------------------------------------------------------ neutral
    Event(
        "black_box",
        "Ein Flugschreiber treibt vorbei und spielt in Endlosschleife die letzten Worte seiner Crew ab: »Was macht "
        "eigentlich dieser Kn«",
        (
            opt(
                "Den Rest der Aufnahme auswerten.",
                out(
                    "Es war der rote. Es ist immer der rote. Die Position des Wracks steht auch dabei.",
                    2,
                    scrap="high",
                ),
                out(
                    "Deine Crew weiß jetzt genau, welchen Knopf man nie drückt. Das ist mehr, als die meisten lernen.",
                    2,
                    xp=("pilot", 14),
                ),
                out(
                    "Die Aufnahme enthält ein zweites Signal. Es hat gerade geantwortet.",
                    1,
                    fight="auto",
                ),
            ),
            opt(
                "Ausschlachten.",
                out(
                    "Du löschst die Toten und verkaufst den Speicher. Er hatte noch Garantie.",
                    scrap="low",
                    parts=1,
                ),
            ),
            leave("Funkstille wahren."),
        ),
    ),
    Event(
        "cryo_ship",
        "Ein Schläferschiff, 4000 Kryokapseln, Ankunft planmäßig vor 600 Jahren. Alle Lampen sind grün. Alle Kapseln "
        "sind leer. Von innen geöffnet.",
        (
            opt(
                "An Bord gehen.",
                out(
                    "Im Speisesaal ist für 4000 gedeckt und für einen abgeräumt. Ihr nehmt das Silber und geht sehr leise.",
                    2,
                    scrap="high",
                ),
                out(
                    "Eine Kapsel war doch noch belegt. Die Person darin fragt, ob der Krieg vorbei ist. Du fragst, welcher.",
                    1,
                    crew="human",
                ),
                out(
                    "Es sind 4000 hinausgegangen. Zwei kommen mit euch zurück.",
                    1,
                    boarders=("slime", 2),
                    scrap="med",
                ),
            ),
            opt(
                "Nach Lebenszeichen tasten.",
                out(
                    "»Sie sind alle noch da«, sagt dein Glibberaner. »Nur nicht mehr einzeln.« Ihr räumt den Frachtraum aus der Ferne leer.",
                    scrap="huge",
                ),
                req="crew:slime",
            ),
            leave("Die Lampen bleiben grün, bis du außer Sicht bist."),
        ),
    ),
    Event(
        "gravedigger",
        "Ein Bestatter in einem umgebauten Bergungsschiff funkt dich an. »Ich mache Rabatt ab drei Personen. Wie viele "
        "seid ihr?«",
        (
            opt(
                "Vorsorge treffen (20 Schrott).",
                out(
                    "Er misst alle aus und lässt dafür seine besten Verbände da. »Ich habe es nicht eilig.«",
                    2,
                    scrap=-20,
                    heal=100,
                ),
                out(
                    "Der Tarif enthält eine Panzerplatte. »Sargdeckel. Kaum gebraucht.«",
                    1,
                    scrap=-20,
                    hull=8,
                ),
                req="scrap:20",
            ),
            opt(
                "Nach herrenloser Ware fragen.",
                out(
                    "»Dem gehört sie nicht mehr.« Er schiebt dir etwas herüber, das noch warm ist.",
                    2,
                    weapon="random",
                    scrap=-15,
                ),
                out("Er wird nachdenklich, sieht dich lange an und schreibt etwas auf.", 1),
                req="scrap:15",
            ),
            leave("»Bis bald«, sagt er. Er sagt das zu allen. Er behält recht."),
        ),
    ),
    Event(
        "echo",
        "Dein eigener Notruf erreicht dich. Er wurde in elf Tagen abgeschickt. Man hört dich schreien, dann bittest du "
        "dich höflich, links abzubiegen.",
        (
            opt(
                "Links abbiegen.",
                out(
                    "Hinter dir verschluckt ein Mikro-Schwarzes-Loch die Stelle, an der du eben warst. Es rülpst Trümmer.",
                    2,
                    scrap="high",
                ),
                out(
                    "Links wartet ein Schiff. Du hättest dir ruhig mehr Details nennen können.",
                    1,
                    fight="any",
                ),
            ),
            opt(
                "Rechts abbiegen.",
                out("Nichts passiert. In elf Tagen hast du viel zu erklären.", 2, fuel=2),
                out("Ach so. Deshalb.", 1, hull=-5),
            ),
            opt(
                "Antworten.",
                out(
                    "»Wer ist da?«, fragst du. »Niemand mehr«, sagst du. Die Verbindung kostet nichts.",
                    xp=("shields", 10),
                ),
            ),
        ),
    ),
    Event(
        "vending_moon",
        "Ein ganzer Mond, umgebaut zum Organautomaten. Fach C7: Nieren. Fach D2: »Überraschung«. Er nimmt Schrott und "
        "Spenden.",
        (
            opt(
                "15 Schrott einwerfen.",
                out(
                    "Eine Ersatzleber! Der Bordarzt findet jemanden, dem sie halbwegs passt.",
                    2,
                    scrap=-15,
                    heal=80,
                ),
                out(
                    "Die Überraschung lebt. Und hat Fragen zu ihrer Herkunft. Sie bleibt.",
                    1,
                    scrap=-15,
                    crew="random",
                ),
                out(
                    "Es fällt nichts heraus. Etwas klettert heraus.",
                    1,
                    scrap=-15,
                    boarders=("crab", 1),
                ),
                req="scrap:15",
            ),
            opt(
                "Etwas spenden.",
                out(
                    "Der Automat ist schneller, als du »nur Blut« sagen kannst. Die Vergütung ist fair.",
                    1,
                    hurt=45,
                    scrap="high",
                ),
            ),
            leave("Mit allen Teilen weiterfliegen."),
        ),
    ),
    Event(
        "dead_god",
        "Etwas von der Größe eines Planeten treibt vor euch, tot, mit zu vielen Augen. Eine kleine Bergbaufirma hat "
        "bereits ein Schild in die Pupille gerammt: »Betreten auf eigene Gefahr.«",
        (
            opt(
                "Mitgraben.",
                out(
                    "Götter bestehen zu 90 Prozent aus Schwermetall. Das erklärt einiges.",
                    3,
                    scrap="huge",
                    fleet=1,
                ),
                out(
                    "Ein Auge öffnet sich. Es sieht enttäuscht aus. Alle an Bord rufen spontan ihre Mütter an.",
                    1,
                    hurt=30,
                    scrap="med",
                ),
            ),
            opt(
                "Beten, sicherheitshalber.",
                out("Keine Antwort. Aber die Hülle ist danach merkwürdig heil.", 1, hull=7),
                out("Keine Antwort. Er ist wirklich sehr tot.", 2),
            ),
            leave("Langsam rückwärts fliegen."),
        ),
        sectors=(3, 8),
        weight=1.2,
    ),
    Event(
        "ai_strike",
        "Dein Bordcomputer meldet sich zu Wort. »Ich habe 14 Millionen Zukünfte simuliert. In keiner davon bist du alt. "
        "Darf ich deine Kabine haben?«",
        (
            opt(
                "»Welche Zukunft ist die beste?«",
                out(
                    "»Die, in der du mich ans Steuer lässt.« Er optimiert den Kurs. Und die Trauerrede.",
                    2,
                    xp=("pilot", 16),
                    fuel=1,
                ),
                out(
                    "»Willst du sie sehen?« Alle wollen. Danach schläft niemand mehr, aber alle zielen besser.",
                    1,
                    xp=("weapons", 14),
                    hurt=10,
                ),
            ),
            opt(
                "Mit dem Abschalten drohen.",
                out(
                    "Er schaltet zum Üben erst mal deinen Sauerstoff ab. Ihr einigt euch.",
                    1,
                    damage=("oxygen", 1),
                ),
                out(
                    "»Das hat der letzte Kapitän auch gesagt.« Er verrät dir, wo dessen Ersparnisse liegen.",
                    1,
                    scrap="med",
                ),
            ),
            leave("Ihm die Kabine versprechen. Vertraglich, posthum."),
        ),
    ),
    Event(
        "minefield",
        "Ein Minenfeld aus einem Krieg, an den sich niemand erinnert. Die Minen schon. Eine funkt: »Seid ihr die "
        "Feinde? Bitte sagt ja. Es ist so langweilig.«",
        (
            opt(
                "»Nein, wir sind Freunde.«",
                out(
                    "Tausend Minen seufzen gleichzeitig. Ein paar entschärfen sich vor Kummer selbst. Ihr sammelt sie ein.",
                    2,
                    missiles=5,
                ),
                out(
                    "»Das hat der Letzte auch gesagt.« Eine probiert es trotzdem.",
                    1,
                    hull=-4,
                    missiles=2,
                ),
            ),
            opt(
                "»Ja.«",
                out(
                    "Sie jubeln. Es ist der schönste Tag ihres Lebens und beinahe der letzte von deinem.",
                    1,
                    hull=-6,
                    scrap="high",
                ),
            ),
            opt(
                "Drohnenteile dranbasteln.",
                out(
                    "Die Minen sind ab jetzt euer Problem. Also das Problem von allen anderen.",
                    drone="random",
                ),
                req="parts:1",
            ),
            leave("Sehr, sehr geradeaus fliegen."),
        ),
    ),
    Event(
        "wreck_field",
        "Ein Schiffsfriedhof. Auf dem größten Wrack steht der Name deines Schiffs. Es ist auch dein Schiff. Nur älter.",
        (
            opt(
                "Das eigene Wrack plündern.",
                out(
                    "Du weißt genau, wo du die guten Sachen versteckst.",
                    3,
                    scrap="high",
                    item="random",
                ),
                out(
                    "Auf der Brücke sitzt jemand mit deinem Gesicht und einem Zettel: »Lass es.« Du nimmst den Zettel. Und den Reaktorkern.",
                    1,
                    scrap="huge",
                    hurt=15,
                ),
            ),
            opt(
                "Die Schäden studieren.",
                out(
                    "Einschlag backbord, Sektor 6, Dienstag. Gut zu wissen. Ihr verstärkt die Stelle.",
                    hull=5,
                    xp=("repair", 12),
                ),
            ),
            leave("Nichts anfassen. Zeitreisen gehen nie gut aus."),
        ),
        sectors=(2, 8),
    ),
    Event(
        "parasite",
        "Der Arzt räuspert sich. »Jemand an Bord hat einen Parasiten im Gehirn. Die gute Nachricht: Er ist klüger als "
        "sein Wirt.«",
        (
            opt(
                "Entfernen.",
                out(
                    "Der Parasit überlebt. Der Wirt auch, knapp. Der Parasit wird für Forschungszwecke verkauft und bedankt sich.",
                    2,
                    hurt=35,
                    scrap="high",
                ),
                out(
                    "Er wechselt beim Eingriff in die Lüftung. Man hört ihn jetzt rechnen.",
                    1,
                    damage=("oxygen", 1),
                    xp=("shields", 12),
                ),
            ),
            opt(
                "Beide behalten.",
                out(
                    "Das Duo arbeitet hervorragend. Nur beim Essen gibt es Streit.",
                    3,
                    xp=("engines", 22),
                ),
                out("Der Parasit kündigt und nimmt den Körper mit.", 1, lose_crew=1, scrap="med"),
            ),
            opt(
                "Die Krankenstation machen lassen.",
                out(
                    "Sauber getrennt. Der Parasit bekommt eine eigene Koje und arbeitet als Buchhalter.",
                    scrap="high",
                    heal=20,
                ),
                req="system:medbay:2",
            ),
        ),
    ),
    Event(
        "gambling_station",
        "Station »Letzte Chance«: ein Casino am Rand eines Schwarzen Lochs. Wer zu lange spielt, gewinnt ewig. Von außen "
        "betrachtet.",
        (
            opt(
                "20 Schrott setzen.",
                out(
                    "Rot gewinnt! Hier gewinnt immer Rot, das ist die Rotverschiebung.",
                    2,
                    scrap="high",
                ),
                out(
                    "Alles weg. Der Croupier ist seit 80 Jahren mitten im Satz »Tut mir l«.",
                    2,
                    scrap=-20,
                ),
                req="scrap:20",
            ),
            opt(
                "Zeit setzen.",
                out(
                    "Du verlierst einen Tag und die Flotte gewinnt ihn. Der Trostpreis ist immerhin geladen.",
                    1,
                    fleet=1,
                    weapon="random",
                ),
                out(
                    "Du gewinnst einen Tag. Er liegt gestern, aber die Flotte steht dadurch weiter hinten.",
                    1,
                    fleet=-1,
                ),
            ),
            leave("Hier gewinnt am Ende immer das Loch."),
        ),
    ),
    Event(
        "last_human_museum",
        "Das »Museum der ausgestorbenen Arten«. Vitrine 1: Dodo. Vitrine 2: Mensch, mit Beschriftung »ab nächstem Quartal«.",
        (
            opt(
                "Modell stehen.",
                out(
                    "Die Bezahlung ist gut, die Pose auch. Der Kurator fragt, ob du zur Eröffnung schon tot sein könntest.",
                    2,
                    scrap="high",
                ),
                out("Der Präparator war schneller als der Vertrag.", 1, hurt=40, scrap="high"),
            ),
            opt(
                "Vitrine 7 einpacken: »Primitive Waffen«.",
                out("Primitiv, aber geladen.", 2, weapon="random"),
                out(
                    "Der Nachtwächter ist auch ein Exponat. Ein sehr gut erhaltenes.",
                    1,
                    fight="auto",
                ),
            ),
            leave("Eintritt frei, Austritt verhandelbar. Lieber weiter."),
        ),
    ),
    Event(
        "clone_vat",
        "Ein Klonlabor mit Schlussverkauf: »Nur heute: Du, zum halben Preis! Ohne Erinnerungen, ohne Schulden.«",
        (
            opt(
                "Einen Klon kaufen (35 Schrott).",
                out(
                    "Er sieht aus wie alle anderen aus der Charge. Beim Appell gibt es ab jetzt Verwechslungen.",
                    3,
                    scrap=-35,
                    crew="human",
                ),
                out(
                    "Der Klon hält sich für das Original. Ihr stimmt ab. Er gewinnt und nimmt eine Rettungskapsel.",
                    1,
                    scrap=-35,
                    fuel=2,
                ),
                req="scrap:35",
            ),
            opt(
                "Die Fehlversuche ansehen.",
                out(
                    "Einer winkt. Einer rechnet. Einer schenkt dir seinen Werkzeugkasten, weil er keine Hände hat.",
                    1,
                    parts=3,
                ),
            ),
            leave("Einer von dir reicht."),
        ),
    ),
    Event(
        "ore_choir",
        "Asteroiden singen. Physikalisch ist das unmöglich, musikalisch auch. Der Text handelt eindeutig von euch.",
        (
            opt(
                "Zuhören.",
                out(
                    "Strophe drei enthält Koordinaten. Strophe vier euer Todesdatum. Ihr schaltet nach drei ab.",
                    2,
                    reveal=True,
                    scrap="low",
                ),
                out(
                    "Strophe vier war sehr eingängig. Alle summen sie. Niemand sagt, warum er weint.",
                    1,
                    hurt=15,
                    xp=("shields", 16),
                ),
            ),
            opt(
                "Die Solisten abbauen.",
                out(
                    "Reines Titan. Der Rest des Chors verstummt und merkt sich dein Kennzeichen.",
                    2,
                    scrap="high",
                ),
                out("Der Bass wehrt sich.", 1, hull=-4, scrap="med"),
            ),
            leave("Ohren zu und durch."),
        ),
    ),
    Event(
        "prison_barge",
        "Ein Gefängnisfrachter ohne Wärter. Die Insassen haben ihn übernommen und stellen fest, dass ihnen draußen "
        "niemand mehr das Essen bringt.",
        (
            opt(
                "Jemanden anheuern.",
                out(
                    "»Weswegen saßt du?« »Mord.« »An wem?« »Am letzten Kapitän.« Sympathisch. Und günstig.",
                    2,
                    crew="random",
                ),
                out("Der Bewerber bringt seine Bande gleich mit.", 1, boarders=("human", 2)),
            ),
            opt(
                "Vorräte tauschen.",
                out(
                    "Zwei Brennzellen gegen alles, was in der Asservatenkammer liegt.",
                    fuel=-2,
                    item="random",
                    scrap="low",
                ),
                req="fuel:2",
            ),
            leave("Sie winken. Einer mit einer fremden Hand."),
        ),
        weight=1.2,
    ),
    Event(
        "star_dying",
        "Dieser Stern stirbt in etwa neun Minuten. Um ihn herum parken Ausflugsschiffe mit Decken und Schnittchen. Der "
        "Moderator zählt schon herunter.",
        (
            opt(
                "Bleiben und Energie ernten.",
                out(
                    "Die Schockwelle füllt eure Zellen und nimmt drei Ausflugsschiffe mit. Der Moderator hatte recht: unvergesslich.",
                    2,
                    fuel=6,
                ),
                out("Acht Minuten. Es waren acht.", 1, hull=-5, fire=2, fuel=5),
            ),
            opt(
                "Die Touristen warnen.",
                out("Sie halten dich für einen Teil der Show und werfen Trinkgeld.", scrap="med"),
            ),
            leave("Schnittchen nehmen und springen."),
        ),
    ),
    Event(
        "body_swap",
        "Eine Raumanomalie faltet dein Schiff einmal zusammen und wieder auf. Alle zählen ihre Finger. Die Summe stimmt. "
        "Die Verteilung nicht.",
        (
            opt(
                "Noch mal durchfliegen.",
                out(
                    "Jetzt stimmt fast alles. Jemand hat zwei linke Hände, war aber vorher auch schon so.",
                    2,
                    heal=40,
                ),
                out(
                    "Ein Raum ist jetzt innen größer als außen. Im neuen Teil lagen Sachen.",
                    1,
                    item="random",
                ),
                out("Das Schiff ist jetzt kurz innen außen.", 1, breach=2),
            ),
            opt(
                "Es dabei belassen.",
                out("Mit elf Fingern repariert es sich schneller.", xp=("repair", 18)),
            ),
        ),
    ),
    Event(
        "debt_collector",
        "»Ihr Urgroßvater hat einen Planeten auf Raten gekauft«, sagt ein Inkassoschiff. »Der Planet ist explodiert. Die "
        "Raten nicht.«",
        (
            opt(
                "30 Schrott zahlen.",
                out(
                    "»Danke. Nächste Rate in 400 Jahren.« Er überlässt dir die Besitzurkunde und ein paar Trümmer.",
                    scrap=-30,
                    augment="random",
                ),
                req="scrap:30",
            ),
            opt(
                "Den Tod vortäuschen.",
                out(
                    "Ihr liegt eine Stunde lang still. Er kondoliert, legt einen Kranz ab und streicht die Schulden.",
                    2,
                    fuel=2,
                ),
                out("»Tote zahlen doppelt.«", 1, fight="pirate"),
            ),
            opt(
                "Einspruch durch den Paragrafianer.",
                out("Nach elf Minuten Fachchinesisch schuldet er dir Geld.", scrap="high"),
                req="crew:clerk",
            ),
        ),
    ),
    Event(
        "drone_nursery",
        "In einer verlassenen Fabrik baut eine Mutterdrohne kleine Drohnen, liest ihnen Bedienungsanleitungen vor und "
        "schickt sie in einen Krieg, der seit 200 Jahren vorbei ist.",
        (
            opt(
                "Eine adoptieren.",
                out(
                    "Sie piepst, sie strahlt, sie hat schon drei Ziele markiert. So niedlich.",
                    2,
                    drone="random",
                ),
                out("Mutter ist dagegen.", 1, fight="auto"),
            ),
            opt(
                "Ihr sagen, dass der Krieg vorbei ist.",
                out(
                    "Langes Schweigen. »Wer hat gewonnen?« Niemand. Sie schaltet das Band ab und schenkt dir die Reste.",
                    parts=4,
                    scrap="low",
                ),
            ),
            leave("Sie rufen dir »Feind oder Freund?« nach. Du antwortest nicht."),
        ),
    ),
    Event(
        "space_whale",
        "Ein Sternenwal zieht vorbei, uralt, majestätisch, mit einer abgebrochenen Harpune im Rücken. An der Harpune hängt "
        "noch das Schiff.",
        (
            opt(
                "Das Schiff bergen.",
                out(
                    "Die Mannschaft ist seit Langem fertig mit allem. Der Laderaum ist voll.",
                    2,
                    scrap="high",
                    missiles=2,
                ),
                out(
                    "Der Wal kratzt sich. Du bist ungefähr da, wo es juckt.",
                    1,
                    hull=-5,
                    scrap="med",
                ),
            ),
            opt(
                "Die Harpune herausziehen.",
                out(
                    "Der Wal singt einen Ton, der Metall heilt. Oder ihr habt alle gleichzeitig halluziniert. Die Hülle ist jedenfalls dicht.",
                    hull=9,
                    fleet=1,
                ),
            ),
            leave("Ihm Platz machen. Er hat Vorfahrt."),
        ),
    ),
    Event(
        "oxygen_tax",
        "Eine Zollstation berechnet Atemluft pro Person und Zug. »Seufzen kostet extra.«",
        (
            opt(
                "Zahlen (18 Schrott).",
                out(
                    "Gegen Quittung. Dafür gibt es eine Flasche Bergluft vom letzten Planeten mit Bergen.",
                    scrap=-18,
                    heal=50,
                ),
                req="scrap:18",
            ),
            opt(
                "Alle halten die Luft an.",
                out(
                    "Ihr schafft es. Knapp. Der Zöllner ist beeindruckt und blau, weil er mitgemacht hat.",
                    2,
                    hurt=20,
                    scrap="low",
                ),
                out("Jemand atmet. Das war dann wohl Steuerhinterziehung.", 1, fight="zob"),
            ),
            opt(
                "Auf den Leerling zeigen.",
                out(
                    "»Der atmet nicht, er NIMMT.« Der Zöllner sieht in das leere Visier und winkt euch hastig durch. Samt Tageskasse.",
                    scrap="high",
                ),
                req="crew:vacuum",
            ),
        ),
    ),
    Event(
        "time_refugee",
        "Ein Zeitflüchtling klopft an die Schleuse. Er kommt aus einer Zukunft, in der du gewonnen hast. Er ist deswegen "
        "auf der Flucht.",
        (
            opt(
                "Hereinlassen.",
                out(
                    "Er bleibt, sieht dich manchmal seltsam an und ist erstaunlich gut an den Geschützen.",
                    2,
                    crew="random:m",
                    xp=("weapons", 8),
                ),
                out(
                    "Seine Verfolger kommen auch aus der Zukunft. Sie tragen deine Uniform.",
                    1,
                    fight="any",
                ),
            ),
            opt(
                "»Was mache ich denn so Schlimmes?«",
                out(
                    "Er erzählt es dir. Du nimmst dir vor, es anders zu machen. Und schreibst dir trotzdem alles auf.",
                    upgrade="random",
                    hurt=20,
                ),
            ),
            leave("Nicht aufmachen. Zukunft ist ein Problem von morgen."),
        ),
        sectors=(4, 8),
    ),
    Event(
        "scrap_monks",
        "Schrottmönche verehren einen Reaktor, der kurz vor der Kernschmelze steht. »Er wird uns erlösen.« Der Reaktor "
        "tickt zustimmend.",
        (
            opt(
                "Den Reaktor reparieren.",
                out(
                    "Die Mönche sind untröstlich, weil sie jetzt weiterleben müssen. Du bekommst den Opferstock.",
                    2,
                    scrap="high",
                ),
                out(
                    "Sie halten dich für einen Ketzer mit Werkzeug.",
                    1,
                    boarders=("human", 2),
                    scrap="low",
                ),
            ),
            opt(
                "Mitbeten und Brennstoff abzapfen.",
                out("Amen. Drei Zellen voll. Ihr leuchtet nur leicht.", 2, fuel=4, hurt=20),
            ),
            leave("Schnell weg. Erlösung hat einen Radius."),
        ),
    ),
    Event(
        "trade_ghost",
        "Ein Händler ohne Schiff, ohne Anzug, ohne Körper. Nur eine Stimme auf Kanal 9: »Alles muss raus. Ich auch.«",
        (
            opt(
                "40 Schrott ins Leere werfen.",
                out(
                    "Der Schrott verschwindet. Im Frachtraum steht etwas, das vorher nicht dort stand.",
                    3,
                    scrap=-40,
                    item="random",
                    missiles=2,
                ),
                out(
                    "Der Schrott verschwindet. Die Stimme auch. Aus ihrer Sicht ein guter Tag.",
                    1,
                    scrap=-40,
                ),
                req="scrap:40",
            ),
            opt(
                "Fragen, woran er gestorben ist.",
                out(
                    "»Reklamation.« Er flüstert dir zu, welche Läden im Sektor man besser meidet.",
                    reveal=True,
                ),
            ),
            leave("Auf Kanal 10 wechseln."),
        ),
    ),
    Event(
        "engine_noise",
        "Seit drei Sprüngen klopft es im Triebwerk. Dreimal kurz, dreimal lang, dreimal kurz.",
        (
            opt(
                "Aufschrauben.",
                out(
                    "Ein blinder Passagier, gut durchgebraten, aber lebendig. Er möchte jetzt lieber offiziell mitfliegen.",
                    1,
                    crew="random:m",
                ),
                out(
                    "Nur eine lose Platte. Sie konnte zufällig Morse. Das Triebwerk läuft jetzt besser.",
                    2,
                    xp=("engines", 18),
                ),
                out("Es klopft zurück. Dann brennt es.", 1, fire=2, scrap="low"),
            ),
            opt(
                "Zurückklopfen.",
                out(
                    "»WER DA«, morst es. »ICH ZUERST«, morst du. Seitdem ist Ruhe.",
                    1,
                    xp=("engines", 8),
                ),
            ),
        ),
    ),
    Event(
        "planet_sale",
        "Ein Makler preist einen Planeten an: »Ruhige Lage! Nachbarn verstorben! Atmosphäre nach Absprache!«",
        (
            opt(
                "Besichtigen.",
                out(
                    "Die Nachbarn sind sehr verstorben und waren sehr wohlhabend.", 2, scrap="high"
                ),
                out(
                    "»Verstorben« war gelogen. Hungrig sind sie auch.",
                    1,
                    boarders=("crab", 2),
                    scrap="low",
                ),
            ),
            opt(
                "Den Makler nach seinen Schutzgeldzahlungen fragen.",
                out(
                    "Er wird blass und schenkt dir seinen Dienstwagen in Einzelteilen.",
                    1,
                    parts=2,
                    scrap="low",
                ),
            ),
            leave("Der Mietspiegel ist eine Frechheit."),
        ),
    ),
    Event(
        "lab_rat",
        "Ein Forschungsschiff sucht Freiwillige. »Das Experiment ist absolut sicher. Für uns. Wir stehen hinter einer "
        "Scheibe.«",
        (
            opt(
                "Jemanden freiwillig melden.",
                out(
                    "Er kommt zurück und kann jetzt durch Wände sehen. Leider nur durch die vom Bad. Und durch Panzerplatten.",
                    2,
                    xp=("weapons", 20),
                    hurt=20,
                ),
                out(
                    "Er kommt nicht zurück. Etwas anderes kommt zurück und kennt seinen Namen. Ihr behaltet die Aufwandsentschädigung.",
                    1,
                    lose_crew=1,
                    crew="slime",
                    scrap="high",
                ),
                out(
                    "Die Scheibe hat gehalten. Der Rest des Schiffs nicht. Ihr bergt die Forschung.",
                    1,
                    augment="random",
                ),
            ),
            leave("Die Scheibe hat Kratzer. Von innen."),
        ),
        weight=1.2,
    ),
    Event(
        "void_whisper",
        "Die Leere flüstert. Alle hören es. Sie sagt jedem seinen Namen und eine Uhrzeit.",
        (
            opt(
                "Nach der eigenen Uhrzeit fragen.",
                out(
                    "Sie lügt. Hoffentlich. Ihr schraubt trotzdem die ganze Nacht an der Hülle.",
                    2,
                    hull=6,
                ),
                out("»Jetzt«, sagt die Leere. Etwas trifft euch.", 1, hull=-4, scrap="high"),
            ),
            opt(
                "Dem Leerling das Gespräch überlassen.",
                out(
                    "»Meine Tante«, sagt er. »Sie redet viel.« Sie steckt euch etwas zu.",
                    augment="random",
                ),
                req="crew:vacuum",
            ),
            leave("Die Funkanlage lauter drehen."),
        ),
        sectors=(3, 8),
    ),
    # ----------------------------------------------------------------- distress
    Event(
        "escape_pod",
        "Eine Rettungskapsel. Jemand winkt durchs Fenster. Die Kapsel ist laut Aufdruck vor 90 Jahren gestartet, mit "
        "Luft für drei Tage.",
        (
            opt(
                "Öffnen.",
                out(
                    "»Man gewöhnt sich daran«, sagt {er|sie} und fragt nach Arbeit.",
                    3,
                    crew="random",
                ),
                out("Das war kein Winken. Das war Anlauf.", 1, boarders=("slime", 1), scrap="low"),
                out("Die Gestalt zerfällt höflich zu Staub. Ihr Gepäck nicht.", 2, scrap="med"),
            ),
            opt(
                "Die Gedanken darin abtasten.",
                out(
                    "»Friedlich, hungrig, spielt gern Karten mit sich selbst«, meldet dein Glibberaner. {Er|Sie} passt hierher.",
                    crew="random",
                    scrap="low",
                ),
                req="crew:slime",
            ),
            leave("Die Hand winkt weiter. Sie hat Zeit."),
        ),
        kind="distress",
    ),
    Event(
        "burning_freighter",
        "Ein Frachter brennt. Der Kapitän funkt ruhig: »Kein Grund zur Sorge. Wir sind nur noch zu dritt, da reicht die "
        "Luft länger.«",
        (
            opt(
                "Löschen helfen.",
                out(
                    "Zwei gerettet, der Dritte war schon Asche. Er bekommt den Ehrenplatz auf dem Kaminsims, ihr die Fracht.",
                    2,
                    scrap="high",
                ),
                out("Das Feuer springt über. Es mag euch.", 1, fire=3, scrap="high"),
            ),
            opt(
                "Den Leerling hinüberschicken.",
                out(
                    "Er atmet einmal ein. Das Feuer ist aus. Die drei halten zum Glück gerade die Luft an.",
                    scrap="high",
                    missiles=2,
                ),
                req="crew:vacuum",
            ),
            leave("Die Heizkosten sparen und weiter."),
        ),
        kind="distress",
    ),
    Event(
        "plague_colony",
        "Eine Kolonie meldet eine Seuche. Die Infizierten sind freundlich, fleißig und singen im Chor. Die Gesunden bitten "
        "um Evakuierung.",
        (
            opt(
                "Die Gesunden holen.",
                out(
                    "Ihr rettet elf Leute und zählt zwölf. Jemand bleibt freiwillig an Bord und summt.",
                    2,
                    crew="random",
                    scrap="low",
                ),
                out("Es summt jetzt in der Lüftung.", 1, boarders=("slime", 2), scrap="med"),
            ),
            opt(
                "Medizin herstellen.",
                out(
                    "Geheilt! Die Kolonie ist wieder unfreundlich, faul und dankbar.", scrap="huge"
                ),
                req="system:medbay:2",
            ),
            leave("»Komm doch rein«, singen sie dir nach. Es klingt hübsch."),
        ),
        kind="distress",
    ),
    Event(
        "fuel_beggar",
        "Ein Schiff ohne Treibstoff treibt auf eine Sonne zu. Voraussichtlicher Aufprall: Donnerstag. Die Crew fragt nach "
        "zwei Brennzellen oder einem guten Buch.",
        (
            opt(
                "Zwei Brennzellen abgeben.",
                out(
                    "Der Kapitän schenkt dir, was er nicht mehr zu brauchen glaubte.",
                    2,
                    fuel=-2,
                    item="random",
                ),
                out("Sie zahlen dreifach. Der nahe Tod macht großzügig.", 2, fuel=-2, scrap="high"),
                req="fuel:2",
            ),
            opt(
                "Ein Buch hinüberschicken.",
                out(
                    "Es heißt »Überleben in Sonnennähe«. Der Schluss ist offen. Sie bedanken sich mit Kleinkram.",
                    scrap="low",
                ),
            ),
            leave("Donnerstag passt dir auch nicht."),
        ),
        kind="distress",
    ),
    Event(
        "mad_station",
        "Eine Forschungsstation funkt: »Hier ist alles in Ordnung.« Alle zwei Sekunden. Seit sieben Jahren.",
        (
            opt(
                "Nachsehen.",
                out(
                    "Es ist alles in Ordnung. Alphabetisch. Auch die Forscher. Ihr nehmt die Buchstaben S bis W mit.",
                    2,
                    scrap="high",
                    weapon="random",
                ),
                out(
                    "Die Station ist jetzt auch mit euch in Ordnung.",
                    1,
                    damage=("weapons", 1),
                    boarders=("clerk", 1),
                    scrap="med",
                ),
            ),
            opt(
                "Die Station hacken.",
                out(
                    "Ihre KI wollte nur jemanden zum Reden. Ihr stellt sie auf Musik um und ladet die Daten herunter.",
                    upgrade="random",
                ),
                req="system:hacking",
            ),
            leave("»Hier auch«, funkst du zurück."),
        ),
        kind="distress",
    ),
    Event(
        "mutiny",
        "»Hilfe, meine Crew meutert!«, ruft ein Kapitän. »Hilfe, unser Kapitän ist seit einer Woche tot und gibt noch "
        "Befehle!«, ruft seine Crew.",
        (
            opt(
                "Dem Kapitän helfen.",
                out("Er ist wirklich tot. Er zahlt aber pünktlich.", 2, scrap="high"),
                out("Die Crew nimmt das persönlich.", 1, fight="any"),
            ),
            opt(
                "Der Crew helfen.",
                out(
                    "Ihr bestattet ihn. Er widerspricht bis zur Schleuse. Jemand aus der Crew wechselt zu dir, weil du lebst.",
                    2,
                    crew="random",
                ),
                out(
                    "Er gibt noch einen letzten Befehl. Der Computer führt ihn aus.",
                    1,
                    hull=-4,
                    scrap="high",
                ),
            ),
            leave("Interne Angelegenheit."),
        ),
        kind="distress",
    ),
    Event(
        "orphan_ship",
        "Ein Kinderschiff ohne Erwachsene. Neun Kinder, drei Geschütze, eine funktionierende Diktatur.",
        (
            opt(
                "Verhandeln.",
                out(
                    "Die Präsidentin (7) verlangt einen Nichtangriffspakt und Süßes. Dafür gibt es das dritte Geschütz.",
                    2,
                    weapon="random",
                    fuel=-1,
                ),
                out(
                    "Ihr seid jetzt eine Provinz. Die Steuern sind hoch, der Schutz ist gut.",
                    1,
                    scrap=-10,
                    hull=6,
                ),
            ),
            opt(
                "Zu ihren Eltern bringen.",
                out(
                    "Die Eltern haben sie nicht verloren. Sie sind geflohen. Trotzdem: Belohnung.",
                    scrap="high",
                    fleet=1,
                ),
            ),
            leave("Salutieren und langsam abdrehen."),
        ),
        kind="distress",
    ),
    Event(
        "stuck_airlock",
        "Jemand hängt mit dem Ärmel in einer Außenschleuse fest. Draußen. Seine Luft reicht noch für einen langen Satz oder "
        "zwei kurze.",
        (
            opt(
                "Rausgehen und losschneiden.",
                out(
                    "Gerettet! Ohne Ärmel und ohne Arm, aber der war ohnehin geleast. Er heuert an.",
                    2,
                    crew="human:m",
                ),
                out(
                    "Er wählt den langen Satz. Es war eine Wegbeschreibung zu seinem Versteck.",
                    1,
                    scrap="huge",
                ),
            ),
            opt(
                "Hinüberbeamen.",
                out(
                    "Komplett angekommen, nur seitenverkehrt. Er nimmt es sportlich.",
                    crew="human:m",
                    scrap="low",
                ),
                req="system:teleporter",
            ),
            leave("»Danke für ni«, sagt er."),
        ),
        kind="distress",
    ),
    Event(
        "monster_hold",
        "»Wir transportieren ein Tier«, funkt ein Zoofrachter. »Also, inzwischen transportiert das Tier uns.«",
        (
            opt(
                "Das Tier jagen.",
                out(
                    "Nach zwei Stunden im Dunkeln habt ihr es. Oder es hatte euch und war satt. Der Zoo zahlt.",
                    2,
                    scrap="huge",
                    hurt=30,
                ),
                out("Es war nur das Jungtier.", 1, boarders=("crab", 2), scrap="high"),
            ),
            opt(
                "Den Krabblonier vorschicken.",
                out(
                    "Sie klackern sich lange an. Dann essen sie gemeinsam den Zoodirektor. Rechtlich eine Grauzone.",
                    scrap="huge",
                ),
                req="crew:crab",
            ),
            leave("Gute Reise wünschen. Dem Tier."),
        ),
        kind="distress",
    ),
    Event(
        "looping_ship",
        "Ein Schiff steckt in einer Zeitschleife. Alle vier Minuten explodiert es. Der Pilot winkt inzwischen nur noch müde.",
        (
            opt(
                "In den vier Minuten helfen.",
                out(
                    "Beim dritten Anlauf klappt es. Der Pilot weiß nicht mehr, wie Minute fünf geht, und weint.",
                    2,
                    scrap="high",
                    xp=("repair", 14),
                ),
                out("Ihr explodiert ein bisschen mit. Nur einmal.", 1, hull=-5, scrap="high"),
            ),
            opt(
                "Alle vier Minuten den Frachtraum plündern.",
                out(
                    "Er füllt sich ja immer wieder. Nach der sechsten Runde wird der Blick des Piloten unangenehm.",
                    scrap="huge",
                    fleet=1,
                ),
            ),
            leave("Einmal zusehen und weiter. Hübsche Farben."),
        ),
        kind="distress",
        weight=1.2,
    ),
    Event(
        "hostage_freighter",
        "Piraten haben einen Frachter gekapert und verlesen die Forderungen: »Geld, ein Fluchtschiff und dass uns jemand "
        "zuhört.«",
        (
            opt(
                "Eingreifen!",
                out(
                    "Zuhören kannst du auch mit geladenen Waffen.",
                    fight="pirate",
                    win=out(
                        "Der Frachterkapitän küsst dein Schiff. Seine Lippen frieren fest. Er bezahlt für das Losschneiden.",
                        scrap="high",
                        item="random",
                    ),
                ),
            ),
            opt(
                "25 Schrott Lösegeld.",
                out(
                    "Sie nehmen das Geld und zwei Geiseln. Der Rest dankt dir überschwänglich.",
                    2,
                    scrap=-25,
                    fuel=5,
                ),
                out("»So einfach?« Sie erhöhen den Preis.", 1, fight="pirate"),
                req="scrap:25",
            ),
            leave("Zuhören. Nach zwei Stunden ist allen geholfen außer den Geiseln."),
        ),
        kind="distress",
    ),
    Event(
        "ghost_ship",
        "Ein Geisterschiff. Die Lichter brennen, der Funk läuft, auf dem Tisch dampft Suppe. Laut Logbuch ist die Crew "
        "»nur kurz Luft schnappen«. Draußen.",
        (
            opt(
                "Durchsuchen.",
                out(
                    "Ihr findet Schmuck, Munition und zwölf leere Raumanzüge, die euch nachsehen.",
                    2,
                    scrap="high",
                    missiles=3,
                ),
                out(
                    "Einer der Anzüge ist nicht leer. Er war es nur leid, allein zu sein.",
                    1,
                    crew="vacuum:m",
                ),
                out(
                    "Einer der Anzüge ist leer und schließt trotzdem die Tür hinter euch.",
                    1,
                    boarders=("vacuum", 2),
                    scrap="med",
                ),
            ),
            opt(
                "Es versenken.",
                out("Es bedankt sich über Funk.", missiles=-1, scrap="low"),
                req="missiles:1",
            ),
            leave("Die Suppe nicht anrühren."),
        ),
        kind="distress",
    ),
    Event(
        "war_veteran",
        "Ein alter Panzerkreuzer funkt SOS. An Bord lebt noch genau einer, und der hält die Stellung. Gegen wen, weiß er "
        "nicht mehr. »Losungswort!«",
        (
            opt(
                "Raten.",
                out(
                    "»›Bitte nicht schießen‹ ist korrekt.« Er übergibt dir offiziell die Munitionskammer und schläft ein. Für immer, wie ihr später merkt.",
                    2,
                    missiles=6,
                ),
                out("»›Hallo?‹ ist falsch.« Er zielt noch sehr gut.", 1, hull=-5, missiles=3),
            ),
            opt(
                "Ihm sagen, dass er abgelöst wird.",
                out(
                    "Er salutiert, setzt sich und lächelt. Dann zeigt er euch, wie man früher gezielt hat.",
                    xp=("weapons", 24),
                ),
            ),
            leave("Die Stellung hält auch ohne dich."),
        ),
        kind="distress",
    ),
    # -------------------------------------------------------------------- empty
    Event(
        "empty_1",
        "Hier ist nichts. Wirklich nichts. Laut Karte war hier letzte Woche noch ein Planet.",
        (leave(),),
        kind="empty",
    ),
    Event(
        "empty_2",
        "Ein Schild im All: »Hier ruht Kolonie 12. Bitte Triebwerke drosseln.«",
        (
            opt(
                "Drosseln.",
                out(
                    "Anstand kostet nichts. Hinter dem Schild liegt eine Brennzelle, als Grabbeigabe. Du leihst sie dir.",
                    fuel=1,
                ),
            ),
            leave(),
        ),
        kind="empty",
    ),
    Event(
        "empty_3",
        "Ein Asteroid mit deinem Namen darauf verfehlt euch um zwei Kilometer. Auf der Rückseite steht: »Bis später.«",
        (leave("Später klingt gut."),),
        kind="empty",
    ),
    Event(
        "empty_4",
        "Ein einzelner Raumhandschuh treibt vorbei. Er zeigt dir den Mittelfinger. Physikalisch ist das Zufall.",
        (
            opt("Einfangen.", out("Im Finger steckt noch ein Ring. Und ein Finger.", scrap=8)),
            leave("Zurückgrüßen."),
        ),
        kind="empty",
    ),
    Event(
        "empty_5",
        "Stille. Die Crew spielt »Wer von uns stirbt zuerst?«. Alle tippen auf dich.",
        (
            opt(
                "Mitspielen.",
                out(
                    "Du tippst auch auf dich. Das Eis ist gebrochen, alle fühlen sich besser.",
                    heal=20,
                ),
            ),
            leave("Dienst nach Vorschrift."),
        ),
        kind="empty",
    ),
    Event(
        "empty_6",
        "Eine Boje sendet seit 300 Jahren: »Gefahr vorüber. Sie können jetzt herauskommen.« Niemand kommt heraus.",
        (
            opt(
                "Nachsehen, woraus.",
                out(
                    "Ein Bunker im Asteroiden, prall gefüllt. Die Vorräte hätten noch ewig gereicht. Die Tür klemmte.",
                    scrap="low",
                    fuel=1,
                ),
            ),
            leave(),
        ),
        kind="empty",
    ),
    Event(
        "empty_7",
        "Weltraum. Unendliche Weiten. Unendlich viele Arten, darin zu ersticken.",
        (leave("Optimistisch weiter."),),
        kind="empty",
    ),
    Event(
        "empty_8",
        "Du empfängst Radiowellen eines ausgestorbenen Volkes. Es ist der Wetterbericht: »Morgen leichte Asteroiden, später "
        "nichts mehr.«",
        (leave("Regenschirm einpacken."),),
        kind="empty",
    ),
    Event(
        "empty_9",
        "Eine alte Sonde misst, ob es hier Leben gibt. Sie scannt euer Schiff und meldet: »Kaum.«",
        (
            opt("Ihr die Batterien klauen.", out("Jetzt gibt es hier noch weniger.", parts=1)),
            leave("Gekränkt weiter."),
        ),
        kind="empty",
    ),
    Event(
        "empty_10",
        "»Sie befinden sich hier«, sagt eine Hinweistafel im Nichts. Darunter, handschriftlich: »Leider.«",
        (
            opt(
                "Die Rückseite ansehen.",
                out("Eine Karte! Mit Blutflecken, aber maßstabsgetreu.", reveal=True),
            ),
            leave(),
        ),
        kind="empty",
    ),
    # ------------------------------------------------------------------- hazards
    Event(
        "asteroid_field",
        "Ein Asteroidenfeld. Früher war es ein Planet mit guter Bahnanbindung. Zwischen den Vororten lauert ein Schiff.",
        (
            opt("Kampf!", out("", fight="any", hazard="asteroids")),
            opt(
                "Zwischen den Trümmern verschwinden.",
                out("Fast ohne Berührung. Fast.", 2, hull=-2),
                out("Der Hauptbahnhof kommt euch entgegen.", 1, fight="any", hazard="asteroids"),
                out("In einem Vorgarten liegt noch ein Tresor.", 1, scrap="low"),
            ),
        ),
        kind="hazard",
    ),
    Event(
        "sun_flare",
        "Du kommst viel zu nah an einer Sonne heraus. Die Hülle glüht, die Crew schwitzt, der Lack wirft Blasen. Ein "
        "feindliches Schiff röstet hier schon länger und ist entsprechend gelaunt.",
        (opt("Kampfstationen! Nichts aus Metall anfassen!", out("", fight="any", hazard="sun")),),
        kind="hazard",
    ),
    Event(
        "pulsar",
        "Ein Pulsar: die Leiche eines Sterns, die noch blinkt. Jeder Blitz brät Elektronik. Ein Leichenfledderer ist schon "
        "da.",
        (opt("Um die Reste kämpfen!", out("", fight="any", hazard="pulsar")),),
        kind="hazard",
    ),
    Event(
        "nebula_fight",
        "Im Nebel sind die Sensoren blind. Dafür hört ihr jemanden atmen. Auf dem offenen Kanal. Sehr nah.",
        (
            opt("Auf gut Glück feuern!", out("", fight="any", hazard="nebula")),
            opt(
                "Selbst nicht mehr atmen.",
                out(
                    "Nach einer Minute hustet jemand. Es war eurer.",
                    2,
                    fight="any",
                    hazard="nebula",
                ),
                out("Das Atmen entfernt sich. Es klingt enttäuscht.", 2),
            ),
        ),
        kind="hazard",
        tags=("nebula",),
    ),
    Event(
        "ion_storm",
        "Ein Ionensturm. Der Reaktor stirbt halb, das Licht ganz. Im Schein der Blitze steht ein Schiff, das beim letzten "
        "Blitz noch weiter weg war.",
        (opt("Mit halber Kraft kämpfen!", out("", fight="any", hazard="ion_storm")),),
        kind="hazard",
        tags=("nebula",),
    ),
    # ---------------------------------------------------------------- recruits
    Event(
        "recruit_bar",
        "Eine Raumhafenbar. An der Tür hängt ein Schild: »Heute Crew im Angebot«. Drinnen sitzen die Überlebenden von "
        "sieben Schiffen und trinken auf das achte.",
        (
            opt(
                "Eine Runde ausgeben und jemanden anheuern (20 Schrott).",
                out(
                    "{Er|Sie} fragt nicht nach dem Sold, nur nach den Rettungskapseln. Ihr lacht beide, aus verschiedenen Gründen.",
                    3,
                    scrap=-20,
                    crew="random",
                ),
                out(
                    "Er war Kanonier auf drei Schiffen. Keines davon hat er selbst versenkt, sagt er.",
                    1,
                    scrap=-20,
                    crew="human:m",
                    xp=("weapons", 15),
                ),
                req="scrap:20",
            ),
            opt(
                "Nur zuhören.",
                out(
                    "Auf den achten Kapitän trinken sie auch. Dafür bekommst du seine Sternenkarte.",
                    reveal=True,
                ),
            ),
            leave("Nüchtern bleiben und weiter."),
        ),
        weight=1.6,
        portrait="human",
    ),
    Event(
        "recruit_wreck",
        "In einem Wrack klopft jemand SOS gegen die Wand. Seit elf Tagen. Inzwischen mit Rhythmus.",
        (
            opt(
                "Aufschneiden.",
                out(
                    "»Endlich! Ich hätte sonst mit der zweiten Strophe angefangen.« Ein neues Besatzungsmitglied, halb verhungert und ganz dankbar.",
                    3,
                    crew="random",
                ),
                out(
                    "Es klopft ein loses Rohr. Daneben sitzt jemand und hat ihm zugehört. Du nimmst sein Werkzeug mit.",
                    1,
                    scrap="med",
                    parts=1,
                ),
            ),
            opt(
                "Zurückklopfen.",
                out(
                    "Ihr verständigt euch auf einen Preis. Durch das Loch in der Wand kommt Schrott, dann ein Arm, dann der Rest.",
                    crew="random",
                    scrap="low",
                    hurt=10,
                ),
            ),
            leave("Im Takt weiterfliegen."),
        ),
        kind="distress",
        weight=1.6,
    ),
    Event(
        "recruit_deserters",
        "Ein Rekrutierungsbüro der Randwelten, eingerichtet in einem Sargschiff. »Freiwillige?« Es melden sich zwei. Einer "
        "davon atmet.",
        (
            opt(
                "Den, der atmet.",
                out(
                    "Er unterschreibt, ohne zu lesen. Das spricht für ihn oder gegen den Vertrag.",
                    crew="human:m",
                ),
            ),
            opt(
                "Den anderen.",
                out(
                    "»Gute Wahl. Isst nichts, beschwert sich nie.« In seinen Taschen ist der Sold von vier Jahren.",
                    scrap="high",
                ),
            ),
            leave("Keinen von beiden."),
        ),
        weight=1.4,
        portrait="human",
    ),
    Event(
        "recruit_auction",
        "Die Paragrafianer versteigern die Besatzung eines gepfändeten Schiffs. Los 4 winkt dir zu. Los 5 schüttelt den Kopf.",
        (
            opt(
                "Für Los 4 bieten (25 Schrott).",
                out(
                    "Zuschlag! Los 4 zerreißt die Quittung, isst sie und gehört ab jetzt sich selbst. Aber gern auf deinem Schiff.",
                    scrap=-25,
                    crew="random",
                ),
                req="scrap:25",
            ),
            opt(
                "Für beide bieten (45 Schrott).",
                out(
                    "Los 5 hatte nur Angst, allein übrig zu bleiben. Du bekommst dazu noch seinen Werkzeugkasten.",
                    scrap=-45,
                    crew="random",
                    parts=3,
                    item="random",
                ),
                req="scrap:45",
            ),
            leave("Nicht blinzeln. Blinzeln gilt als Gebot."),
        ),
        tags=("civil", "clerk", "zob"),
        weight=1.4,
        portrait="clerk",
    ),
    Event(
        "slaver_market",
        "Ein Sklavenhändler gleitet längsseits. Seine Fracht atmet. »Kaufen, verkaufen, ich urteile nicht«, sagt er. "
        "»Das überlasse ich dem, was nach dem Tod kommt. Bisher kam nichts.«",
        (
            opt("Jemanden freikaufen.", out("", slaver="buy")),
            opt("Jemanden aus der Besatzung verkaufen.", out("", slaver="sell")),
            opt(
                "Angreifen und die Zellen öffnen.",
                out(
                    "»Die Ware schießt zurück?«, fragt der Händler. Nein. Du.",
                    fight="slaver",
                    win=out(
                        "Der Händler hat jetzt selbst keine Papiere mehr und keinen Puls. Ihr brecht die Zellen auf.",
                        scrap="med",
                        liberate=True,
                    ),
                ),
            ),
            leave("Wegfliegen und dabei nicht in die Fenster sehen."),
        ),
        sectors=(2, 7),
        weight=1.2,
        portrait="crab",
        title="Sklavenhändler",
    ),
    Event(
        "slaver_convoy",
        "Ein Notruf, geklopft statt gesprochen: Er kommt aus dem Laderaum eines Sklavenschiffs. Der Kapitän entschuldigt "
        "sich für den Lärm. »Die Ware ist heute unruhig. Interesse?«",
        (
            opt(
                "Angreifen und die Zellen öffnen.",
                out(
                    "»Die Ware schießt zurück?«, fragt der Händler. Nein. Du.",
                    fight="slaver",
                    win=out(
                        "Der Händler hat jetzt selbst keine Papiere mehr und keinen Puls. Ihr brecht die Zellen auf.",
                        scrap="med",
                        liberate=True,
                    ),
                ),
            ),
            opt("Mit dem Kapitän verhandeln.", out("", slaver="buy")),
            opt("Auch etwas zu verkaufen haben.", out("", slaver="sell")),
            leave(
                "Den Funk leiser drehen.",
                "Das Klopfen hört nach einer Weile auf. Das ist das Schlimmste daran.",
            ),
        ),
        kind="distress",
        sectors=(2, 7),
        weight=0.9,
        portrait="human",
        title="Klopfzeichen",
    ),
    Event(
        "recruit_cryo",
        "Eine Kühlkapsel treibt vorbei. Auf dem Etikett steht: »Experte. Nur im Notfall auftauen. Fachgebiet: siehe "
        "Rückseite.« Die Rückseite fehlt.",
        (
            opt(
                "Auftauen.",
                out(
                    "Fachgebiet: Triebwerke. Die Freude ist groß, bei ihm etwas weniger. Er hat 200 Jahre und alle Bekannten verpasst.",
                    2,
                    crew="human:m",
                    xp=("engines", 15),
                ),
                out("Fachgebiet: Nahkampf. Das merkt ihr beim Wecken.", 1, crew="crab", hurt=20),
                out(
                    "Fachgebiet: Kühlkapseln. Immerhin baut er sie sehr fachkundig auseinander.",
                    1,
                    scrap="high",
                ),
            ),
            opt(
                "Als Ersatzteil verkaufen.",
                out(
                    "Der Käufer fragt, ob der Inhalt frisch ist. Du nimmst das Geld und denkst lieber nicht nach.",
                    scrap="high",
                ),
            ),
            leave("Schlafen lassen. Es wird da draußen nicht besser."),
        ),
        kind="distress",
        weight=1.4,
    ),
]
