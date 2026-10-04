import ast
import re
from dataclasses import dataclass

from .data import load_records

# AG2 writes one dict per turn, run together with a single space between them
SPLIT = re.compile(r"(?<=\}) (?=\{')")


@dataclass
class Turn:
    speaker: str
    text: str


def parse_ag2(text):
    if not text.startswith("{"):
        return None
    turns = []
    for piece in SPLIT.split(text):
        try:
            obj = ast.literal_eval(piece)
            turns.append(Turn(obj["name"], "\n".join(obj["content"])))
        except (SyntaxError, ValueError, KeyError, TypeError):
            return None
    return turns


def parse(record):
    if record.system == "AG2":
        return parse_ag2(record.text)
    return None


def usable(record):
    turns = parse(record)
    return bool(turns) and len(turns) >= 2 and len({t.speaker for t in turns}) >= 2


if __name__ == "__main__":
    rows = load_records("dev")
    print(f"{'system':12} {'n':>5} {'parsed':>7} {'percent':>8}")
    for name in sorted({r.system for r in rows}):
        sub = [r for r in rows if r.system == name]
        good = sum(usable(r) for r in sub)
        print(f"{name:12} {len(sub):>5} {good:>7} {good / len(sub) * 100:>7.1f}%")

    target = next((r for r in rows if r.id == 412), None)
    if target:
        print(f"\nfirst 6 turns of record {target.id}:")
        for t in (parse(target) or [])[:6]:
            print(f"  {t.speaker}: {t.text[:80]}")
