"""Small vocabulary for writing events as data."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Outcome:
    """What happens after a choice. ``effects`` is interpreted by the run."""

    text: str
    weight: float = 1.0
    choices: tuple[Choice, ...] = ()
    effects: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Choice:
    """One selectable answer. ``req`` is a requirement such as 'crew:crab' or 'scrap:20'."""

    text: str
    outcomes: tuple[Outcome, ...]
    req: str = ""


@dataclass(frozen=True)
class Event:
    id: str
    text: str
    choices: tuple[Choice, ...]
    kind: str = "neutral"  # neutral, distress, fight, empty, quest, special
    tags: tuple[str, ...] = ()  # sector tags; empty means everywhere
    sectors: tuple[int, int] = (1, 8)
    weight: float = 1.0
    portrait: str = ""  # species shown next to the text
    title: str = ""


def out(
    text: str, weight: float = 1.0, choices: tuple[Choice, ...] | list[Choice] = (), **effects: Any
) -> Outcome:
    return Outcome(text, weight, tuple(choices), effects)


def opt(text: str, *outcomes: Outcome, req: str = "") -> Choice:
    return Choice(text, outcomes, req)


def leave(text: str = "Weiterfliegen.", result: str = "") -> Choice:
    """A choice that simply closes the event."""
    return Choice(text, (Outcome(result),))
