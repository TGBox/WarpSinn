"""Events that can happen in most sectors."""

from __future__ import annotations

from src.core.event_defs import Event, leave, opt, out

EVENTS = [
    # ------------------------------------------------------------------ neutral
    Event(
        "vending",
        "Mitten im Nichts schwebt ein Getränkeautomat. Er blinkt. Er summt. Ein Zettel klebt daran: "
        "»Bitte nicht treten, er merkt sich das.«",
        (
            opt(
                "10 Schrott einwerfen.",
                out(
                    "Es rumpelt. Zwei Dosen Espresso rollen heraus, eiskalt und perfekt.",
                    3,
                    scrap=-10,
                    fuel=3,
                ),
                out(
                    "Der Automat behält dein Geld und zeigt »Vielen Dank für Ihr Vertrauen«.",
                    1,
                    scrap=-10,
                ),
                out(
                    "Statt Espresso fällt ein kompletter Waffenturm heraus. Fach C7, wer hätte das gedacht.",
                    1,
                    scrap=-10,
                    weapon="random",
                ),
                req="scrap:10",
            ),
            opt(
                "Trotzdem treten.",
                out("Er spuckt eine Handvoll Münzen aus und schämt sich.", 2, scrap="low"),
                out("Er merkt es sich. Und tritt zurück.", 2, hull=-3),
                out("Er ruft seine Freunde.", 1, fight="auto"),
            ),
            opt(
                "Von Gerät zu Gerät reden.",
                out(
                    "Dein Toastoid und der Automat unterhalten sich zwanzig Minuten über Netzspannung. Am Ende gibt "
                    "es alles umsonst.",
                    fuel=4,
                    scrap="low",
                ),
                req="crew:toast",
            ),
            leave(),
        ),
    ),
    Event(
        "sock_cloud",
        "Du durchquerst eine Wolke aus einzelnen Socken. Wissenschaftler vermuten seit Langem, dass "
        "Waschmaschinen Wurmlöcher sind. Hier ist der Beweis.",
        (
            opt(
                "Nach passenden Paaren suchen.",
                out("Nach drei Stunden findest du ein Paar. Darin steckt Geld!", 2, scrap="med"),
                out(
                    "Kein einziges Paar. Die Besatzung ist moralisch am Ende, hat aber warme Füße.",
                    2,
                    heal=30,
                ),
                out("In einer Socke sitzt etwas. Es ist hungrig.", 1, boarders=("crab", 2)),
            ),
            leave("Socken sind auch nur Schuhe für drinnen. Weiter."),
        ),
    ),
    Event(
        "survey",
        "Eine freundliche Stimme meldet sich: »Haben Sie zwei Minuten für eine kurze Umfrage zu Ihrer "
        "Zufriedenheit mit dem Universum?«",
        (
            opt(
                "Mitmachen.",
                out(
                    "Zwei Minuten werden zu vier Stunden. Als Dank gibt es einen Gutschein und die ZOB-Flotte hat "
                    "aufgeholt.",
                    2,
                    scrap="high",
                    fleet=1,
                ),
                out(
                    "»Auf einer Skala von eins bis zehn: Wie explodierbar ist Ihr Schiff?« Oh.",
                    1,
                    fight="auto",
                ),
            ),
            opt(
                "»Kein Interesse.«", out("»Vielen Dank, wir probieren es in fünf Minuten erneut.«")
            ),
            opt(
                "Die Umfrage hacken und mit »Banane« füllen.",
                out(
                    "Alle Antworten lauten nun »Banane«. Der Server stürzt ab und überweist dir aus Versehen sein "
                    "Budget.",
                    scrap="high",
                ),
                req="system:hacking",
            ),
        ),
    ),
    Event(
        "ikea",
        "Ein Möbelhaus von der Größe eines Mondes. Die Pfeile auf dem Boden sind aus dem All zu erkennen. "
        "Niemand, der hineinging, kam ohne Teelichter zurück.",
        (
            opt(
                "Hineingehen.",
                out(
                    "Du findest den Ausgang nach nur neun Stunden, mit einem Bausatz für Drohnen und 400 "
                    "Teelichtern.",
                    2,
                    parts=3,
                    fleet=1,
                ),
                out(
                    "Ein Mitglied der Besatzung geht in der Abteilung »Wohnen« verloren und wirkt dort sehr "
                    "glücklich.",
                    1,
                    lose_crew=1,
                    scrap="high",
                ),
                out(
                    "Im Bällebad findest du jemanden, der seit elf Jahren abgeholt werden möchte.",
                    1,
                    crew="random",
                ),
            ),
            opt(
                "Nur schnell Hotdogs.",
                out("Die Besatzung ist satt und glücklich.", heal=60, scrap=-5),
                req="scrap:5",
            ),
            leave("Umdrehen, solange es noch geht."),
        ),
    ),
    Event(
        "time_loop",
        "Du springst zum Leuchtfeuer. Du springst zum Leuchtfeuer. Du springst zum Leuchtfeuer. Hm.",
        (
            opt(
                "Aus- und wieder einschalten.",
                out(
                    "Es funktioniert. Es funktioniert. Es funktioniert. Und du hast alles dreifach bekommen.",
                    2,
                    fuel=3,
                    missiles=3,
                ),
                out("Es funktioniert. Leider auch dreifach der Kratzer an der Hülle.", 1, hull=-3),
            ),
            opt(
                "Einfach abwarten.",
                out("Irgendwann langweilt sich die Zeitschleife und geht.", 1, fleet=1),
                out(
                    "Du triffst dich selbst und gibst dir gute Ratschläge. Und Kleingeld.",
                    1,
                    scrap="med",
                ),
            ),
        ),
    ),
    Event(
        "karaoke",
        "Ein Karaokeschiff blockiert den Weg. »Wer durch will, muss singen!« Die Bordtechnik zeigt "
        "bereits den Text von »Atemlos im Vakuum«.",
        (
            opt(
                "Singen.",
                out("Standing Ovations! Jemand wirft Rosen. Und Schrott.", 2, scrap="med"),
                out(
                    "Du triffst einen Ton, den es noch nicht gab. Ein Fenster platzt.", 1, breach=1
                ),
                out("Der Applaus ist höflich. Man lässt dich durch.", 1),
            ),
            opt(
                "Einen Glibberaner singen lassen.",
                out(
                    "Er singt genau das, was jeder hören will. Buchstäblich. Alle weinen und spenden.",
                    scrap="high",
                ),
                req="crew:slime",
            ),
            opt(
                "Das Mikrofon abschießen.",
                out(
                    "Sie sind Profis. Sie haben ein zweites Mikrofon. Und Kanonen.", fight="pirate"
                ),
            ),
        ),
    ),
    Event(
        "lost_probe",
        "Eine uralte Raumsonde treibt vorbei. An Bord: eine goldene Schallplatte mit Walgesängen, "
        "Mozart und einer Anleitung zum Falten von Spannbettlaken.",
        (
            opt(
                "Die Platte behalten.",
                out("Der Sammlerwert ist enorm.", 2, scrap="med"),
                out("Die Wale singen von einem Versteck. Du findest es!", 1, item="random"),
            ),
            opt(
                "Die Bettlaken-Anleitung studieren.",
                out(
                    "Es funktioniert nicht. Es wird niemals funktionieren. Aber es schweißt die Besatzung "
                    "zusammen.",
                    xp=("repair", 8),
                ),
            ),
            leave("Sie weiterziehen lassen. Gute Reise, kleine Sonde."),
        ),
    ),
    Event(
        "duck",
        "Vor dir schwebt eine Gummiente. Sie ist vier Kilometer groß. Sie sieht dich an.",
        (
            opt(
                "Quietschen lassen.",
                out(
                    "QUIIIIETSCH. Die Schallwelle schüttelt nützliche Dinge aus einem nahen Asteroidenfeld.",
                    2,
                    missiles=4,
                    scrap="low",
                ),
                out("Der Ton lockt etwas an, das Enten mag. Sehr mag.", 1, fight="crab"),
            ),
            opt(
                "Respektvoll nicken.",
                out("Die Ente nickt zurück. Du fühlst dich seltsam gesegnet.", hull=4),
            ),
            opt(
                "Beamen und hineinschauen.",
                out(
                    "Innen ist sie hohl und voller verlorener Badesachen und einer Kiste Espresso.",
                    fuel=4,
                    scrap="med",
                ),
                req="system:teleporter",
            ),
        ),
    ),
    Event(
        "refund",
        "Ein Händler ruft: »Umtausch nur mit Kassenbon!« Er wirkt traumatisiert.",
        (
            opt(
                "Drei Raketen gegen Bargeld tauschen.",
                out("»Ohne Bon? Na gut. Aber sagen Sie es keinem.«", missiles=-3, scrap="med"),
                req="missiles:3",
            ),
            opt(
                "Zwei Drohnenteile eintauschen.",
                out(
                    "Er weint vor Freude. Es waren genau diese Teile.",
                    parts=-2,
                    scrap="med",
                    missiles=2,
                ),
                req="parts:2",
            ),
            opt(
                "Einen Kassenbon fälschen.",
                out(
                    "Paragrafianer-Arbeit, makellos. Er gibt dir sofort alles zurück, was du nie gekauft hast.",
                    scrap="high",
                    fuel=2,
                ),
                req="crew:clerk",
            ),
            leave("Höflich nicken und langsam rückwärts fliegen."),
        ),
    ),
    Event(
        "gym",
        "Ein orbitales Fitnessstudio wirbt: »Erster Monat gratis!« Der Vertrag umfasst 900 Seiten.",
        (
            opt(
                "Unterschreiben.",
                out(
                    "Die Besatzung trainiert hart und kämpft nun besser. Kündigung möglich ab dem Jahr 4096.",
                    2,
                    xp=("combat", 7),
                    scrap=-15,
                ),
                out(
                    "Du liest Seite 611. Jetzt gehört ihnen ein Triebwerk. Zumindest ein bisschen.",
                    1,
                    damage=("engines", 1),
                    xp=("combat", 7),
                ),
                req="scrap:15",
            ),
            opt(
                "Das Kleingedruckte prüfen lassen.",
                out(
                    "Dein Paragrafianer findet einen Formfehler. Nun gehört dir das Studio. Du verkaufst es.",
                    scrap="high",
                ),
                req="crew:clerk",
            ),
            leave("Ab morgen. Ganz sicher ab morgen."),
        ),
    ),
    Event(
        "asteroid_cafe",
        "Auf einem Asteroiden gibt es ein kleines Café. Die Bedienung hat Zeit, der Kaffee ist "
        "heiß und das W-LAN-Passwort lautet »bittefragen«.",
        (
            opt(
                "Espresso kaufen (12 Schrott).",
                out("Vier doppelte zum Mitnehmen. Der Antrieb schnurrt.", scrap=-12, fuel=4),
                req="scrap:12",
            ),
            opt(
                "Kuchen für alle (8 Schrott).",
                out("Rhabarber mit Baiser. Wunden heilen, Tränen fließen.", scrap=-8, heal=100),
                req="scrap:8",
            ),
            opt(
                "Nach Neuigkeiten fragen.",
                out(
                    "Der Stammgast am Tresen kennt den ganzen Sektor und zeichnet dir "
                    "eine Karte auf eine Serviette.",
                    reveal=True,
                ),
            ),
            leave("Nur kurz aufs Klo und weiter."),
        ),
    ),
    Event(
        "motivation",
        "Ein Motivationstrainer funkt dich an: »DU BIST EIN GEWINNER! SAG ES!«",
        (
            opt(
                "»Ich bin ein Gewinner!«",
                out(
                    "Er glaubt es dir. Du glaubst es fast auch. Alle arbeiten beschwingter.",
                    xp=("repair", 6),
                ),
            ),
            opt(
                "»Ich bin müde.«",
                out(
                    "Lange Pause. »Ich auch«, flüstert er. Ihr trinkt schweigend Kakao. Er schenkt dir seine "
                    "Bühnenausrüstung.",
                    scrap="med",
                ),
            ),
            opt(
                "Ihn als Crewmitglied anheuern (30 Schrott).",
                out("»CHAKA!« Er kommt mit eigenem Headset.", scrap=-30, crew="human"),
                req="scrap:30",
            ),
        ),
    ),
    Event(
        "shortcut",
        "Dein Navigationsgerät meldet: »Bitte wenden. Bitte wenden. Bitte wenden. Na schön, dann eben "
        "durch das Wurmloch.«",
        (
            opt(
                "Dem Navi vertrauen.",
                out(
                    "Tatsächlich eine Abkürzung! Die Flotte sucht dich ganz woanders.", 3, fleet=-2
                ),
                out("»Sie haben Ihr Ziel erreicht.« Hast du nicht.", 2, fight="pirate"),
                out("Es war ein sehr enges Wurmloch.", 1, hull=-4, fleet=-2),
            ),
            leave("Die Karte aus Papier entfalten und nie wieder zusammenbekommen."),
        ),
    ),
    Event(
        "choir",
        "Ein Männergesangsverein in Raumanzügen treibt vorbei und singt vierstimmig um Hilfe.",
        (
            opt(
                "Alle retten.",
                out("Sie bedanken sich mit einem Ständchen und der Vereinskasse.", 3, scrap="med"),
                out("Einer bleibt einfach da. Er singt. Den ganzen Tag. Bariton.", 1, crew="human"),
                out(
                    "Es ist eine Falle! Der zweite Tenor zieht ein Entermesser!",
                    1,
                    boarders=("human", 3),
                ),
            ),
            opt(
                "Die zweite Strophe abwarten.",
                out("Sie ist sehr schön. Danach kommt ein Rettungsschiff."),
            ),
        ),
    ),
    Event(
        "old_mech",
        "Eine Werkstatt mit einem Schild: »Heute hier, morgen fort, Garantie auch.«",
        (
            opt(
                "Hülle ausbeulen lassen (15 Schrott).",
                out("Kräftiges Hämmern. Dann noch kräftigeres.", scrap=-15, hull=8),
                req="scrap:15",
            ),
            opt(
                "Ein System aufrüsten lassen (35 Schrott).",
                out(
                    "»Da hab ich gleich noch was anderes gefunden.« Diesmal zu deinem Vorteil.",
                    scrap=-35,
                    upgrade="random",
                ),
                req="scrap:35",
            ),
            opt(
                "Deinen Toastoiden mitschrauben lassen.",
                out(
                    "Gemeinsam bauen sie alles um. Es ist besser, und es röstet jetzt auch.",
                    hull=6,
                    upgrade="random",
                ),
                req="crew:toast",
            ),
            leave(),
        ),
    ),
    Event(
        "mirror",
        "Ein Schiff, das exakt aussieht wie deins, kommt dir entgegen. Es funkt: »Wer seid IHR denn?«",
        (
            opt(
                "Stein, Schere, Papier um die Existenz.",
                out(
                    "Unentschieden. Unentschieden. Unentschieden. Ihr einigt euch darauf, dass beide echt sind, "
                    "und tauscht Vorräte.",
                    2,
                    fuel=2,
                    missiles=2,
                    parts=1,
                ),
                out("Du gewinnst. Es löst sich beleidigt in Schrott auf.", 1, scrap="high"),
            ),
            opt("Angreifen, bevor es dasselbe denkt.", out("Es dachte dasselbe.", fight="auto")),
            leave("Beide gleichzeitig nach links ausweichen. Und nach rechts. Und nach links."),
        ),
    ),
    Event(
        "philosopher",
        "Ein Einsiedler auf einem winzigen Mond fragt: »Wenn ein Schiff im Vakuum explodiert und "
        "niemand hört es, hat es dann ein Geräusch gemacht?«",
        (
            opt("»Ja.«", out("»Falsch.« Er wirft dir trotzdem eine Kiste zu.", missiles=2)),
            opt("»Nein.«", out("»Falsch.« Er wirft dir trotzdem eine Kiste zu.", fuel=2)),
            opt(
                "»Kommt auf den Soundeffekt an.«",
                out(
                    "Er starrt dich an. Tränen. »Endlich.« Er übergibt dir sein Lebenswerk.",
                    item="random",
                ),
                req="crew:lumen",
            ),
            opt("Wortlos eine Lampe reinhalten.", out("»Schön hell«, murmelt er.", scrap="low")),
        ),
    ),
    Event(
        "lottery",
        "»HERZLICHEN GLÜCKWUNSCH! Sie sind der 1.000.000.000. Besucher dieses Asteroiden!«",
        (
            opt(
                "Auf das blinkende Banner klicken.",
                out("Du hast wirklich gewonnen. Das gab es noch nie.", 1, scrap="high"),
                out(
                    "Du hast jetzt siebzehn neue Werkzeugleisten im Cockpit.",
                    2,
                    damage=("pilot", 1),
                ),
                out("Ein Prinz meldet sich. Er braucht nur kurz dein Konto.", 1, scrap=-20),
            ),
            opt(
                "Erst den Virenscanner laufen lassen.",
                out(
                    "Er findet 4.812 Bedrohungen und eine brauchbare Drohne.", parts=2, scrap="low"
                ),
                req="system:sensors:2",
            ),
            leave("Das Fenster schließen. Das andere auch. Das auch."),
        ),
    ),
    # ------------------------------------------------------------------ distress
    Event(
        "cat_tree",
        "Notruf! Eine Katze sitzt auf einem Funkmast und kommt nicht mehr herunter. Der Funkmast steht "
        "auf einem brennenden Kometen.",
        (
            opt(
                "Die Katze retten.",
                out(
                    "Gerettet! Sie kratzt alle und legt dir eine tote Raumratte aufs Pult. Darin: ein Edelstein.",
                    3,
                    scrap="med",
                ),
                out(
                    "Die Katze ist gerettet. Der Komet leider auch, und zwar in deinem Triebwerk.",
                    1,
                    fire=2,
                    scrap="med",
                ),
            ),
            opt(
                "Einen feuerfesten Knödel schicken.",
                out(
                    "Er rollt durch die Flammen, nimmt die Katze auf den Bauch und ist seither unzertrennlich von "
                    "ihr. Der Besitzer zahlt fürstlich.",
                    scrap="high",
                ),
                req="crew:dumpling",
            ),
            leave("Katzen landen immer auf den Füßen."),
        ),
        kind="distress",
    ),
    Event(
        "stuck_lift",
        "Aus einer Raumstation kommt ein Funkspruch: »Wir stecken seit sechs Jahren im Aufzug. "
        "Die Musik ist das Schlimmste.«",
        (
            opt(
                "Die Tür aufstemmen.",
                out(
                    "Sie fallen euch um den Hals und summen dabei unablässig »Girl from Ipanema«.",
                    2,
                    scrap="med",
                    fuel=2,
                ),
                out(
                    "Der Aufzug fährt weiter. Mit deinem Techniker. Man hört ihn noch lange.",
                    1,
                    lose_crew=1,
                    scrap="med",
                ),
            ),
            opt(
                "Alle hinausbeamen.",
                out(
                    "Schnell, sauber und ohne Musik. Einer möchte gleich bei euch bleiben.",
                    crew="random",
                ),
                req="system:teleporter",
            ),
            opt(
                "Ihnen ein neues Lied schicken.", out("Es ist noch schlimmer. Sie verfluchen dich.")
            ),
        ),
        kind="distress",
    ),
    Event(
        "fuel_empty",
        "Ein Familienschiff winkt mit einem leeren Kanister. Von der Rückbank tönt es im Chor: "
        "»SIND WIR SCHON DA?«",
        (
            opt(
                "Zwei Espresso spenden.",
                out(
                    "Der Vater drückt dir gerührt die Werkzeugkiste seines Opas in die Hand.",
                    2,
                    fuel=-2,
                    item="random",
                ),
                out(
                    "Die Mutter zahlt dir das Dreifache, wenn du sofort hilfst.",
                    2,
                    fuel=-2,
                    scrap="high",
                ),
                req="fuel:2",
            ),
            opt(
                "Die Kinder unterhalten.",
                out(
                    "Nach zwanzig Minuten »Ich sehe was, was du nicht siehst« (es war immer schwarz) bekommst du "
                    "Taschengeld.",
                    scrap="low",
                ),
            ),
            leave("Fenster hoch und weiter."),
        ),
        kind="distress",
    ),
    Event(
        "plague",
        "Eine Kolonie meldet eine Epidemie: ansteckendes Gähnen. Schon beim Lesen dieser Zeilen spürst "
        "du es.",
        (
            opt(
                "Kaffee verteilen (3 Espresso).",
                out(
                    "Die Kolonie erwacht, bemerkt das Chaos und bezahlt dich fürs Aufräumen.",
                    fuel=-3,
                    scrap="high",
                ),
                req="fuel:3",
            ),
            opt(
                "Die Krankenstation öffnen.",
                out(
                    "Diagnose: Montag. Behandlung: Wochenende. Sie sind dir ewig dankbar.",
                    scrap="high",
                    crew="random",
                ),
                req="system:medbay:2",
            ),
            opt(
                "Trotzdem landen.",
                out(
                    "Alle schlafen ein. Beim Aufwachen fehlen drei Stunden und ein Besatzungsmitglied.",
                    1,
                    lose_crew=1,
                ),
                out(
                    "Du findest den Hauptgähner und stellst ihn unter eine kalte Dusche.",
                    2,
                    scrap="med",
                ),
            ),
            leave("*gähn* Weiter."),
        ),
        kind="distress",
    ),
    Event(
        "escape_pod",
        "Eine Rettungskapsel blinkt im Dunkeln. Am Fenster klebt ein Zettel: »Bin gleich zurück.«",
        (
            opt(
                "Öffnen.",
                out(
                    "Jemand sitzt darin und isst Suppe. »Dauert's noch lang?« Neues Besatzungsmitglied!",
                    3,
                    crew="random",
                ),
                out(
                    "Leer. Bis auf die Suppe. Und die Suppe hat Meinungen.",
                    1,
                    boarders=("slime", 1),
                ),
                out("Voller Pfandflaschen.", 2, scrap="med"),
            ),
            opt(
                "Erst mal den Inhalt erspüren.",
                out(
                    "»Freundlich, hungrig, mag Musicals«, meldet dein Glibberaner. Es passt.",
                    crew="random",
                    scrap="low",
                ),
                req="crew:slime",
            ),
            leave("Er kommt ja gleich zurück."),
        ),
        kind="distress",
    ),
    Event(
        "moving_help",
        "»Ihr habt doch ein großes Schiff, oder?« Ein flüchtiger Bekannter zieht um. Fünfter Stock. "
        "Kein Aufzug. Klavier.",
        (
            opt(
                "Helfen.",
                out(
                    "Es gibt Pizza, kaltes Bier und Rückenschmerzen. Und du darfst behalten, was nicht passt.",
                    2,
                    scrap="med",
                    item="random",
                    hurt=25,
                ),
                out(
                    "Das Klavier entgleitet euch. Es war nicht versichert. Dein Schiff auch nicht.",
                    1,
                    hull=-4,
                    scrap="low",
                ),
            ),
            opt(
                "Das Klavier einfach beamen.",
                out(
                    "Dritter Stock, zweiter Mond links. Falsche Wohnung, aber der "
                    "Nachbar zahlt gut.",
                    scrap="high",
                ),
                req="system:teleporter",
            ),
            leave("»Ausgerechnet da kann ich nicht.«"),
        ),
        kind="distress",
    ),
    Event(
        "fire_brigade",
        "Eine Feuerwehrstation steht in Flammen. Die Feuerwehr hat die Feuerwehr gerufen, aber die "
        "ist gerade selbst dran.",
        (
            opt(
                "Löschen helfen.",
                out("Gelöscht! Du bekommst einen Helm und Ausrüstung.", 2, scrap="med", missiles=2),
                out("Gelöscht! Aber ein paar Funken fliegen mit.", 1, scrap="med", fire=2),
            ),
            opt(
                "Die Fenster öffnen. Alle.",
                out(
                    "Ohne Luft kein Feuer. Dein Saugoid ist der Held des Tages.",
                    scrap="high",
                    augment="fire_supp",
                ),
                req="crew:vacuum",
            ),
            leave("Marshmallows auspacken und zusehen.", "Köstlich. Aber du fühlst dich schlecht."),
        ),
        kind="distress",
    ),
    Event(
        "ghost_ship",
        "Ein verlassenes Schiff. Licht flackert. Auf dem Tisch dampft noch Tee. Aus dem Lautsprecher "
        "flüstert es: »Bitte ... Schuhe ... ausziehen ...«",
        (
            opt(
                "Schuhe ausziehen und eintreten.",
                out(
                    "Der Geist ist höflich und hat Schrott zu verschenken. Er braucht ihn ja nicht mehr.",
                    3,
                    scrap="high",
                ),
                out("Der Boden ist kalt und voller Legosteine.", 1, hurt=40, scrap="med"),
            ),
            opt(
                "Mit Schuhen eintreten.",
                out("Das hättest du nicht tun sollen.", 2, damage=("oxygen", 1), hurt=30),
                out(
                    "Der Geist seufzt und wischt dir hinterher. Du findest Raketen.", 1, missiles=5
                ),
            ),
            leave("Nein. Einfach nein."),
        ),
        kind="distress",
    ),
    Event(
        "rogue_mower",
        "Auf einem Rasenplaneten ist ein Mähroboter außer Kontrolle geraten. Er hat bereits zwei "
        "Kontinente auf exakt vier Zentimeter gekürzt.",
        (
            opt(
                "Mit den Waffen draufhalten.",
                out("Ein sauberer Treffer. Die Bewohner feiern und harken.", 2, scrap="med"),
                out(
                    "Du triffst den preisgekrönten Rosengarten des Präsidenten. Er hat eine Flotte.",
                    1,
                    fight="pirate",
                ),
            ),
            opt(
                "Den Mäher hacken.",
                out("Er arbeitet jetzt für dich. Als Drohne. Er trimmt gern.", drone="random"),
                req="system:hacking",
            ),
            opt(
                "Mit ihm reden, von Haushaltsgerät zu Haushaltsgerät.",
                out("Er war nur einsam. Ihr schreibt euch jetzt.", scrap="high"),
                req="crew:vacuum",
            ),
            leave("Der Rasen sieht doch gut aus."),
        ),
        kind="distress",
    ),
    # -------------------------------------------------------------------- empty
    Event(
        "empty_1",
        "Hier ist nichts. Wirklich nichts. Der Prospekt hatte »ruhige Lage« versprochen.",
        (leave(),),
        kind="empty",
    ),
    Event(
        "empty_2",
        "Ein Schild im All: »Hier entsteht demnächst ein weiteres Schild.«",
        (leave(),),
        kind="empty",
    ),
    Event(
        "empty_3",
        "Ein Asteroid mit deinem Namen darauf treibt langsam vorbei. Er verfehlt dich um zwei Kilometer. "
        "»Beim nächsten Mal«, steht auf der Rückseite.",
        (leave(),),
        kind="empty",
    ),
    Event(
        "empty_4",
        "Du findest einen einzelnen Einkaufswagen. Der Chip steckt noch.",
        (
            opt("Den Chip nehmen.", out("Reich!", scrap=3)),
            leave(
                "Ihn ordentlich zurückstellen.", "Irgendwo in der Galaxis lächelt ein Marktleiter."
            ),
        ),
        kind="empty",
    ),
    Event(
        "empty_5",
        "Die Besatzung nutzt die Pause für »Ich packe meinen Koffer«. Bei Gegenstand 340 fliegen Fäuste.",
        (
            opt(
                "Mitspielen.",
                out("Du gewinnst mit »eine zweite Zahnbürste«. Alle fühlen sich erholt.", heal=20),
            ),
            leave("So tun, als würdest du navigieren."),
        ),
        kind="empty",
    ),
    Event(
        "empty_6",
        "Eine Boje sendet seit 300 Jahren dieselbe Durchsage: »Der Besitzer des blauen Kombis wird "
        "gebeten, umzuparken.«",
        (
            opt("Umparken.", out("Hinter dem blauen Kombi lag eine Kiste!", scrap="low", fuel=1)),
            leave("Du hast gar keinen blauen Kombi."),
        ),
        kind="empty",
    ),
    Event(
        "empty_7",
        "Weltraum. Unendliche Weiten. Kein Klo.",
        (leave("Tapfer weiter."),),
        kind="empty",
    ),
    # ------------------------------------------------------------------- hazards
    Event(
        "asteroid_field",
        "Ein Asteroidenfeld. Die Steine bewegen sich nach einem Muster. Das Muster heißt "
        "»auf dich zu«. Und ein Schiff lauert darin.",
        (
            opt("Kampf!", out("", fight="any", hazard="asteroids")),
            opt(
                "Slalom fliegen und verschwinden.",
                out("Elegant! Beinahe.", 2, hull=-2),
                out("Nicht elegant.", 1, fight="any", hazard="asteroids"),
                out("Die Zuschauer halten Schilder hoch: 9, 9, 8, 10.", 1, scrap="low"),
            ),
        ),
        kind="hazard",
    ),
    Event(
        "sun_flare",
        "Du kommst viel zu nah an einer Sonne heraus. Die Sonnencreme reicht für zwei Personen. Ein "
        "feindliches Schiff bräunt sich bereits.",
        (opt("Kampfstationen und Sonnenhüte auf!", out("", fight="any", hazard="sun")),),
        kind="hazard",
    ),
    Event(
        "pulsar",
        "Ein Pulsar blitzt im Takt schlechter Discomusik und legt dabei Systeme lahm. Jemand tanzt "
        "trotzdem. Jemand mit Kanonen.",
        (opt("Tanzfläche räumen!", out("", fight="any", hazard="pulsar")),),
        kind="hazard",
    ),
    Event(
        "nebula_fight",
        "Im Nebel siehst du die Hand vor Augen nicht. Dafür siehst du plötzlich ein Schiff vor "
        "Augen. Die Sensoren zucken mit den Schultern.",
        (
            opt("Auf gut Glück feuern!", out("", fight="any", hazard="nebula")),
            opt(
                "Leise zurücksetzen.",
                out(
                    "Piep. Piep. Piep. Verdammte Rückfahrwarnung.", 2, fight="any", hazard="nebula"
                ),
                out("Sie haben dich für eine Wolke gehalten.", 2),
            ),
        ),
        kind="hazard",
        tags=("nebula",),
    ),
    Event(
        "ion_storm",
        "Ein Ionensturm! Der Reaktor läuft nur noch auf halber Kraft und allen stehen die Haare zu "
        "Berge. Auch dem Gegner, der gerade auftaucht.",
        (opt("Kämmen und kämpfen!", out("", fight="any", hazard="ion_storm")),),
        kind="hazard",
        tags=("nebula",),
    ),
]
