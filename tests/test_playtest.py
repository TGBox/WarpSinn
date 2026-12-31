"""Complete campaigns played by the balance bot."""

import pytest

from scripts.playtest import Bot


@pytest.mark.parametrize(
    ("ship", "seed"), [("feierabend", 0), ("zwickmuehle_b", 1), ("lichtblick", 2)]
)
def test_bot_finishes_a_campaign(ship: str, seed: int) -> None:
    result = Bot(ship, 0, seed).play()
    assert result["end"] in ("dead", "victory")
    assert result["jumps"] > 3
