import json
from pathlib import Path

from .data import MODES
from .detectors.base import PARSED
from .plot import ROWS

TEMPLATE = Path(__file__).with_name("site_template.html")
PLACEHOLDER = "/*RESULTS*/null"
MIN_WINS = 2  # gains in at least this many frameworks make a useful pre-filter


def verdict(wins):
    if wins >= MIN_WINS:
        return "useful pre-filter"
    return "needs a judge"


def mode_rows(checks, scores, gains):
    # one entry per mode, with every framework cell the page needs
    by_key = {(g["mode"], g["system"]): g for g in gains}
    flag_all = scores["flag_all"]
    out = []
    for code, name in ROWS:
        mode = MODES[code].id
        check = next((c for c in checks.values() if mode in c.modes), None)
        cells = {}
        for system in PARSED:
            gain = by_key.get((mode, system))
            if check is None or gain is None:
                cells[system] = None
                continue
            row = scores[check.name][mode][system]
            cells[system] = {
                "gain": gain["diff"],
                "low": gain["low"],
                "high": gain["high"],
                "real": gain["verdict"] == "gain",
                "f1": row["f1"],
                "precision": row["precision"],
                "recall": row["recall"],
                "positives": row["support"],
                "traces": row["n"],
                "flag_all": flag_all[mode][system]["f1"],
                "ms": gain["ms"],
            }
        wins = sum(1 for c in cells.values() if c and c["real"])
        out.append(
            {
                "code": code,
                "name": name,
                "detector": check.name if check else None,
                "rule": check.__doc__ if check else None,
                "wins": wins,
                "verdict": verdict(wins),
                "cells": cells,
            }
        )
    return out


def build(checks, results_dir, out_file):
    scores = json.loads((results_dir / "checks.json").read_text())
    gains = json.loads((results_dir / "checks_gains.json").read_text())
    costs = json.loads((results_dir / "judge_cost.json").read_text())

    page_data = {
        "systems": list(PARSED),
        "modes": mode_rows(checks, scores, gains),
        "costs": [c for c in costs if c["system"] in PARSED],
    }
    html = TEMPLATE.read_text()
    if PLACEHOLDER not in html:
        raise ValueError(f"{TEMPLATE.name} has no {PLACEHOLDER} placeholder")
    # "<\/" keeps any text in the data from closing the script tag early
    html = html.replace(PLACEHOLDER, json.dumps(page_data).replace("</", "<\\/"))

    out_file.parent.mkdir(exist_ok=True)
    out_file.write_text(html)
    return out_file
