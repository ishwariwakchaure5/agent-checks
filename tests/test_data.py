import json

import pytest

from agentchecks.data import DATA, MODES, load_records

needs_data = pytest.mark.skipif(not DATA.exists(), reason="no data")


@needs_data
def test_every_mode_has_a_positive_in_dev():
    rows = load_records("dev")
    for code, mode in MODES.items():
        assert any(r.labels[mode.id] for r in rows), f"no dev positives for {code}"


@needs_data
def test_dev_and_holdout_do_not_overlap():
    dev_ix, hold_ix = json.loads((DATA / "split.json").read_text())
    assert not set(dev_ix) & set(hold_ix)


def test_bad_split_name_raises():
    with pytest.raises(ValueError):
        load_records("bogus")


def test_modes_are_complete_and_unique():
    assert len(MODES) == 14
    ids = [m.id for m in MODES.values()]
    assert len(set(ids)) == len(ids)
