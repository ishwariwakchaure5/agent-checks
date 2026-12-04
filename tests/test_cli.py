import sys

import pytest

from agentchecks import cli, data


def run(monkeypatch, *argv):
    monkeypatch.setattr(sys, "argv", ["agentchecks", *argv])
    cli.main()


def never_load(split):
    raise AssertionError("the holdout guard should stop before any data is loaded")


def test_holdout_needs_confirmation(monkeypatch):
    monkeypatch.setattr(cli, "load_records", never_load)
    with pytest.raises(SystemExit) as stop:
        run(monkeypatch, "eval", "--detector", "repetition", "--holdout")
    assert "--confirm-holdout" in str(stop.value)


def test_holdout_refuses_a_second_run(monkeypatch, tmp_path):
    (tmp_path / "repetition_holdout.json").write_text("{}")
    monkeypatch.setattr(cli, "RESULTS", tmp_path)
    monkeypatch.setattr(cli, "load_records", never_load)
    with pytest.raises(SystemExit) as stop:
        run(monkeypatch, "eval", "--detector", "repetition", "--holdout", "--confirm-holdout")
    assert "already" in str(stop.value)


def test_missing_dataset_gives_a_short_message(monkeypatch, tmp_path):
    monkeypatch.setattr(data, "DATA", tmp_path)
    monkeypatch.setattr(cli, "load_records", data.load_records)
    with pytest.raises(SystemExit) as stop:
        run(monkeypatch, "cost")
    assert "reproduce.sh" in str(stop.value)


def test_list_shows_every_detector(monkeypatch, capsys):
    run(monkeypatch, "list")
    out = capsys.readouterr().out
    for name in cli.CHECKS:
        assert name in out


def test_no_command_prints_help(monkeypatch, capsys):
    run(monkeypatch)
    assert "commands" in capsys.readouterr().out
