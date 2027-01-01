"""Settings and handbook, shared by the main menu and the pause window."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from src.ui import theme
from src.ui.widgets import UI

if TYPE_CHECKING:
    from src.main import Game

FRAME = pygame.Rect(360, 110, 1200, 860)
PAGES = (
    (
        "Ziel",
        (
            (
                "Worum geht es?",
                (
                    "Bring den Löschbefehl mit dem Tippfehler durch acht Sektoren zum Hauptquartier der "
                    "Randwelten und besiege dort das Flaggschiff »Die Endabrechnung«. Es hat drei Phasen und "
                    "kein Gewissen."
                ),
            ),
            (
                "Reisen",
                (
                    "Öffne die Karte (M) und klicke auf einen verbundenen Punkt. Die Ausfahrten der Sektoren 2 und 5 bewacht ein Zwischenboss. Jeder Sprung kostet einen "
                    "Treibstoff. Die ZOB-Flotte rückt dabei nach. In roten Gebieten warten Elitekreuzer, die "
                    "keinen Schrott abwerfen."
                ),
            ),
            (
                "Schrott",
                (
                    "Damit bezahlst du alles: Aufrüstungen unter »Schiff« (Tab), Waren und Reparaturen im Laden. Faustregel: Bis Sektor 3 "
                    "sollten die Schilde auf Stufe 4 sein."
                ),
            ),
            (
                "Scheitern",
                (
                    "Gehört dazu. Gestorben wird hier oft. Schiffe schaltest du durch Erfolge frei, auch wenn "
                    "die Reise schlecht endet."
                ),
            ),
        ),
    ),
    (
        "Kampf",
        (
            (
                "Zielen",
                (
                    "Waffe anklicken (oder 1 bis 4), dann den genauen Punkt auf dem Gegner. Der Kreis zeigt Streuung oder Druckwelle, an einer Kreuzung trifft das mehrere Räume. Strahlen brauchen zwei Klicks: "
                    "Start und Richtung. Die meisten Waffen reichen vom Bug aus nur ein Stück weit, Raketen und Bomben überall hin. Ziele bleiben gesetzt, Rechtsklick auf die Waffe löscht sie. Mit Dauerfeuer (V, Strg+Klick für eine) feuert jede Waffe, sobald sie geladen ist. Ohne warten alle auf »Feuer!« (F), Umschalt und die Nummer feuert eine einzelne."
                ),
            ),
            (
                "Schilde",
                (
                    "Jede Schicht schluckt einen Schuss. Erst mit vielen kleinen Schüssen die Schilde leeren, dann mit Strahl oder Laser "
                    "nachlegen. Raketen und Bomben gehen durch, kosten aber Munition. Ionen legen Systeme vorübergehend lahm. "
                    "Jede weitere Person an deinen Schilden gibt eine Schicht dazu, höchstens eine pro Energie. Eine einzelne überzählige Energie lädt schneller."
                ),
            ),
            ("Pause", "Leertaste. Du kannst in der Pause alles befehlen. Nutze sie schamlos."),
            (
                "Entern",
                "Teleporter (T) schickt alle im Teleporterraum hinüber. Stirbt die gegnerische Besatzung, gibt es mehr Beute.",
            ),
            ("Flucht", "Sobald der Antrieb geladen ist, kannst du auch mitten im Kampf springen."),
        ),
    ),
    (
        "Schiff",
        (
            (
                "Energie",
                (
                    "Linksklick auf ein System gibt Energie, Rechtsklick nimmt sie weg. Tasten: A Schilde, S Triebwerke, D Sauerstoff, "
                    "W Krankenstation. Mit Umschalt wird Energie entzogen."
                ),
            ),
            (
                "Besatzung",
                (
                    "Linksklick wählt aus (auch mit Rahmen oder F1 bis F8), Rechtsklick schickt los. Wer an einer Konsole steht, "
                    "verbessert das System und lernt dazu. Enter schickt alle auf ihre Posten."
                ),
            ),
            (
                "Feuer",
                (
                    "Löschen lassen oder Luftschleusen öffnen: ohne Luft kein Feuer. Vorher alle aus dem Raum "
                    "holen. Wirklich alle."
                ),
            ),
            (
                "Hüllenbruch",
                "Zieht Luft, bis jemand ihn flickt. Danach lässt sich das System reparieren.",
            ),
            (
                "Fähigkeiten",
                (
                    "T Teleporter, C Tarnung, H Hacking, G Gedankenkontrolle, B Notbatterie. Drohnen: 5 bis "
                    "7."
                ),
            ),
        ),
    ),
    (
        "Tasten",
        (
            ("Überall", "F11 Vollbild, Esc Menü oder Abbrechen"),
            ("Reise", "M Karte, Tab Schiff, L Laden, F Zeitraffer außerhalb von Kämpfen"),
            (
                "Kampf",
                "Leertaste Pause, 1 bis 4 Waffen, 5 bis 7 Drohnen, V Dauerfeuer, Rechtsklick hebt ein Ziel auf",
            ),
            ("Türen", "Z alle auf, X alle zu. Einzelne Türen und Schleusen anklicken."),
            ("Dialoge", "Zifferntasten wählen Antworten, Leertaste bestätigt »Weiter«"),
        ),
    ),
)


def frame(target: pygame.Surface, title: str) -> None:
    theme.panel(target, FRAME, theme.INK, theme.ACCENT, 250, 26)
    theme.text(target, title, (FRAME.x + 44, FRAME.y + 24), 42, theme.TEXT, "title")


def close_button(ui: UI) -> bool:
    return ui.button(
        pygame.Rect(FRAME.right - 84, FRAME.y + 24, 56, 48), "X", size=24, key=pygame.K_ESCAPE
    )


def draw_settings(app: Game, target: pygame.Surface, ui: UI) -> bool:
    """Returns True when the panel should close."""
    settings = app.profile.settings
    frame(target, "Einstellungen")
    x, y = FRAME.x + 60, FRAME.y + 130
    before = dict(settings)
    for key, label in (("music", "Musik"), ("sound", "Geräusche")):
        theme.text(target, label, (x, y), 28, theme.TEXT, "body", "midleft")
        settings[key] = ui.slider(pygame.Rect(x + 330, y - 9, 560, 18), settings[key])
        theme.text(target, f"{settings[key]:.0%}", (x + 930, y), 26, theme.MUTED, "head", "midleft")
        y += 74
    options = (
        ("fullscreen", "Vollbild (F11)", "Mehr Nichts pro Quadratzentimeter."),
        (
            "auto_pause",
            "Automatische Pause bei Kampfbeginn",
            "Zum Luftholen, solange noch welche da ist.",
        ),
        (
            "shake",
            "Bildblitze bei Treffern",
            "Ausschalten, wenn du empfindlich auf Blitze reagierst.",
        ),
        (
            "hints",
            "Einführung und Tipps",
            "Einschalten zeigt die Einführung bei der nächsten Reise erneut.",
        ),
        ("colorblind", "Blau/Orange statt Grün/Rot", "Bessere Unterscheidung bei Farbsehschwäche."),
    )
    for key, label, hint in options:
        settings[key] = ui.toggle(pygame.Rect(x, y - 22, 1080, 44), label, settings[key])
        theme.text(target, hint, (x, y + 22), 19, theme.DIM)
        y += 86
    if settings != before:
        if settings["fullscreen"] != before["fullscreen"]:
            app.apply_display()
        if settings["hints"] and not before["hints"]:
            app.profile.tutorial_done = False
        theme.set_colorblind(settings["colorblind"])
    _reset_ships(app, target, ui, y)
    if close_button(ui):
        app.profile.save()
        return True
    return False


def _reset_ships(app: Game, target: pygame.Surface, ui: UI, y: int) -> None:
    """Button that locks all ships again. It needs a second click."""
    armed = app.reset_until > ui.time
    if ui.button(
        pygame.Rect(FRAME.x + 60, y - 14, 420, 44),
        "Wirklich? Nochmal klicken" if armed else "Schiffe neu freispielen",
        size=21,
        color=theme.RED if armed else theme.LINE,
        active=armed,
        enabled=len(app.profile.unlocked) > 1,
    ):
        if armed:
            app.profile.lock_ships()
            app.reset_until = 0.0
        else:
            app.reset_until = ui.time + 4
    theme.text(
        target,
        "Sperrt alle Schiffe außer dem ersten. Auszeichnungen und Bestenliste bleiben.",
        (FRAME.x + 500, y - 4),
        19,
        theme.DIM,
    )


class Handbook:
    """Paged help."""

    def __init__(self) -> None:
        self.page = 0

    def draw(self, target: pygame.Surface, ui: UI) -> bool:
        frame(target, "Handbuch für Überlebende")
        for i, (name, _) in enumerate(PAGES):
            if ui.button(
                pygame.Rect(FRAME.x + 44 + i * 206, FRAME.y + 96, 196, 46),
                name,
                active=i == self.page,
                size=24,
            ):
                self.page = i
        y = FRAME.y + 176
        for title, content in PAGES[self.page][1]:
            theme.text(target, title, (FRAME.x + 50, y), 27, theme.ACCENT, "head")
            y += 36
            y += (
                theme.paragraph(
                    target,
                    content,
                    pygame.Rect(FRAME.x + 50, y, FRAME.width - 100, 200),
                    23,
                    theme.TEXT,
                )
                + 20
            )
        return close_button(ui)
