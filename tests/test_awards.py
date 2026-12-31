"""Awards: conditions, storage and hand-out during a campaign."""

import pytest

from src.core.profile import Profile
from src.core.run import Run
from src.data.awards import AWARDS


@pytest.mark.parametrize("award", AWARDS.values(), ids=lambda a: a.id)
def test_no_award_for_a_fresh_campaign(award) -> None:
    assert not award.earned(Run("feierabend", seed=1))


def test_awards_are_handed_out_once_and_survive_a_restart(tmp_path) -> None:
    profile, run = Profile(tmp_path), Run("feierabend", seed=1)
    run.tally.ships_destroyed = 1
    assert [a.id for a in profile.honor(run)] == ["first_win"]
    assert profile.honor(run) == []
    assert Profile(tmp_path).awards == {"first_win"}
    assert Run.from_dict(run.to_dict()).awards == ["first_win"]


def test_old_saves_without_awards_still_load() -> None:
    data = Run("feierabend", seed=1).to_dict()
    del data["awards"]
    assert Run.from_dict(data).awards == []


def test_fight_results_are_counted() -> None:
    run = Run("feierabend", seed=1)
    run._start_fight("pirate")
    run.battle.enemy.hull = 0
    run.update(0.1)
    extra = run.tally.extra
    assert extra["quick_win"] == extra["clean_win"] == 1
    assert "low_hull_win" not in extra and "solo_win" not in extra


def test_victory_awards_depend_on_the_difficulty() -> None:
    run = Run("feierabend", difficulty=0, seed=1)
    run.over = "victory"
    earned = {a.id for a in AWARDS.values() if a.earned(run)}
    assert {"victory", "family"} <= earned
    assert not {"victory_normal", "victory_hard"} & earned
