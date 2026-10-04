from agentchecks.data import Record
from agentchecks.detectors.baselines import FlagAll, Length


def make(rid, text, label):
    return Record(rid, "a", text, {"m": label})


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
