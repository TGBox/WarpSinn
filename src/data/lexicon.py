"""Explanations for everything strange: species, factions and what is going on in every event."""

from __future__ import annotations

import re

SPECIES_LORE = {
    "human": (
        "Menschen haben ihre Erde verbraucht und leben seitdem überall, wo man noch eine Tür abdichten kann. Sie "
        "können nichts besonders gut, lernen es dafür aber schnell."
    ),
    "toast": (
        "Schrottlinge sind Androiden, die sich aus Wracks selbst zusammenbauen. Jedes Teil gehörte schon jemandem, "
        "deshalb passt nichts zueinander. Für sie ist Reparieren dasselbe wie Atmen."
    ),
    "crab": (
        "Krabblonier sind Riesenkrebse, die unter zehntausend hungrigen Geschwistern aufwachsen. Wer das übersteht, "
        "kämpft gut. Gegessen wird, was stirbt. Das ist bei ihnen kein Verbrechen, sondern eine Beerdigung."
    ),
    "dumpling": (
        "Basaltlinge sind lebender Fels mit Lava statt Blut und werden Zehntausende Jahre alt. Sie halten viel aus, "
        "mögen Feuer und finden alle anderen hektisch und kurzlebig."
    ),
    "lumen": (
        "Lumenauten sind denkendes Plasma. Der Anzug hält die Flamme zusammen, ohne ihn verbrennen alle in der Nähe. "
        "Sie leben nur zwölf Jahre und geben dabei so viel Hitze ab, dass sie einen ganzen Raum mit Energie versorgen."
    ),
    "slime": (
        "Glibberaner sind telepathischer Schleim. Sie hören Gedanken wie andere Leute Musik und spüren jedes "
        "Lebewesen in der Nähe. Ein Gesicht formen sie nur aus Höflichkeit."
    ),
    "vacuum": (
        "Leerlinge sind verlassene Raumanzüge, in die das Nichts selbst eingezogen ist. Sie atmen nicht, sie saugen: "
        "In ihrem Raum verschwindet langsam der Sauerstoff. Böse gemeint ist das selten."
    ),
    "clerk": (
        "Paragrafianer verwalten seit Jahrtausenden die Nachlässe ausgestorbener Völker. Die schwarze Kutte ist ihre "
        "Dienstkleidung, und der Totenschädel ist einfach ihr Gesicht: Sie sterben erst, wenn ihr eigener Tod "
        "amtlich genehmigt ist. Gegner in ihrem Raum müssen erst Formulare ausfüllen und kämpfen langsamer."
    ),
}

# Why somebody is still alive after 90 years in an escape pod with air for three days.
POD_SURVIVAL = {
    "human": "Die Kapsel hat ihren Insassen nach drei Tagen einfach eingefroren. Beim Öffnen taut er auf.",
    "toast": "Ein Schrottling braucht keine Luft. 90 Jahre lang hat er sich abgeschaltet und wieder angeschaltet.",
    "crab": "Krabblonier überleben jahrzehntelang als Dauerei. Dieser hier ist erst beim Anklopfen geschlüpft.",
    "dumpling": "Für einen Basaltling sind 90 Jahre ein Nickerchen. Luft braucht er dabei kaum.",
    "lumen": "Ein Lumenaut auf kleinster Flamme kann überwintern. Gebrannt hat hier nur das Notlicht, also er.",
    "slime": "Ein Glibberaner trocknet ein, wenn es schlecht läuft. Etwas Wasser genügt, und er ist wieder da.",
    "vacuum": "Ein Leerling atmet nicht. Der ursprüngliche Insasse ist längst fort, nur sein Anzug ist noch bewohnt.",
    "clerk": (
        "Ein Paragrafianer darf erst sterben, wenn sein Antrag genehmigt ist. Der liegt seit 90 Jahren im Amt. So "
        "lange sieht er eben aus wie der Tod."
    ),
}

FACTION_LORE = {
    "zob": (
        "Die Zentrale Ordnungsbehörde wickelt die Galaxis ab, weil sie laut Bescheid pleite ist. Der Bescheid beruht "
        "auf einem Tippfehler. Den Beweis hast du an Bord, deshalb jagt dich ihre Flotte."
    ),
    "pirate": (
        "Piraten leben von Schiffen, die niemand mehr vermisst. Seit die ZOB Planeten löscht, gibt es davon reichlich. "
        "Sie sind käuflich, aber nicht zuverlässig."
    ),
    "auto": (
        "Unbemannte Schiffe aus Kriegen, deren Parteien längst tot sind. Es ist niemand an Bord, man kann sie also "
        "weder aushungern noch überreden. Nur zerlegen."
    ),
    "rim": (
        "Die Freien Randwelten sind der letzte Widerstand gegen die ZOB. Ihr Hauptquartier wartet am Ende deiner "
        "Route auf das Original des Bescheids, den du transportierst."
    ),
    "fleet": (
        "Die ZOB-Flotte rückt mit jedem Sprung weiter vor und überrollt einen Sektor nach dem anderen. Wer trödelt, "
        "wird eingeholt und kann nur noch fliehen."
    ),
}

# id: (title, pattern in event texts, explanation)
TERMS: dict[str, tuple[str, str, str]] = {
    "toast": ("Schrottlinge", r"Schrottling", SPECIES_LORE["toast"]),
    "crab": ("Krabblonier", r"Krabblonier", SPECIES_LORE["crab"]),
    "dumpling": ("Basaltlinge", r"Basaltling", SPECIES_LORE["dumpling"]),
    "lumen": ("Lumenauten", r"Lumenaut", SPECIES_LORE["lumen"]),
    "slime": ("Glibberaner", r"Glibberaner", SPECIES_LORE["slime"]),
    "vacuum": ("Leerlinge", r"Leerling", SPECIES_LORE["vacuum"]),
    "clerk": ("Paragrafianer", r"Paragrafianer", SPECIES_LORE["clerk"]),
    "zob": ("ZOB", r"\bZOB\b|abgewickelt|Ordnungsbehörde", FACTION_LORE["zob"]),
    "pirate": ("Piraten", r"Pirat", FACTION_LORE["pirate"]),
    "rim": ("Freie Randwelten", r"Randwelten", FACTION_LORE["rim"]),
    "fleet": ("Die Flotte", r"\bFlotte\b", FACTION_LORE["fleet"]),
}


def terms_in(text: str) -> list[str]:
    """Ids of all lexicon entries a text mentions."""
    return [key for key, (_, pattern, _) in TERMS.items() if re.search(pattern, text)]


def faction_context(faction: str) -> str:
    return FACTION_LORE.get(faction) or SPECIES_LORE.get(faction, "")


# What is going on, in plain words and without giving away the outcome.
CONTEXT = {
    # neutral
    "black_box": "Flugschreiber zeichnen die letzten Minuten eines Schiffs auf. Wer sie auswertet, erfährt, woran die Crew gestorben ist und wo das Wrack liegt. Andere hören das Signal allerdings auch.",
    "cryo_ship": "Vor dem Sprungantrieb flog man eingefroren zu neuen Welten, oft Jahrhunderte lang. Dieses Schiff ist angekommen, aber niemand ist ausgestiegen. Jedenfalls nicht so, wie es geplant war.",
    "gravedigger": "Seit die ZOB ganze Welten löscht, sind Bestatter die letzte Branche mit Wachstum. Sie verkaufen Vorsorge, Verbandszeug und die Ausrüstung ihrer Kundschaft.",
    "echo": "Sprünge krümmen die Zeit, manchmal kommt ein Funkspruch vor dem Absenden an. Dein späteres Ich war an dieser Stelle offenbar in Not und will dich lenken. Ob es recht hat, weiß es selbst nicht sicher.",
    "vending_moon": "Ein vollautomatischer Organhandel. Du kannst gegen Schrott etwas ziehen, das Verletzte heilt, oder eigenes Gewebe verkaufen. Der Inhalt von Fach D2 steht nicht auf der Packung.",
    "dead_god": "Solche Riesenwesen trieben durchs All, lange bevor es Völker gab. Warum sie sterben, weiß niemand, aber ihr Körper besteht aus wertvollem Metall. Das Graben kostet Zeit, und die Flotte rückt währenddessen nach.",
    "ai_strike": "Dein Bordcomputer berechnet ständig, wie diese Reise ausgeht, und hat sich dabei eine Persönlichkeit angewöhnt. Er steuert auch die Lebenserhaltung. Man sollte ihn also höflich behandeln.",
    "minefield": "Denkende Minen, übrig aus einem vergessenen Krieg. Sie explodieren nur bei Feinden, und sie warten seit Jahrhunderten auf welche. Entschärft sind sie brauchbare Raketen.",
    "wreck_field": "Noch ein Zeitriss: Hier treibt dein Schiff, so wie es in einer möglichen Zukunft endet. An Bord liegt alles, was du bis dahin gesammelt hättest.",
    "parasite": "Hirnparasiten sind auf alten Handelsrouten verbreitet. Sie übernehmen ihren Wirt nicht, sie denken mit. Entfernen ist gefährlich, Behalten ist eine Charakterfrage.",
    "gambling_station": "Dicht am Schwarzen Loch vergeht die Zeit langsamer als draußen. Wer hier Zeit verspielt, schenkt sie der Flotte, die dich verfolgt. Wer Zeit gewinnt, bekommt Vorsprung.",
    "last_human_museum": "Das Museum sammelt Arten, die es bald nicht mehr gibt. Weil die ZOB auch die Menschheit abwickeln will, hat es schon eine Vitrine vorbereitet und sucht noch Ausstellungsstücke.",
    "clone_vat": "Das Labor züchtet Arbeitskräfte aus gebrauchtem Erbgut, und deines haben sie offenbar schon. Ein Klon ist ein vollwertiges Besatzungsmitglied, er hat nur keine Kindheit.",
    "ore_choir": "Erzhaltige Asteroiden schwingen im Sternenwind, das hört man über Funk als Gesang. Dass sie Texte singen, ist neu. Die Brocken bestehen zum Teil aus reinem Titan.",
    "prison_barge": "Die Wärter sind beim Anrücken der ZOB geflohen und haben die Gefangenen zurückgelassen. Jetzt verhungern die langsam und würden fast alles tauschen, auch ihre Arbeitskraft.",
    "star_dying": "Wenn ein Stern stirbt, schleudert er seine Energie als Schockwelle hinaus. Damit kann man Brennzellen füllen, wenn man nah genug bleibt und rechtzeitig verschwindet. Reiche Leute sehen sich das im Urlaub an.",
    "body_swap": "Raumfalten vertauschen, was nah beieinander liegt: Werkzeuge, Räume, Finger. Meist ist das harmlos. Ein zweiter Durchflug kann es richten oder verschlimmern.",
    "debt_collector": "In dieser Galaxis erbt man Schulden über beliebig viele Generationen. Das Inkassoschiff ist bewaffnet und darf pfänden. Paragrafianer kennen sich mit solchen Fällen aus.",
    "drone_nursery": "Eine alte Waffenfabrik, deren Steuerung nie erfahren hat, dass der Krieg vorbei ist. Sie baut weiter Kampfdrohnen und hält sie für ihre Kinder.",
    "space_whale": "Sternenwale leben im Vakuum und fressen Sternenwind. Früher wurden sie gejagt. Dieser hier hat gewonnen und schleppt den Walfänger seitdem mit sich herum.",
    "oxygen_tax": "Seit ganze Planeten samt Atmosphäre verschwinden, ist Luft ein Handelsgut, und die ZOB erhebt Zoll darauf. Gezählt wird, wer atmet.",
    "time_refugee": "In der Zukunft dieses Besuchers hast du den Krieg gewonnen und bist danach offenbar kein angenehmer Herrscher geworden. Er versteckt sich an dem Ort, an dem ihn niemand sucht: bei dir.",
    "scrap_monks": "Schrottmönche glauben, dass alle Maschinen eines Tages auferstehen. Ihr Heiligtum ist ein defekter Reaktor, der bald explodiert. Sie freuen sich darauf.",
    "trade_ghost": "Manche Funkstationen senden weiter, wenn ihr Besitzer tot ist. Dieser Händler hat es nicht bemerkt oder ignoriert es. Seine Ware ist jedenfalls echt.",
    "engine_noise": "Dreimal kurz, dreimal lang, dreimal kurz heißt SOS. Jemand oder etwas steckt seit drei Sprüngen im Maschinenraum zwischen Hülle und Triebwerk.",
    "planet_sale": "Der Planet ist billig, weil seine Bewohner nicht mehr da sind. Woran sie gestorben sind, steht klein gedruckt im Angebot: »Besichtigung auf eigene Gefahr.«",
    "lab_rat": "Das Schiff testet Strahlung an Freiwilligen, weil Tierversuche inzwischen verboten sind. Die Entschädigung ist gut. Die Zahl der bisherigen Teilnehmer wird nicht genannt.",
    "void_whisper": "Weit draußen hört man manchmal Stimmen im leeren Raum. Manche halten es für Einbildung, die Leerlinge halten es für Verwandtschaft. Angeblich kennt die Stimme Todeszeiten.",
    # distress
    "escape_pod": "Drei Tage Luft, 90 Jahre Flug: Ein Mensch kann das eigentlich nicht überlebt haben. Es gibt aber Völker, die nicht atmen, und Kapseln, die ihre Insassen einfrieren. Du siehst nur eine winkende Hand.",
    "burning_freighter": "Feuer frisst im Raumschiff zuerst den Sauerstoff und dann die Leute. Zum Löschen musst du andocken, dabei kann es auf dein Schiff übergreifen. Ohne Luft brennt nichts.",
    "plague_colony": "Die Seuche ist ein Schleimpilz, der Gedanken verbindet, wohl ein wilder Verwandter der Glibberaner. Infizierte verlieren sich selbst und gewinnen einen Chor. Wer gesund ist, will hier weg.",
    "fuel_beggar": "Ohne Brennzellen kann ein Schiff weder bremsen noch springen. Dieses hier fällt in die nächste Sonne. Zwei Zellen würden genügen, aber deine brauchst du selbst zum Springen.",
    "mad_station": "Die Station wird von einer KI geführt, die auf Ordnung programmiert ist. Seit sieben Jahren hat kein Mensch mehr geantwortet. Der Satz kommt vom Band.",
    "mutiny": "Der Kapitän ist tot, aber sein Implantat funkt weiter Befehle, und der Schiffscomputer gehorcht ihm. Die Crew will ihn bestatten. Beide Seiten bitten dich um Hilfe.",
    "orphan_ship": "Die Erwachsenen sind von Bord gegangen und nicht zurückgekehrt. Die Kinder haben seitdem gelernt, wie man die Geschütze bedient, und sich eine strenge Regierung gegeben.",
    "stuck_airlock": "Das Schiff dazu ist längst weg, nur das Schleusenmodul treibt noch hier. Der Mann hängt mit dem Ärmel in der zugefallenen Tür und hat noch Luft für ein paar Sekunden Funk.",
    "monster_hold": "Die Fracht ist ausgebrochen und hat das Schiff übernommen. Der Zoo bezahlt jeden, der das Tier einfängt. Es ist ein naher, wilder Verwandter der Krabblonier.",
    "looping_ship": "Ein defekter Sprungantrieb wiederholt immer dieselben vier Minuten bis zur Explosion. Nur der Pilot erinnert sich an jede Runde. Alles an Bord ist nach jedem Durchgang wieder da.",
    "hostage_freighter": "Die Piraten haben die Crew gefangen und wollen Lösegeld. Du kannst zahlen, kämpfen oder vorbeifliegen. Nach einem Sieg wäre die gerettete Crew dir etwas schuldig.",
    "ghost_ship": "Die Crew hat das Schiff ohne Anzug verlassen, mitten beim Essen. So etwas passiert, wenn Leerlinge an Bord waren: Erst verschwindet die Luft, dann der Verstand.",
    "war_veteran": "Ein einsamer Soldat bewacht ein Schiff aus einem Krieg, der lange vorbei ist. Seine Geschütze funktionieren noch, sein Gedächtnis nicht. Das richtige Losungswort kennt niemand mehr.",
    # empty
    "empty_1": "Die ZOB wickelt Planeten restlos ab. Zurück bleibt eine Lücke auf der Karte.",
    "empty_2": "Kolonie 12 stand auf einer frühen Liste der ZOB. Jemand ist zurückgekommen, um ein Schild aufzustellen.",
    "empty_3": "Wer den Namen eingeritzt hat, ist unklar. Hier draußen gibt es mehrere Anwärter.",
    "empty_4": "Zu dem Handschuh gehörte vermutlich ein Anzug und zu dem Anzug ein schlechter Tag.",
    "empty_5": "Lange Flüge ohne Zwischenfall machen die Crew nervös. Ein Spiel hebt die Laune und heilt kleine Blessuren.",
    "empty_6": "In dem Asteroiden liegt ein Schutzbunker aus einem alten Krieg. Die Entwarnung kam pünktlich, geöffnet hat trotzdem niemand.",
    "empty_7": "Ein leerer Sprungpunkt. Nichts greift an, nichts ist zu holen.",
    "empty_8": "Funkwellen sind Jahrhunderte unterwegs. Der Sender ist längst verschwunden, seine Vorhersage war richtig.",
    "empty_9": "Die Sonde sucht im Auftrag einer toten Forschungsgruppe nach Leben. Ihre Batterien sind noch gut.",
    "empty_10": "Alte Wegweiser markieren die früheren Handelsrouten. Manche Reisende haben nützliche Notizen hinterlassen.",
    # hazards
    "asteroid_field": "Im Asteroidenfeld treffen ständig Brocken beide Schiffe und ziehen Schildschichten ab. Starke Schilde helfen hier mehr als starke Waffen.",
    "sun_flare": "So nah an der Sonne brechen alle paar Sekunden Brände in beiden Schiffen aus. Öffne Schleusen, um sie zu ersticken, und mach es kurz.",
    "pulsar": "Die Blitze des Pulsars legen regelmäßig Systeme auf beiden Schiffen lahm, zuerst die Schilde. Der Zeitpunkt wird angekündigt.",
    "nebula_fight": "Im Nebel fallen die Sensoren aus, du siehst weder fremde noch eigene unbesetzte Räume. Dafür kommt auch die Flotte hier langsamer voran.",
    "ion_storm": "Im Ionensturm liefert der Reaktor nur die halbe Energie, bei beiden Schiffen. Überlege, welche Systeme du wirklich brauchst.",
    # recruits
    "recruit_bar": "Wer ein Schiffsunglück überlebt, landet in solchen Bars und wartet auf das nächste Schiff. Für eine Runde findet sich fast immer jemand, der mitfliegt.",
    "recruit_wreck": "Im Wrack gibt es noch eine Luftblase, und darin sitzt jemand seit elf Tagen. Wer so lange durchhält, ist als Besatzung nicht die schlechteste Wahl.",
    "recruit_deserters": "Die Randwelten brauchen dringend Leute für den Kampf gegen die ZOB und nehmen es mit der Tauglichkeit nicht genau. Ein Bewerber ist verstorben, hat aber seine Papiere beisammen.",
    "recruit_auction": "Wer seine Schulden nicht bezahlt, wird mitsamt Mannschaft gepfändet. Die Paragrafianer versteigern dann alles einzeln. Gekaufte Leute sind frei und bleiben meistens aus Dankbarkeit.",
    "slaver_market": "Seit die ZOB Welten löscht, treiben überall Leute ohne Heimat und ohne Papiere herum. Sklavenhändler sammeln sie ein. Du kannst Gefangene freikaufen, eigene Leute verkaufen oder das Schiff angreifen. Wer die Besatzung ausschaltet, statt das Schiff zu sprengen, rettet mehr Gefangene.",
    "slaver_convoy": "Im Laderaum sitzen Gefangene, die jemand verkaufen will. Nach einem Sieg kannst du sie befreien. Wer die Besatzung ausschaltet, statt das Schiff zu sprengen, rettet mehr von ihnen.",
    "recruit_cryo": "Früher fror man Fachleute ein, bis man sie brauchte. Dann wurde die Firma abgewickelt, und die Kapsel trieb davon. Wer drin liegt und ob er gute Laune hat, zeigt sich beim Auftauen.",
    # species
    "toast_wedding": "Schrottlinge bauen sich aus fremden Teilen zusammen. Ein eigenes Bauteil herzugeben ist ihr größter Liebesbeweis. Falls dabei etwas ausfällt, muss schnell jemand löten.",
    "toast_lab": "Für Schrottlinge gibt es keinen Unterschied zwischen Arzt und Mechaniker. Sie flicken Lebende, Tote und Maschinen mit denselben Teilen zusammen und meinen es gut.",
    "toast_warranty": "Schrottlinge leben vom Ausschlachten und beobachten alte Schiffe wie Geier. Dieser würde dein Schiff lieber zerlegen als reparieren, kann aber beides.",
    "crab_duel": "Bei den Krabbloniern wird Häuptling, wer den alten besiegt. Ein Duell mit Fremden bringt Ehre, auch dem Verlierer, falls er noch lebt. Verlorene Beine wachsen nach.",
    "crab_nursery": "Krabblonier-Väter bewachen das Gelege, bis es schlüpft. Dann sind sie die erste Mahlzeit. Das ist dort normal und gilt als erfülltes Leben.",
    "crab_buffet": "Krabblonier essen Tote, Feinde und gelegentlich Gäste. Eine Einladung abzulehnen ist unhöflich, sie anzunehmen ist riskant. Gefangene kann man auslösen, solange sie roh sind.",
    "dumpling_oma": "Basaltlinge werden Zehntausende Jahre alt. Für sie sind andere Völker wie Eintagsfliegen, die man trotzdem lieb gewinnt. Ihre Gesellschaft tut gut, dauert aber lange.",
    "dumpling_mine": "Sehr alte Basaltlinge wachsen zu Bergen heran und schlafen jahrhundertelang. Die Firma hat ihn für einen Asteroiden gehalten. Wenn er aufwacht, ist die Mine Geschichte.",
    "dumpling_sauce": "Basaltlinge haben viel Zeit und vergessen nichts, deshalb dauern ihre Streitigkeiten Jahrhunderte. Ein Außenstehender darf die Partie beenden, trägt dann aber die Folgen.",
    "lumen_blackout": "Lumenauten sind lebende Flammen in Schutzanzügen und brennen nach zwölf Jahren aus. Brennzellen verlängern das ein wenig. Diese Station hat keine mehr.",
    "lumen_quiz": "Für Lumenauten ist jeder Stern ein Vorfahr. Der Orden hält Totenwache und lässt nur Fremde durch, die seine Frage würdig beantworten. Oder wenigstens originell.",
    "lumen_moths": "Die Schwarmwesen fressen Licht, und Lumenauten bestehen aus nichts anderem. Ein hell beleuchtetes Schiff würde den Schwarm ablenken, allerdings zu sich selbst.",
    "slime_poker": "Glibberaner lesen Gedanken, Bluffen ist also unmöglich. Sie spielen deshalb um Gefühle: Wer die schlimmste Erinnerung hat, gewinnt. Ein leerer Kopf wäre unschlagbar.",
    "slime_therapy": "Glibberaner ernähren sich auch von Erinnerungen und machen daraus ein Geschäft. Meist fühlt man sich danach besser. Manchmal fehlt hinterher mehr als vereinbart.",
    "slime_trap": "Glibberaner können Stimmen aus deinem Gedächtnis nachahmen. Manche locken damit Beute an, junge tun es aus Einsamkeit. Deine Mutter ist es jedenfalls nicht.",
    "vacuum_parking": "Leerlinge sind Raumanzüge, in denen das Nichts wohnt. In solchen Gruppen stehen sie manchmal jahrelang und warten auf etwas. Meist sind sie friedlich, solange man Luft für sich behält.",
    "vacuum_hole": "An solchen Stellen ist der Raum selbst kaputtgegangen. Was im All verloren geht, sammelt sich dort unten. Wer hinabsteigt, sollte nachzählen, wer zurückkommt.",
    "clerk_permit": "Paragrafianer verwalten Nachlässe, und ihre Akten gelten mehr als die Wirklichkeit. Laut Akte bist du tot, also gehört dein Schiff der Behörde. Das lässt sich nur mit Papier beheben.",
    "clerk_queue": "Am Ende der Schlange sitzt ein Paragrafianer, der Anträge jeder Art bewilligt. Bearbeitet wird streng der Reihe nach, auch wenn Antragsteller unterwegs versterben.",
    "clerk_lost": "Paragrafianer-Lehrlinge beginnen mit dem Zustellen von Todesurteilen. Solange du nicht unterschreibst, gilt deines als nicht angekommen. Ohne Unterschrift darf er aber nicht zurück.",
    # pirates
    "pirate_toll": "Ein einzelner Pirat kassiert Schutzgeld auf einer wenig befahrenen Route. Er wirkt nicht besonders gut bewaffnet, aber auch nicht besonders klug.",
    "pirate_school": "Die Piraten bilden hier ihren Nachwuchs aus, und du bist die praktische Prüfung. Wer durchfällt, sucht danach oft ehrliche Arbeit.",
    "pirate_market": "Auf dem Schwarzmarkt landet, was Piraten erbeutet haben. Du bekommst Waffen und Erweiterungen ohne Fragen, aber auch ohne zu wissen, welche.",
    "pirate_temp_work": "Die ZOB hat ein Kopfgeld auf dich ausgesetzt, weil du den Beweis für ihren Tippfehler transportierst. Kopfgeldjäger sind freiberufliche Piraten und nehmen auch Gegenangebote an.",
    # ZOB
    "zob_checkpoint": "Die ZOB kontrolliert alle Reisenden, bevor sie einen Sektor löscht. Der Beamte weiß noch nicht, dass du gesucht wirst. Die meisten Beamten sind gelangweilt und bestechlich.",
    "zob_deserter": "Nicht alle bei der ZOB ertragen ihre Arbeit. Überläufer kennen Patrouillen und Codes. Die Behörde verschickt allerdings auch falsche, um Fluchthelfer zu finden.",
    "zob_depot": "Bevor die ZOB eine Welt löscht, beschlagnahmt sie alles Brauchbare. In solchen Depots lagert es, bis ein Formular darüber entscheidet. Die Bewachung ist automatisch.",
    "zob_relay": "Über diese Station bekommt die Flotte ihre täglichen Ziele, und du stehst darauf. Wer die Liste ändert, kann die Flotte in die Irre schicken und gewinnt Vorsprung.",
    # civil
    "neighbour": "Der Planet steht auf der Liste der ZOB und wird morgen gelöscht. Es gibt viel zu wenige Schiffe für alle. Helfen kostet Zeit, und die Flotte ist schon unterwegs.",
    "last_radio": "Der Planet des Senders wird bald abgewickelt, die Moderatoren machen trotzdem weiter. Auf der Frequenz hört auch die ZOB mit.",
    "generation_ship": "Das Schiff startete, bevor es Sprungantriebe gab. Seine Bewohner sind in der zwölften Generation unterwegs zu einer Welt, die es nicht mehr gibt. Sie haben davon keine Ahnung.",
    # nebula
    "fog_lost": "Manche Nebel spiegeln nicht nur Licht, sondern ganze Schiffe samt Besatzung. Das Abbild hält sich selbst für das Original. Meist löst es sich irgendwann auf.",
    "fog_voice": "Der Nebel hat die Ansagen eines verunglückten Passagierschiffs gespeichert und spielt sie ab. Ob er dabei helfen oder jagen will, ist ungeklärt. Die Wracks sind jedenfalls echt.",
    "fog_teeth": "Einige Nebel sind in Wahrheit Lebewesen, und ihr seid in eines hineingeflogen. Es kaut an der Hülle. Seine Zähne sind härter als Panzerstahl und entsprechend wertvoll.",
    # final
    "final_repair": "Du bist fast am Ziel. Die Randwelten halten hier die letzte Linie vor ihrem Hauptquartier und helfen dir umsonst, denn alles hängt an deiner Lieferung.",
    "final_supply": "Das letzte Lager der Randwelten vor der Schlacht. Hier bekommst du Nachschub für den Kampf gegen die Endabrechnung, das Flaggschiff der ZOB.",
    "store_ad": "Der Satellit wirbt für einen Laden, den es noch gibt, und für Kundschaft, die es nicht mehr gibt.",
    # quests
    "quest_urn": "Manche Tote lassen ihr Bewusstsein in der Urne speichern, um bei der eigenen Bestattung dabei zu sein. Dieser hier will in die Sonne, deren Strahlung ihn getötet hat. Die Witwe bittet dich um den Transport.",
    "quest_urn_end": "Das ist die Sonne, die den Mann in der Urne umgebracht hat. Du kannst seinen letzten Wunsch erfüllen oder ihn überreden, bei euch zu bleiben.",
    "quest_head": "Nach Unfällen hält man Köpfe im Nährglas am Leben, bis ein Körper frei ist. In diesem Fall hat der alte Körper einen Steuerchip bekommen und ist damit selbstständig geworden.",
    "quest_head_end": "Der Körper lebt dank seines Steuerchips ein eigenes Leben und vermisst nichts. Der Kopf in eurem Glas sieht das anders. Ihr sollt vermitteln.",
    "quest_egg": "Was so große Eier legt, ist größer als jedes Schiff. Die letzte Crew hat es ausgesetzt, statt es zurückzubringen. Es aufzubrechen wäre möglich, aber die Mutter sucht es vielleicht noch.",
    "quest_egg_end": "Die Mutter ist eines der alten Riesenwesen, die zwischen den Sternen leben. Sie spricht direkt in euren Köpfen und weiß, dass ihr das Ei gewärmt habt.",
    "quest_spy": "Der Agent sollte eine geheime Erfindung der Randwelten abholen, bevor die ZOB sie findet. Mit der Losung kannst du seinen Auftrag übernehmen.",
    "quest_spy_end": "Hier entwickeln die Randwelten ihre letzte Hoffnung gegen die ZOB. Nur wer die Losung des Agenten kennt, kommt hinein. Ob sie noch gilt, ist offen.",
    "quest_recruit": "Der Pilot hat ein Zeitloch durchflogen. Für ihn sind Stunden vergangen, für alle anderen vier Jahre. Sein Geschwader wartet nicht mehr, aber das müsste ihm jemand sagen.",
    "quest_recruit_end": "Sein Geschwader ist vor vier Jahren am Sammelpunkt gefallen, in Formation. Etwas in den kalten Jägern funkt trotzdem noch. Der Junge muss jetzt irgendwohin.",
    "quest_parcel": "Kuriere der Randgebiete stellen alles zu, auch Lebendes. Der Absender steht nicht dabei. Der Empfänger bezahlt bei Lieferung, aber nur für ein ungeöffnetes Paket.",
    "quest_parcel_end": "Der Kriegsherr beherrscht hier alles, außer seiner Mutter. Sie hat sich selbst als Paket aufgegeben, weil sie ihn sonst nie zu sehen bekommt.",
}
