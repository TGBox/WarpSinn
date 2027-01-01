"""Persistent profile: settings, unlocked ships, high scores and the running campaign."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

from src.core.run import Run
from src.data.awards import AWARDS, Award
from src.data.ships import PLAYER_SHIPS

STARTER = "feierabend"
LAST_SHIP, LAST_SHIP_WINS = "amtsschimmel", 3  # takes victories with several ships

DEFAULT_SETTINGS = {
    "music": 0.55,
    "sound": 0.7,
    "fullscreen": False,
    "shake": True,
    "hints": True,
    "colorblind": False,
    "auto_pause": True,
}


def data_dir() -> Path:
    """User specific folder for saves. ``WARPSINN_HOME`` overrides it."""
    if override := os.environ.get("WARPSINN_HOME"):
        return Path(override)
    if sys.platform == "win32":
        return Path(os.environ.get("APPDATA", Path.home())) / "WarpSinn"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "WarpSinn"
    return Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")) / "warpsinn"


class Profile:
    """Loads and stores everything that outlives a campaign."""

    def __init__(self, folder: Path | None = None) -> None:
        self.folder = folder or data_dir()
        data = self._read("profile.json")
        self.settings: dict[str, Any] = {**DEFAULT_SETTINGS, **data.get("settings", {})}
        self.unlocked: set[str] = {STARTER, *data.get("unlocked", [])}
        self.scores: list[dict[str, Any]] = data.get("scores", [])
        self.awards: set[str] = set(data.get("awards", []))
        self.stats: dict[str, int] = data.get("stats", {})
        # ships that beat the final boss, older profiles only know them from the high scores
        names = {s.name: s.id.removesuffix("_b") for s in PLAYER_SHIPS.values()}
        known = {names.get(s.get("ship", "")) for s in self.scores if s.get("victory")} - {None}
        self.winners: set[str] = set(data.get("winners", known))
        self.tutorial_done: bool = data.get("tutorial_done", False)

    def _read(self, name: str) -> dict[str, Any]:
        try:
            content = json.loads((self.folder / name).read_text(encoding="utf-8"))
            return content if isinstance(content, dict) else {}
        except (OSError, ValueError):
            return {}

    def _write(self, name: str, data: dict[str, Any]) -> None:
        """Writes atomically so that a crash never leaves half a file."""
        try:
            self.folder.mkdir(parents=True, exist_ok=True)
            temporary = self.folder / (name + ".tmp")
            temporary.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            temporary.replace(self.folder / name)
        except OSError:
            pass

    def save(self) -> None:
        self._write(
            "profile.json",
            {
                "settings": self.settings,
                "unlocked": sorted(self.unlocked),
                "scores": self.scores,
                "stats": self.stats,
                "awards": sorted(self.awards),
                "winners": sorted(self.winners),
                "tutorial_done": self.tutorial_done,
            },
        )

    # ---------------------------------------------------------------- campaigns
    @property
    def has_run(self) -> bool:
        return (self.folder / "run.json").is_file()

    def save_run(self, run: Run) -> None:
        self._write("run.json", run.to_dict())

    def load_run(self) -> Run | None:
        data = self._read("run.json")
        try:
            return Run.from_dict(data) if data else None
        except (KeyError, TypeError, ValueError, IndexError, AttributeError):
            return None

    def delete_run(self) -> None:
        (self.folder / "run.json").unlink(missing_ok=True)

    def absorb(self, run: Run) -> list[str]:
        """Takes over unlocks from a campaign and returns the new ones."""
        fresh = [s for s in run.unlocked if s not in self.unlocked]
        if fresh:
            self.unlocked.update(fresh)
            self.save()
        return fresh

    def unlock_hint(self, ship_id: str) -> str:
        """Condition of a locked ship, with the progress where it spans several campaigns."""
        text = PLAYER_SHIPS[ship_id].unlock
        if ship_id == LAST_SHIP:
            text += f" Bisher: {len(self.winners)} von {LAST_SHIP_WINS}."
        return text

    def lock_ships(self) -> None:
        """Starts the collection of ships again. Scores and awards stay."""
        self.unlocked = {STARTER}
        self.winners = set()
        self.save()

    def honor(self, run: Run) -> list[Award]:
        """Hands out awards earned in a campaign and returns the new ones."""
        fresh = [a for a in AWARDS.values() if a.id not in self.awards and a.earned(run)]
        if fresh:
            self.awards.update(a.id for a in fresh)
            run.awards += [a.id for a in fresh]
            self.save()
        return fresh

    def finish_run(self, run: Run) -> list[str]:
        """Stores score and statistics at the end of a campaign."""
        if run.over == "victory":
            self.winners.add(run.ship.definition.id.removesuffix("_b"))
            if len(self.winners) >= LAST_SHIP_WINS and LAST_SHIP not in self.unlocked:
                run.unlocked.append(LAST_SHIP)
        fresh = self.absorb(run)
        self.honor(run)
        self.scores.append(
            {
                "score": run.score,
                "ship": run.ship.name,
                "sector": run.sector_index,
                "victory": run.over == "victory",
                "difficulty": run.difficulty,
            }
        )
        self.scores = sorted(self.scores, key=lambda s: -s["score"])[:10]
        for key in ("ships_destroyed", "jumps", "scrap_total", "crew_lost", "events"):
            self.stats[key] = self.stats.get(key, 0) + getattr(run.tally, key)
        self.stats["runs"] = self.stats.get("runs", 0) + 1
        self.stats["wins"] = self.stats.get("wins", 0) + (run.over == "victory")
        self.delete_run()
        self.save()
        return fresh
