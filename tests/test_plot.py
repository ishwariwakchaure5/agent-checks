from agentchecks.plot import ROWS, grid, label_for


def gain(mode, system, diff, verdict):
    return {"mode": mode, "system": system, "diff": diff, "verdict": verdict}


def test_labels_mark_real_gains_only():
    assert label_for(gain("m", "AG2", 0.21, "gain"), True) == "+0.21 *"
    assert label_for(gain("m", "AG2", -0.3, "no gain"), True) == "-0.30"


def test_empty_cells_say_why():
    assert label_for(None, True) == "n<20"
    assert label_for(None, False) == "no rule"


def test_grid_places_each_gain_in_its_row_and_column():
    cells = grid([gain("spec.step_repetition", "Magentic", 0.14, "gain")])
    assert len(cells) == len(ROWS)
    assert cells[0][2]["diff"] == 0.14  # row 1.3, column Magentic
    assert cells[0][0] is None
