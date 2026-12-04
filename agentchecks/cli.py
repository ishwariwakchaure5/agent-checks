import argparse
import json
import sys
import time
from pathlib import Path

from .compare import gain_rows
from .data import MODES, load_records
from .detectors.assumes import Assumes
from .detectors.baselines import FlagAll, Length, RandomRate, TextLength, Turns
from .detectors.drift import Drift
from .detectors.gave_up import GaveUp
from .detectors.ignored_feedback import IgnoredFeedback
from .detectors.keeps_going import KeepsGoing
from .detectors.no_check_run import NoCheckRun
from .detectors.repetition import Repetition
from .judge_cost import cost_rows, cost_table
from .metrics import per_system
from .plot import plot
from .report import coverage_table, gain_table, render, table
from .site import build
from .trace import coverage

VERSION = "0.2.0"
DETECTORS = {
    "flag_all": FlagAll,
    "random": RandomRate,
    "length": Length,
    "text_length": TextLength,
    "turns": Turns,
}
# real detectors, each scored only on its own modes, next to these baselines
CHECKS = {
    "repetition": Repetition,
    "keeps_going": KeepsGoing,
    "assumes": Assumes,
    "drift": Drift,
    "ignored_feedback": IgnoredFeedback,
    "gave_up": GaveUp,
    "no_check_run": NoCheckRun,
}
COMPARE = ["flag_all", "length", "turns"]
RESULTS = Path(__file__).resolve().parent.parent / "results"
SHOW = "verify.code_3_3"

ABOUT = "Deterministic detectors for multi-agent failure modes, scored per framework on MAD."
EXAMPLES = """examples:
  python -m agentchecks list                        show every detector and its mode
  python -m agentchecks eval --detector checks      score all detectors on dev
  python -m agentchecks eval --detector repetition  score one detector on dev
  python -m agentchecks cost                        estimated LLM judge cost
  python -m agentchecks plot                        draw the gain heatmap
  python -m agentchecks site                        build the results web page

All results are written to results/. Nothing here reads the holdout split
unless you pass --holdout --confirm-holdout."""


def evaluate(names, holdout=False, modes=None):
    detectors = [(DETECTORS | CHECKS)[n]() for n in names]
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
        for mode in modes or [m.id for m in MODES.values()]:
            if d.modes and mode not in d.modes:
                continue
            y_true = [r.labels[mode] for r in rows]
            y_pred = [d.predict(r, mode) for r in rows]
            scored = per_system(y_true, y_pred, systems)
            for name in scored:
                if name != "pooled" and not d.covers(name):
                    scored[name]["not_parsed"] = True
            results[d.name][mode] = scored
    return results


def save(stem, rows, text):
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f"{stem}.json").write_text(json.dumps(rows, indent=2))
    (RESULTS / f"{stem}.md").write_text(text)


def show_list():
    codes = {mode.id: code for code, mode in MODES.items()}
    print(f"{'detector':18}{'mode':10}what it looks for")
    for name, check in CHECKS.items():
        for mode in check.modes:
            print(f"{name:18}{codes[mode]:10}{check.__doc__}")
    print(f"\nbaselines: {', '.join(DETECTORS)}")


def holdout_is_spent(stem):
    return (RESULTS / f"{stem}.json").exists()


def run_eval(args):
    if args.detector == "checks":
        picked = list(CHECKS)
    elif args.detector in CHECKS:
        picked = [args.detector]
    else:
        picked = []

    if picked:
        modes = sorted({m for name in picked for m in CHECKS[name].modes})
        names, stem = COMPARE + picked, args.detector
    else:
        names = list(DETECTORS) if args.detector == "baselines" else [args.detector]
        modes, stem = None, "baselines"

    if args.holdout:
        stem += "_holdout"
        if not args.confirm_holdout:
            sys.exit("error: the holdout is scored once only. Add --confirm-holdout to do it.")
        if holdout_is_spent(stem):
            sys.exit(f"error: results/{stem}.json already exists. The holdout was already used.")

    start = time.time()
    results = evaluate(names, args.holdout, modes)
    save(stem, results, render(results))
    print(render(results) if modes else table(results, SHOW))

    if picked:
        rows = load_records("holdout" if args.holdout else "dev")
        gains = []
        for name in picked:
            gains += gain_rows(CHECKS[name](), rows)
        save(f"{stem}_gains", gains, gain_table(gains))
        print(gain_table(gains))
    print(f"wrote results for {stem} to {RESULTS} in {time.time() - start:.1f}s")


def build_parser():
    parser = argparse.ArgumentParser(
        prog="agentchecks",
        description=ABOUT,
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--version", action="version", version=f"agentchecks {VERSION}")
    sub = parser.add_subparsers(dest="command", title="commands")

    ev = sub.add_parser("eval", help="score detectors and write tables to results/")
    ev.add_argument(
        "--detector",
        default="baselines",
        choices=[*DETECTORS, *CHECKS, "baselines", "checks"],
        help="one detector, 'checks' for all detectors, or 'baselines' (default)",
    )
    ev.add_argument("--holdout", action="store_true", help="score on the sealed holdout split")
    ev.add_argument("--confirm-holdout", action="store_true", help="needed with --holdout")

    sub.add_parser("list", help="show every detector and the failure mode it targets")
    sub.add_parser("coverage", help="how much of each framework the trace parser can read")
    sub.add_parser("cost", help="estimated LLM judge cost per framework")
    sub.add_parser("plot", help="draw the gain heatmap (needs the plot extra)")
    sub.add_parser("site", help="build the results web page in docs/index.html")
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command == "eval":
            run_eval(args)
        elif args.command == "list":
            show_list()
        elif args.command == "coverage":
            rows = coverage(load_records("dev"))
            save("trace_coverage", rows, coverage_table(rows))
            print(coverage_table(rows))
        elif args.command == "cost":
            rows = cost_rows(load_records("dev"))
            save("judge_cost", rows, cost_table(rows))
            print(cost_table(rows))
        elif args.command == "plot":
            for path in plot(RESULTS / "checks_gains.json", RESULTS):
                print(f"wrote {path}")
        elif args.command == "site":
            page = build(CHECKS, RESULTS, RESULTS.parent / "docs" / "index.html")
            print(f"wrote {page}")
        else:
            parser.print_help()
    except FileNotFoundError as missing:
        sys.exit(f"error: {missing}")
