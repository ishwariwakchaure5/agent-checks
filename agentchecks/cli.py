import argparse
import json
import sys
import time
from pathlib import Path

from .data import MODES, load_records
from .detectors.baselines import FlagAll, Length, RandomRate, TextLength, Turns
from .metrics import per_system
from .report import coverage_table, render, table
from .trace import coverage

DETECTORS = {
    "flag_all": FlagAll,
    "random": RandomRate,
    "length": Length,
    "text_length": TextLength,
    "turns": Turns,
}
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
            scored = per_system(y_true, y_pred, systems)
            for name in scored:
                if name != "pooled" and not d.covers(name):
                    scored[name]["not_parsed"] = True
            results[d.name][mode] = scored
    return results


def main():
    parser = argparse.ArgumentParser(prog="agentchecks")
    sub = parser.add_subparsers(dest="command")
    ev = sub.add_parser("eval", help="run detectors and write results")
    ev.add_argument("--detector", default="baselines", choices=[*DETECTORS, "baselines"])
    ev.add_argument("--holdout", action="store_true", help="score on holdout, not dev")
    sub.add_parser("coverage", help="parser coverage per system")
    args = parser.parse_args()

    if args.command == "coverage":
        rows = coverage(load_records("dev"))
        RESULTS.mkdir(exist_ok=True)
        (RESULTS / "trace_coverage.json").write_text(json.dumps(rows, indent=2))
        text = coverage_table(rows)
        (RESULTS / "trace_coverage.md").write_text(text)
        print(text)
        return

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
