import argparse
import json
import sys
import time
from pathlib import Path

from .data import MODES, load_records
from .detectors.baselines import FlagAll, Length, RandomRate
from .metrics import per_system
from .report import render, table

DETECTORS = {"flag_all": FlagAll, "random": RandomRate, "length": Length}
RESULTS = Path(__file__).resolve().parent.parent / "results"
SHOW = "verify.code_3_3"


def evaluate(names, holdout=False):
    detectors = [DETECTORS[n]() for n in names]
    dev = load_records("dev")
    for d in detectors:
        d.fit(dev)

    if holdout:
        print("warning: scoring on the holdout split", file=sys.stderr)
        rows = load_records("holdout")
    else:
        rows = dev

    systems = [r.system for r in rows]
    results = {}
    for d in detectors:
        results[d.name] = {}
        for mode in (m.id for m in MODES.values()):
            y_true = [r.labels[mode] for r in rows]
            y_pred = [d.predict(r, mode) for r in rows]
            results[d.name][mode] = per_system(y_true, y_pred, systems)
    return results


def main():
    parser = argparse.ArgumentParser(prog="agentchecks")
    sub = parser.add_subparsers(dest="command")
    ev = sub.add_parser("eval", help="run detectors and write results")
    ev.add_argument("--detector", default="baselines", choices=[*DETECTORS, "baselines"])
    ev.add_argument("--holdout", action="store_true", help="score on holdout, not dev")
    args = parser.parse_args()

    if args.command != "eval":
        print("agentchecks 0.1.0")
        return

    names = list(DETECTORS) if args.detector == "baselines" else [args.detector]
    start = time.time()
    results = evaluate(names, args.holdout)

    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "baselines.json").write_text(json.dumps(results, indent=2))
    (RESULTS / "baselines.md").write_text(render(results))
    print(table(results, SHOW))
    print(f"wrote {RESULTS}/baselines.json and baselines.md in {time.time() - start:.1f}s")
