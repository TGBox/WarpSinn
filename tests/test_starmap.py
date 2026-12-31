"""Map generation must always produce a solvable sector."""

import random

import pytest

from src.core.starmap import StarMap, generate, generate_final
from src.data.sectors import SECTORS


@pytest.mark.parametrize("seed", range(40))
def test_exit_is_reachable(seed: int) -> None:
    rng = random.Random(seed)
    for sector in SECTORS.values():
        star_map = generate_final(sector, rng) if sector.kind == "final" else generate(sector, rng)
        assert 2 <= star_map.distance(star_map.current, star_map.exit) <= 12
        assert any(b.kind == "store" for b in star_map.beacons)
        assert all(star_map.distance(0, b.id) < 99 for b in star_map.beacons)


def test_round_trip() -> None:
    star_map = generate(SECTORS["suburb"], random.Random(3))
    assert StarMap.from_dict(star_map.to_dict()).to_dict() == star_map.to_dict()
