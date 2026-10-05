from agentchecks import cli
from agentchecks.data import MODES, Record
from agentchecks.detectors.base import Detector
from agentchecks.detectors.baselines import FlagAll, Length, TextLength, Turns


def make(rid, text, label):
    return Record(rid, "a", text, {"m": label})


ALICE = "{'content': ['hello', ''], 'role': 'user', 'name': 'alice'}"
BOB = "{'content': [\"it's fine\", ''], 'role': 'assistant', 'name': 'bob'}"


def test_flag_all_predicts_one_for_every_record():
    rows = [make(0, "x", 0), make(1, "x" * 5000, 1)]
    d = FlagAll()
    d.fit(rows)
    assert [d.predict(r, "m") for r in rows] == [1, 1]


def test_length_separates_short_negatives_from_long_positives():
    rows = [
        make(0, "x" * 10, 0),
        make(1, "x" * 20, 0),
        make(2, "x" * 500, 1),
        make(3, "x" * 900, 1),
    ]
    d = Length()
    d.fit(rows)
    assert [d.predict(r, "m") for r in rows] == [0, 0, 1, 1]
    assert 20 <= d.cuts[("a", "m")] < 500


class Spy(Detector):
    name = "spy"

    def __init__(self):
        self.fitted = []
        self.scored = []

    def fit(self, records):
        self.fitted = list(records)

    def score(self, record, mode):
        self.scored.append(record.id)
        return 0.0


def fake_records(ids):
    mode_ids = [m.id for m in MODES.values()]
    rows = []
    for i in ids:
        labels = dict.fromkeys(mode_ids, 0)
        labels[mode_ids[0]] = 1
        labels[mode_ids[-1]] = 1
        rows.append(Record(i, "a", "x" * (10 + i), labels))
    return rows


def test_holdout_is_scored_but_never_fitted(monkeypatch):
    dev = fake_records([0, 1, 2])
    holdout = fake_records([100, 101])
    spy = Spy()
    monkeypatch.setitem(cli.DETECTORS, "spy", lambda: spy)
    monkeypatch.setattr(cli, "load_records", lambda split: dev if split == "dev" else holdout)

    cli.evaluate(["spy"], holdout=True)

    assert [r.id for r in spy.fitted] == [0, 1, 2]
    assert set(spy.scored) == {100, 101}


DASH80 = "-" * 80


def metagpt_log(coder_body):
    return (
        "[2025-03-31 13:01:12] FROM: Human TO: all\nCONTENT:\nbuild it\n" + DASH80 + "\n"
        "\n[2025-03-31 13:01:16] NEW MESSAGES:\n\nSimpleCoder: " + coder_body + "\n" + DASH80 + "\n"
        "\n[2025-03-31 13:01:31] NEW MESSAGES:\n\nSimpleTester: tests\n" + DASH80 + "\n"
    )


def test_parsed_features_on_a_tiny_ag2_record():
    rec = Record(0, "AG2", f"{ALICE} {BOB}", {"m": 1})
    assert Turns().feature(rec) == 2
    # "hello\n" (6) + "it's fine\n" (10)
    assert TextLength().feature(rec) == 16


def test_unparsed_record_scores_zero():
    good = Record(0, "AG2", f"{ALICE} {BOB}", {"m": 1})
    bad = Record(1, "AppWorld", "a flat log with no parser", {"m": 1})
    for cls in (TextLength, Turns):
        det = cls()
        det.fit([good, bad])
        assert det.score(bad, "m") == 0.0
        assert det.covers("AG2") is True
        assert det.covers("AppWorld") is False


def test_constant_turn_count_gives_every_record_the_same_score():
    rows = [Record(i, "MetaGPT", metagpt_log("x" * (10 * (i + 1))), {"m": i % 2}) for i in range(4)]
    det = Turns()
    det.fit(rows)
    assert {len(det.parsed(r)) for r in rows} == {3}
    assert len({det.score(r, "m") for r in rows}) == 1
