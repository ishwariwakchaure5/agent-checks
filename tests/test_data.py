import json

import pytest

from agentchecks import data
from agentchecks.data import DATA, MODES, load_records

# data/ itself is in git for split.json, so guard on the file each test actually reads
needs_data = pytest.mark.skipif(
    not (DATA / "MAD_full_dataset.json").exists(), reason="no MAD_full_dataset.json"
)
needs_split = pytest.mark.skipif(not (DATA / "split.json").exists(), reason="no split.json")


@needs_data
def test_every_mode_has_a_positive_in_dev():
    rows = load_records("dev")
    for code, mode in MODES.items():
        assert any(r.labels[mode.id] for r in rows), f"no dev positives for {code}"


@needs_split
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


CODES = list(MODES)


def row(text, system="a", label=0):
    ann = dict.fromkeys(CODES, label)
    return {"mas_name": system, "trace": {"trajectory": text}, "mast_annotation": ann}


def tiny(tmp_path, monkeypatch, rows, dev_ix, hold_ix):
    (tmp_path / "MAD_full_dataset.json").write_text(json.dumps(rows))
    (tmp_path / "split.json").write_text(json.dumps([dev_ix, hold_ix]))
    monkeypatch.setattr(data, "DATA", tmp_path)


def test_duplicate_in_dev_keeps_lowest_index(tmp_path, monkeypatch):
    rows = [row("same"), row("same"), row("other")]
    # dev order deliberately not sorted, to show the lowest index wins
    tiny(tmp_path, monkeypatch, rows, [1, 0, 2], [])
    assert [r.id for r in load_records("dev")] == [0, 2]


def test_holdout_row_whose_text_is_in_dev_is_dropped(tmp_path, monkeypatch):
    rows = [row("shared"), row("shared"), row("fresh")]
    tiny(tmp_path, monkeypatch, rows, [0], [1, 2])
    assert [r.id for r in load_records("holdout")] == [2]


def test_unannotated_first_copy_does_not_hide_annotated_second(tmp_path, monkeypatch):
    rows = [row("dup"), row("dup", label=1)]
    rows[0]["mast_annotation"] = dict.fromkeys(CODES, None)
    tiny(tmp_path, monkeypatch, rows, [0, 1], [])
    kept = load_records("dev")
    assert [r.id for r in kept] == [1]
    assert all(v == 1 for v in kept[0].labels.values())
