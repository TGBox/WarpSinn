# WarpSinn

![Version](https://img.shields.io/badge/version-1.6.0-blue?style=flat)

Ein Weltraum-Roguelike im Geist von FTL, mit viel Galgenhumor. Die Galaxis ist pleite, und die Zentrale Ordnungsbehörde (ZOB)
wickelt sie Stern für Stern ab. Du hast den Löschbefehl, der beweist: Gemeint war eine andere Galaxis. Billionen Leben, ein Tippfehler.

## Umfang
- **8 Sektoren** mit zufälliger Sternenkarte, verfolgender Flotte, Zwischenbossen am Ausgang von Sektor 2 und 5 und einem Endgegner in drei Phasen
- **Echtzeitkampf mit Pause:** Schilde, Energieverteilung, Feuer, Hüllenbrüche, Sauerstoff, Entern, Hacking, Tarnung, Drohnen, Gedankenkontrolle
- **9 Schiffe in je 2 Varianten**, die der Reihe nach durch Herausforderungen freigeschaltet werden, und 8 spielbare Spezies
- Läden, Aufrüstungen, Erfahrung der Besatzung, über 100 Ereignisse mit Spezialantworten, Aufträge
- 27 Auszeichnungen, die über Reisen hinweg erhalten bleiben
- Passt sich dem Monitor an, von 16:9 bis 32:9
- 3 Schwierigkeitsgrade, Einführung, Handbuch, Bestenliste und automatisches Speichern

## Steuerung
| Taste | Wirkung |
| --- | --- |
| Leertaste | Pause |
| 1 bis 4 | Waffe einschalten oder zielen (Strahlwaffen: Start und Richtung klicken) |
| 5 bis 7 | Drohnen |
| F | Im Kampf: alle geladenen Waffen feuern gleichzeitig auf ihr Ziel. Sonst: Zeitraffer |
| Umschalt+1 bis 4 | Nur diese Waffe feuern |
| V, Strg+Klick | Dauerfeuer für alle oder eine Waffe. Ohne laden die Waffen und warten auf F |
| Rechtsklick auf Waffe | Ziel löschen, danach abschalten |
| Links- / Rechtsklick auf System | Energie geben / nehmen (A Schilde, S Triebwerke, D Sauerstoff, W Krankenstation, mit Umschalt weniger) |
| Linksklick, F1 bis F8, Rahmen | Besatzung wählen, Rechtsklick schickt sie los |
| Enter | Alle zurück auf ihre Posten |
| Z / X | Türen öffnen / schließen |
| T, C, H, G, B | Teleporter, Tarnung, Hacking, Gedankenkontrolle, Notbatterie |
| M, Tab, L | Sternenkarte, Schiff, Laden |
| F11, Esc | Vollbild, Menü oder Abbrechen |

## Schnellstart

Voraussetzung: [uv](https://docs.astral.sh/uv/)

```bash
uv sync          # Abhängigkeiten synchronisieren
uv run main      # Spiel starten
uv run test      # Tests ausführen
uv run format    # Code formatieren
uv run lint      # Code prüfen
uv run build     # Standalone-Programm bauen (PyInstaller)
```

Spielstände und Einstellungen liegen unter Windows in `%APPDATA%\WarpSinn`. `WARPSINN_HOME` legt einen anderen Ordner fest.

## Projektstruktur
```
src/
├── main.py       # Fenster, Skalierung, Game-Loop
├── core/         # Spielregeln ohne Pygame: Schiff, Kampf, KI, Karte, Läden, Kampagne, Profil
├── data/         # Inhalte: Schiffe, Waffen, Spezies, Sektoren, Ereignisse
├── ui/           # Zeichnen, Bedienelemente, Effekte, Audio
└── scenes/       # Menü, Hangar, Spielbildschirm und seine Fenster
scripts/
├── art/          # Erzeugt alle Grafiken und Klänge
└── playtest.py   # Bot, der ganze Kampagnen spielt (Balancing)
```

Eigene Inhalte ergänzt du in `src/data`. Grafiken und Klänge entstehen aus Code:

```bash
uv run --with numpy --with scipy --with pillow python -m scripts.art.ships
uv run --with numpy --with scipy --with soundfile python -m scripts.art.audio
uv run python -m scripts.playtest --runs 20 --difficulty 1
```

## Lizenzen
Schriften: Barlow und Chakra Petch (SIL Open Font License, siehe `assets/fonts`). Grafiken und Klänge sind für dieses Projekt erzeugt.
