from agentchecks import cli
from agentchecks.data import Record
from agentchecks.detectors.repetition import Repetition, repeated_pairs
from agentchecks.trace import Turn

PLAN = "first I will open the file then read the config and run the unit tests again"
OTHER = "the answer is forty two because six times seven gives forty two in total here"
MODE = "spec.step_repetition"


def ag2(*turns):
    parts = [f"{{'content': [{text!r}], 'role': 'user', 'name': {who!r}}}" for who, text in turns]
    return Record(0, "AG2", " ".join(parts), {MODE: 0})


def test_two_identical_turns_are_one_repeated_pair():
    turns = [Turn("a", PLAN), Turn("b", OTHER), Turn("a", PLAN)]
    assert repeated_pairs(turns) == 1


def test_different_turns_are_not_repeats():
    assert repeated_pairs([Turn("a", PLAN), Turn("b", OTHER)]) == 0


def test_short_turns_are_never_compared():
    assert repeated_pairs([Turn("a", "ok thanks"), Turn("b", "ok thanks")]) == 0


def test_small_edit_still_counts_as_a_repeat():
    edited = PLAN + " now"
    assert repeated_pairs([Turn("a", PLAN), Turn("a", edited)]) == 1


def test_detector_fires_on_a_looping_trace():
    d = Repetition()
    assert d.predict(ag2(("a", PLAN), ("b", OTHER), ("a", PLAN)), MODE) == 1
    assert d.predict(ag2(("a", PLAN), ("b", OTHER)), MODE) == 0


def test_unparsed_trace_never_fires():
    record = Record(0, "AppWorld", PLAN + "\n" + PLAN, {MODE: 1})
    assert Repetition().predict(record, MODE) == 0
    assert not Repetition().covers("AppWorld")


def test_check_is_scored_only_on_its_own_mode(monkeypatch):
    rows = [ag2(("a", PLAN), ("b", OTHER), ("a", PLAN))]
    monkeypatch.setattr(cli, "load_records", lambda split: rows)
    results = cli.evaluate(["repetition"], modes=sorted(Repetition.modes))
    assert list(results["repetition"]) == [MODE]
