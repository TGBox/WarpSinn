"""Fight introductions, victory lines, surrenders and quests."""

from __future__ import annotations

from src.core.event_defs import Event, leave, opt, out

FIGHT_INTROS: dict[str, tuple[str, ...]] = {
    "zob": (
        "Ein ZOB-Schiff schaltet das Blaulicht ein. »Ihr Sonnensystem wurde abgewickelt. Sie sind ein Restposten.«",
        "»Allgemeine Existenzkontrolle!« Ein ZOB-Schiff fährt die Waffen aus, streng nach Dienstvorschrift.",
        "Ein ZOB-Beamter liest dir deine Rechte vor. Es ist ein leeres Blatt. Er liest es zweimal.",
        "»Hier spricht die Zentrale Ordnungsbehörde. Bitte halten Sie still, dann stimmt nachher die Statistik.«",
        "Das ZOB-Schiff sendet eine Sterbeurkunde mit deinem Namen. Bei der Uhrzeit steht: »gleich«.",
    ),
    "pirate": (
        "»Geld oder Leben!« Kurze Pause. »Wir nehmen auch beides. Eigentlich immer.«",
        "Piraten! Am Bug hängen die Kapitäne ihrer letzten Opfer. Einer winkt noch.",
        "»Keine Angst, wir wollen nur eure Fracht! Und eure Luft. Und Nieren, falls ihr zwei habt.«",
        "»Wir sind die gefürchtetsten Piraten der Galaxis!« Im Hintergrund: »Kevin, wer hat die Schleuse offen gel«",
        "Ein Piratenschiff, zusammengeschweißt aus mindestens fünf anderen. Ihr sollt das sechste werden.",
    ),
    "toast": (
        "Schrottlinge! »Ihr benutzt eure Teile falsch. Wir zeigen euch, wie sie einzeln aussehen.«",
        "»SCAN ABGESCHLOSSEN. 74 PROZENT WIEDERVERWERTBAR.« Die Schrottlinge fahren die Sägen aus.",
        "»Bitte nicht wehren, das zerkratzt die Ware.«",
    ),
    "crab": (
        "Krabblonier! Auf dem Funkkanal hört man Klackern, Schlucken und eine Speisekarte. Es seid ihr.",
        "»KEINE SORGE! WIR ESSEN NUR, WAS SICH BEWEGT!« Ihr haltet kurz still. Es hilft nicht.",
        "Ein Krabblonier-Schiff winkt mit einer Schere. In der Schere steckt noch der Letzte, dem es gewinkt hat.",
    ),
    "dumpling": (
        (
            "Ein Schiff der Basaltlinge dreht langsam bei. »Wir haben euren Funkspruch von vor 300 Jahren erhalten. Er war "
            "beleidigend.«"
        ),
        "»Ihr atmet zu laut. Unser Planet schläft.« Die Basaltlinge wollen das endgültig lösen.",
        "Die Basaltlinge laden durch. »Es dauert nur einen Moment. Für uns. Für euch ist es dann vorbei.«",
    ),
    "lumen": (
        "»Wir brennen nur zwölf Jahre. Wie lange brennt ihr?« Die Lumenauten möchten das messen.",
        "Ein Lumenauten-Schiff fordert dich auf, dein Licht auszumachen. Dein Lebenslicht.",
        "»Wir bringen Erleuchtung. In Form von Strahlen. Sehr heißen Strahlen.«",
    ),
    "slime": (
        "»Wir wissen, dass ihr gerade ›Oh nein, Glibberaner‹ denkt.« Oh nein, Glibberaner.",
        "»Drei von euch haben heute schon ans Sterben gedacht. Wir erfüllen gern Wünsche.«",
        "Ein Glibberaner-Schiff schmatzt heran. »Wir spüren Angst. Mit einer Note von Eisen. Köstlich.«",
    ),
    "vacuum": (
        "Leerlinge. Kein Funk, kein Gruß. Nur das Geräusch, wie jemand sehr lange einatmet.",
        "Hinter den Fenstern des Schiffs stehen leere Raumanzüge. Alle drehen gleichzeitig den Helm zu dir.",
        "»IHR HABT LUFT«, stellt die Leere fest. Es klingt wie ein Vorwurf.",
    ),
    "clerk": (
        "»Ihr Antrag auf Weiterexistenz wurde abgelehnt.« Die Paragrafianer vollstrecken selbst.",
        "»Wir verwalten Ihren Nachlass.« Ihr lebt noch. »Ein Formfehler. Wir beheben das.«",
        "Ein Schiff der Paragrafianer verliest dein Testament. Du hast keines geschrieben. Es ist sehr großzügig.",
    ),
    "auto": (
        "Ein unbemanntes Schiff: »Bitte bleiben Sie in der Leitung. Ihr Beschuss ist uns wichtig.«",
        (
            "Eine Killerdrohne aus einem alten Krieg. Ihre Seite hat verloren, ihre Gegner auch. Sie braucht trotzdem noch "
            "einen Abschuss bis zur Rente."
        ),
        "»Sind Sie ein Mensch?«, fragt die Drohne. Ihr zögert einen Moment zu lange.",
    ),
}

VICTORY_LINES = (
    "Das gegnerische Schiff zerfällt in handliche Einzelteile. Einige davon rufen noch.",
    "Bumm. Dann Stille. Dann das leise Klirren, mit dem jemandes Lebenswerk an eure Hülle treibt.",
    "Von ihrem Schiff bleibt nur der Autopilot übrig. Er meldet: »Ankunft in null Minuten.«",
    "Die Trümmer treiben malerisch auseinander. Ihr zählt die Rettungskapseln. Das geht schnell.",
    "Der Gegner hat jetzt sehr viele Fenster und keine Wände.",
    "Sieg! Der Bordcomputer spielt eine Fanfare und danach pietätvoll einen Trauermarsch.",
    "Das Weltall ist um ein Schiff leerer und dein Frachtraum etwas voller. Es gleicht sich aus.",
)
CREW_KILL_LINES = (
    "Auf dem Schiff ist es still. Nur das Funkgerät fragt noch, wann alle zum Essen kommen. Ihr räumt es aus.",
    "Ohne Besatzung ist ein Schiff nur ein sehr großer Sarg mit Ersatzteilen. Ihr seid Grabräuber mit gutem Werkzeug.",
    "Keine Überlebenden, kaum Kratzer. Der Gebrauchtmarkt nennt so etwas »unfallfrei«.",
)
ESCAPE_LINES = (
    "Der Gegner springt davon. Ein Teil von ihm bleibt hier. Er wird es bald merken.",
    "Weg ist er. Jetzt weiß jemand mehr, wo ihr seid und wie ihr zielt.",
)
SURRENDER_LINES = (
    "»STOPP! Wir geben auf! Nehmt alles! Nehmt Kevin!«",
    "Aus der Luftschleuse wird etwas Weißes geschwenkt. Es ist ein Knochen, aber die Geste zählt.",
    "»Wir sind noch zu dritt und haben nur zwei Anzüge. Können wir reden? Schnell?«",
    "»Bitte! Unser Kapitän hat Familie! Also, hatte. Er ist gerade verstorben. Hier, Schrott!«",
)
FLEET_INTRO = (
    "Die ZOB-Flotte hat dich eingeholt. Hunderte Schiffe, lautlos, in Reih und Glied. Hinter ihnen gehen die Sterne aus. "
    "Ein Elitekreuzer löst sich aus der Formation: »Bitte nicht bewegen. Sie werden abgewickelt.« Hier gibt es nichts zu "
    "holen, nur zu überleben. Lade den Sprungantrieb und verschwinde!"
)
BOSS_INTROS = (
    (
        "Da ist sie: die ENDABRECHNUNG, das Flaggschiff der ZOB. Sie hat 212 Welten gelöscht und für jede einen Strich an "
        "die Hülle gemalt. Der nächste ist schon vorgezeichnet.\n\n"
        "»Posten eins: Ihr Schiff. Wir runden auf null.«"
    ),
    (
        "Die ENDABRECHNUNG hat sich zerrissene Flanken abgeschnitten wie ein Tier in der Falle. Jetzt kommen Drohnen und "
        "Enterkommandos.\n\n"
        "»Posten zwei: Ihre Besatzung. Bitte einzeln vortreten.«"
    ),
    (
        "Nur noch ein Gerippe mit Reaktor. Auf der Brücke steht niemand mehr aufrecht, aber irgendjemand rechnet weiter.\n\n"
        "»Letzter Posten: wir selbst. Machen wir es kurz. Machen wir es alle zusammen.«"
    ),
)
BOSS_BETWEEN = (
    (
        "Das Flaggschiff verliert einen Flügel samt 300 Sachbearbeitern und springt davon. Es ist noch nicht vorbei. "
        "Repariere, was du kannst, und jage es!"
    ),
    "Das Flaggschiff blutet Plasma und Akten. Es flieht erneut. Einmal noch. Entweder es oder alle anderen.",
)

FAREWELLS = (
    "{0} bekommt einen Raumanzug, drei Tage Luft und ein ehrliches Schulterklopfen. In der Ferne blinkt eine Station. Vermutlich.",
    "{0} geht von Bord und dreht sich nicht um. Die Koje ist noch warm. Im All ist das ein Kompliment.",
    "{0} hinterlässt einen Zettel: »Länger überlebt als erwartet.« Das stimmt, die Wetten liefen auf Sektor 2.",
    "{0} steigt in die Rettungskapsel. Sie ist für genau solche Momente gebaut, und ein bisschen auch für Särge.",
)
SLAVER_STOCK = (
    "Drei Zellen, drei Gesichter. »Alle gesund, alle mit Papieren«, sagt der Händler. Die Papiere sind Steckbriefe der "
    "Angehörigen, die nach ihnen suchen."
)
SLAVER_EMPTY = (
    "Die Zellen sind leer. An den Wänden sind Striche eingeritzt. Der Händler nennt das »Vintage«."
)
SLAVER_BOUGHT = (
    "Der Händler nimmt das Geld und gibt dir den Schlüssel. An Bord wird er feierlich aus der Schleuse geworfen. Der "
    "Schlüssel, leider nicht der Händler."
)
SLAVER_OFFER = (
    "Der Händler geht an deiner Besatzung entlang, klopft auf Helme und schaut in Münder, soweit vorhanden. Niemand an "
    "Bord sagt ein Wort. Alle merken sich das."
)
SLAVER_SOLD = (
    "{0} sagt nichts, als sich die Zellentür schließt. Auf deinem Schiff wird es sehr still. Jemand räumt die Koje leer, ganz "
    "ordentlich."
)
GUARD_CONTEXT = (
    "Die Ausfahrten der Sektoren 2 und 5 werden bewacht. Erst nach einem Sieg kommst du weiter. Wenn es schlecht läuft, "
    "kannst du wegspringen und wiederkommen, aber der Wächter repariert sich bis dahin. Auf halber Hülle schaltet er auf "
    "Notstrom und bekommt eine Zusatzschicht."
)
# id: (introduction, call at half hull, last words)
GUARD_LINES: dict[str, tuple[str, str, str]] = {
    "guard_pirate": (
        (
            "Vor dem Sprungtor hängt ein Schiff aus lauter Bugteilen fremder Schiffe. Jedes trägt noch seinen Namen. »Das hier ist "
            "die Letzte Mahnung«, sagt der Kapitän. »Alle vorherigen hingen an Leuten, die nicht gezahlt haben.«"
        ),
        "»Jetzt wird vollstreckt!« Notstrom!",
        "Die Letzte Mahnung ist verstrichen. Der Kapitän funkt noch, er nehme auch Raten.",
    ),
    "guard_zob": (
        (
            "Ein ZOB-Koloss klebt am Sprungtor, mit Siegel, Banderole und Geschütztürmen. »Dieser Sektor ist gepfändet. Ausreise "
            "nur ohne Schiff, ohne Besatzung und ohne Körper.«"
        ),
        "»Zweite Ausfertigung!« Notstrom!",
        (
            "Das Siegel ist gebrochen, der Koloss auch. Laut Vorschrift hätte beides nicht passieren dürfen, also ist es nicht "
            "passiert."
        ),
    ),
    "guard_toast": (
        (
            "Tausend Wracks, zu einem Dom verschweißt. Darin predigt der Schrottpapst, dass alles Fleisch nur Verpackung ist. "
            "»Kommt und werdet Ersatzteile!« Die Gemeinde zündet die Schweißbrenner an."
        ),
        "»Die Auferstehung beginnt!« Notstrom!",
        "Der Dom zerfällt in seine Gläubigen. Der Schrottpapst bittet darum, als Türscharnier wiederzukommen. Bescheiden war er immer.",
    ),
    "guard_dumpling": (
        (
            "Ein Berg schiebt sich vor das Sprungtor und öffnet ein Auge aus Lava. »Ich passe auf die Kleinen auf«, sagt Großmutter "
            "Gebirge. Die Kleinen sind Asteroiden. »Ihr habt sie GEWECKT.«"
        ),
        "»Jetzt ist Oma wach.« Notstrom!",
        "Großmutter Gebirge bricht in zwei Hälften und schläft auf beiden ein. Zehntausend Jahre Ruhe, mindestens.",
    ),
    "guard_lumen": (
        (
            "Vor dem Sprungtor brennt etwas, das einmal eine Sonne war. Im Inneren fliegen Lumenauten sie wie ein Schiff. »Wir haben "
            "sie nicht sterben lassen«, sagen sie. »Sie braucht nur ab und zu etwas zum Verbrennen.«"
        ),
        "»Sie hat noch Hunger!« Notstrom!",
        "Die Totensonne flackert, seufzt und darf endlich ausgehen. Es wird dunkel und ein bisschen feierlich.",
    ),
    "guard_clerk": (
        (
            "Ein Gerichtssaal mit Triebwerken versperrt das Tor. Auf der Anklagebank steht dein Name, in Stein. »Das Jüngste Gericht "
            "tagt. Sie dürfen sich verteidigen. Das Urteil liegt bereits bei.«"
        ),
        "»Einspruch abgelehnt!« Notstrom!",
        "Das Jüngste Gericht vertagt sich auf unbestimmte Zeit und in viele Richtungen. Du giltst bis auf Weiteres als unschuldig.",
    ),
}

QUESTS = [
    Event(
        "quest_urn",
        "Eine Witwe übergibt dir eine Urne. »Mein Mann wollte in die Sonne gestreut werden, die ihn umgebracht hat. Aus "
        "Trotz.« Die Urne sagt: »Danke, dass du das machst.«",
        (
            opt(
                "Die Urne mitnehmen.",
                out(
                    "Er redet viel für einen Toten. Ein Ziel erscheint auf der Karte.",
                    quest="quest_urn_end",
                ),
            ),
            opt(
                "»Ich transportiere nur Lebende.«",
                out("»Das ändert sich hier draußen schnell«, sagt die Urne."),
            ),
        ),
        kind="quest",
        portrait="human",
        title="Asche zu Asche",
    ),
    Event(
        "quest_urn_end",
        "Die Sonne, groß und selbstzufrieden. »Da ist das Miststück«, sagt die Urne. »Wirf mich, so fest du kannst.«",
        (
            opt(
                "Werfen.",
                out(
                    "Ein winziger Fleck auf der Sonne. Er bleibt. Im Boden der Urne lag das Erbe, von dem die Witwe nichts wissen sollte.",
                    3,
                    scrap="huge",
                    augment="random",
                ),
                out(
                    "Die Sonne hustet. Er hat es geschafft. Ihr werdet dabei leicht gegrillt.",
                    1,
                    scrap="huge",
                    fire=2,
                ),
            ),
            opt(
                "Ihn als Bordberater behalten.",
                out(
                    "»Na gut. Aber ich will ans Fenster.« Er war 40 Jahre lang Kanonier.",
                    xp=("weapons", 45),
                    scrap="med",
                ),
            ),
        ),
        kind="quest_end",
        portrait="human",
        title="Asche zu Asche",
    ),
    Event(
        "quest_head",
        "Ein Kopf im Glas bittet um Mitfahrgelegenheit. »Mein Körper ist ohne mich weitergeflogen. Er hat jetzt ein eigenes "
        "Leben. Ich will ihn zurück.«",
        (
            opt(
                "Den Kopf aufs Armaturenbrett stellen.",
                out(
                    "Er kommentiert deinen Flugstil. Ein Ziel erscheint auf der Karte.",
                    quest="quest_head_end",
                ),
            ),
            opt("Nur das Glas nehmen.", out("Er rollt beleidigt davon. Gutes Glas.", scrap="low")),
        ),
        kind="quest",
        title="Kopflos",
    ),
    Event(
        "quest_head_end",
        "Der Körper ist glücklich verheiratet und führt eine Reaktorwerkstatt. Ohne Kopf. Es fällt kaum jemandem auf.",
        (
            opt(
                "Die beiden aussprechen lassen.",
                out(
                    "Sie einigen sich auf Wochenenden. Die Werkstatt überholt dafür euer Schiff.",
                    2,
                    hull=12,
                    upgrade="random",
                ),
                out(
                    "Der Körper will nicht. Der Kopf bleibt bei euch, bekommt einen Roboterrumpf und schießt aus Kummer sehr genau.",
                    1,
                    crew="human:m",
                    xp=("weapons", 20),
                ),
            ),
            opt(
                "Den Körper zurückerobern.",
                out(
                    "Die Ehefrau besitzt ein Kampfschiff.",
                    fight="any",
                    win=out(
                        "Kopf und Körper sind vereint und verstehen sich nicht. Ihr werdet trotzdem bezahlt.",
                        scrap="huge",
                        item="random",
                    ),
                ),
            ),
        ),
        kind="quest_end",
        title="Kopflos",
    ),
    Event(
        "quest_egg",
        "Im Nichts treibt ein Ei, groß wie ein Shuttle. Es ist warm. Es klopft. Ein Zettel: »Wer es findet, hat es am Hals. "
        "Viel Glück. Die letzte Crew.«",
        (
            opt(
                "Mitnehmen und warm halten.",
                out(
                    "Der Reaktorraum wird zum Nest. Es klopft jetzt im Takt eures Herzschlags. Ein Ziel erscheint auf der Karte.",
                    quest="quest_egg_end",
                ),
            ),
            opt(
                "Aufbrechen.",
                out(
                    "Innen ist es größer als außen und leer. Etwas ist schon geschlüpft. Vor euch. Bei euch. Die Schale bringt gutes Geld.",
                    scrap="high",
                    hurt=20,
                ),
            ),
        ),
        kind="quest",
        title="Das Ei",
    ),
    Event(
        "quest_egg_end",
        "Die Mutter wartet. Sie verdeckt drei Sterne. Eine Stimme in allen Köpfen: »IHR HABT ES GEWÄRMT. DIE ANDEREN HABEN ES "
        "PROBIERT.«",
        (
            opt(
                "Das Ei zurückgeben.",
                out(
                    "Es schlüpft, sieht euch an und lernt sein erstes Wort: »Freunde«. Sein zweites: »Hunger«. Ihr geht mit Geschenken.",
                    2,
                    scrap="huge",
                    hull=8,
                ),
                out(
                    "Sie leckt zum Dank das Schiff ab. Der Lack ist weg, die Kratzer auch, und zwei Fenster.",
                    1,
                    scrap="huge",
                    hull=6,
                    breach=1,
                ),
            ),
            opt(
                "Finderlohn verlangen.",
                out(
                    "»MUTIG.« Sie spuckt eine komplette Kriegsflotte aus, gut verdaut. Such dir etwas aus.",
                    1,
                    weapon="random",
                    drone="random",
                ),
                out("»NEIN.«", 1, hull=-8, scrap="med"),
            ),
        ),
        kind="quest_end",
        title="Das Ei",
    ),
    Event(
        "quest_spy",
        "Ein Agent der Randwelten liegt sterbend in seinem Cockpit. »Die Losung ... lautet ...« Er stirbt. Er steht noch "
        "einmal auf. »Verzeihung. Sie lautet: Nachtfrost.« Dann stirbt er richtig.",
        (
            opt(
                "Seinen Auftrag übernehmen.",
                out(
                    "In seiner Tasche: Koordinaten, ein Sprengsatz und ein halbes Brot. Ein Ziel erscheint auf der Karte.",
                    quest="quest_spy_end",
                ),
            ),
            opt(
                "Seine Taschen leeren.",
                out("Er setzt sich noch einmal auf und sieht dich enttäuscht an.", scrap="med"),
            ),
        ),
        kind="quest",
        portrait="human",
        title="Losung Nachtfrost",
    ),
    Event(
        "quest_spy_end",
        "Ein geheimes Labor der Randwelten. »Losung?« Alle Geschütze zeigen auf dich.",
        (
            opt(
                "»Nachtfrost.«",
                out(
                    "»Die war gestern. Aber gestern waren wir auch noch mehr.« Sie geben dir den Prototyp. Es ist niemand sonst übrig, der ihn fliegen kann.",
                    2,
                    augment="random",
                    upgrade="random",
                ),
                out(
                    "Die ZOB war schneller und trägt schon ihre Kittel.",
                    1,
                    fight="zob",
                    win=out(
                        "Unter dem letzten Kittel: der Prototyp.", augment="random", weapon="random"
                    ),
                ),
            ),
        ),
        kind="quest_end",
        title="Losung Nachtfrost",
    ),
    Event(
        "quest_recruit",
        "Ein junger Soldat in einem Einmannjäger: »Mein Geschwader wartet am Sammelpunkt. Ich hab mich nur kurz verflogen.« "
        "Sein Krieg endete vor vier Jahren. Alle an Bord wissen es, nur er nicht.",
        (
            opt(
                "Ihn zum Sammelpunkt begleiten.",
                out(
                    "Er pfeift. Niemand pfeift mit. Ein Ziel erscheint auf der Karte.",
                    quest="quest_recruit_end",
                ),
            ),
            opt(
                "Es ihm sagen.",
                out(
                    "Er nickt lange. »Dann hab ich ja frei.« Er schenkt dir seine Raketen und fliegt los, irgendwohin.",
                    missiles=5,
                ),
            ),
        ),
        kind="quest",
        portrait="human",
        title="Der Nachzügler",
    ),
    Event(
        "quest_recruit_end",
        "Der Sammelpunkt. Elf Jäger, ordentlich in Formation, dunkel und kalt. Über Funk kommt ganz leise: »Zu spät, "
        "Rekrut.« »Entschuldigung«, sagt er.",
        (
            opt(
                "Ihn mitnehmen.",
                out(
                    "Er salutiert den elf und steigt bei dir ein. Der Geschwaderführer überlässt euch die Munition. Woher auch immer.",
                    2,
                    crew="human:m",
                    missiles=5,
                    scrap="high",
                ),
                out(
                    "Leichenfledderer sind auch gerade da.",
                    1,
                    fight="pirate",
                    win=out(
                        "Elf tote Jäger haben mitgeschossen. Ihr redet nicht darüber.",
                        crew="human:m",
                        scrap="huge",
                    ),
                ),
            ),
            opt(
                "Ihn in die Formation einscheren lassen.",
                out(
                    "Zwölf Jäger. Vollzählig. Ihre Lichter gehen noch einmal an, dann aus. Vor euch liegt ihr Vorratslager.",
                    scrap="huge",
                    fuel=4,
                ),
            ),
        ),
        kind="quest_end",
        portrait="human",
        title="Der Nachzügler",
    ),
    Event(
        "quest_parcel",
        "Ein Kurier mit einem Loch im Anzug drückt dir ein Paket in die Hand. »Nicht fallen lassen. Nicht öffnen. Nicht "
        "beleidigen.« Das Paket atmet.",
        (
            opt(
                "Annehmen und zustellen.",
                out(
                    "Der Kurier stirbt zufrieden: pünktlich übergeben. Ein Ziel erscheint auf der Karte.",
                    quest="quest_parcel_end",
                ),
            ),
            opt(
                "Sofort aufmachen.",
                out(
                    "Darin ist ein kleineres Paket. Es ist wütend.",
                    1,
                    boarders=("crab", 2),
                    scrap="med",
                ),
                out(
                    "Darin liegt eine Rechnung über deine Beerdigung, bereits bezahlt. Du lässt dir das Geld erstatten.",
                    2,
                    scrap="high",
                ),
            ),
        ),
        kind="quest",
        title="Express, lebend",
    ),
    Event(
        "quest_parcel_end",
        "Der Empfänger ist ein Kriegsherr mit einem Thron aus Triebwerken. Er öffnet das Paket und erbleicht. »Mutter.«",
        (
            opt(
                "Trinkgeld verlangen.",
                out(
                    "»Gib ihnen, was sie wollen, Hasi«, sagt das Paket. Er gibt.",
                    scrap="huge",
                    fuel=3,
                ),
            ),
            opt(
                "Das Paket nach seiner Meinung zu deinem Schiff fragen.",
                out(
                    "»Damit fliegt ihr? Hasi, mach das heil.« 300 Krieger schrauben zwei Stunden lang mit gesenktem Kopf.",
                    hull=14,
                    upgrade="random",
                ),
            ),
        ),
        kind="quest_end",
        title="Express, lebend",
    ),
]

UNLOCK_LINE = "Neues Schiff im Hangar: {name}!"
MISC = [
    Event(
        "store_ad",
        "Ein Werbesatellit plärrt: »Sterben Sie nicht, ohne unsere Preise gesehen zu haben!« Dann, leiser: »Bitte. Ihr seid die "
        "Ersten seit dem Krieg.«",
        (leave(),),
        kind="empty",
    ),
]
