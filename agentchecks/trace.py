import ast
import re
from dataclasses import dataclass

from .data import load_records

# AG2 writes one dict per turn, run together with a single space between them
SPLIT = re.compile(r"(?<=\}) (?=\{')")
# MetaGPT writes a timestamped header before each message
HEADER = re.compile(r"^\[\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\] NEW MESSAGES:\s*$", re.MULTILINE)
SPEAKER = re.compile(r"^(\w+):")
# Magentic puts a divider line before each turn
DIVIDER = re.compile(r"^-{10} (.+?) -{10}\s*$", re.MULTILINE)
DASHES = "-" * 80
ENDED = "=== Communication Log Ended"
# ChatDev heads each agent message with a timestamp and an "A<->B on : Phase" tag
CHATDEV = re.compile(r"^\[\d{4}-\d\d-\d\d \d\d:\d\d:\d\d INFO\] ([^:]+): \*\*.+?<->.+? on : ")
STAMP = re.compile(r"^\[\d{4}-\d\d-\d\d \d\d:\d\d:\d\d INFO\]")
PROMPT = "[ChatDev is a software company"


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


def parse_metagpt(text):
    parts = HEADER.split(text)
    if len(parts) < 2 or "CONTENT:" not in parts[0]:
        return None

    head = parts[0].split("CONTENT:", 1)[1]
    turns = [Turn("Human", head.split(DASHES)[0].strip())]
    for block in parts[1:]:
        lines = block.split("\n")
        first = next((j for j, ln in enumerate(lines) if ln.strip()), None)
        if first is None:
            return None
        found = SPEAKER.match(lines[first])
        if not found:
            return None
        body = "\n".join([lines[first][found.end() :]] + lines[first + 1 :])
        turns.append(Turn(found.group(1), body.split(DASHES)[0].split(ENDED)[0].strip()))
    return turns


def parse_magentic(text):
    # [pre-divider noise, name, body, name, body, ...]
    parts = DIVIDER.split(text)
    if len(parts) < 3:
        return None
    return [Turn(n, b.strip()) for n, b in zip(parts[1::2], parts[2::2])]


def drop_prompt(body):
    # the re-emitted role prompt runs from the "[ChatDev ..." line to the next line ending "]"
    start = next((k for k, ln in enumerate(body) if ln.lstrip().startswith(PROMPT)), None)
    if start is None:
        return "\n".join(body).strip()
    close = next((k for k in range(start + 1, len(body)) if body[k].rstrip().endswith("]")), None)
    if close is None:
        return "\n".join(body).strip()
    return "\n".join(body[close + 1 :]).strip()


def parse_chatdev(text):
    lines = text.split("\n")
    heads = [(i, m) for i, ln in enumerate(lines) if (m := CHATDEV.match(ln))]
    if not heads:
        return None
    turns = []
    for i, found in heads:
        end = next((k for k in range(i + 1, len(lines)) if STAMP.match(lines[k])), len(lines))
        turns.append(Turn(found.group(1), drop_prompt(lines[i + 1 : end])))
    return turns


def parse(record):
    if record.system == "AG2":
        return parse_ag2(record.text)
    if record.system == "MetaGPT":
        return parse_metagpt(record.text)
    if record.system == "Magentic":
        return parse_magentic(record.text)
    if record.system == "ChatDev":
        return parse_chatdev(record.text)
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

    first = next((r for r in rows if r.id == 412), None)
    if first:
        print(f"\nfirst 6 turns of record {first.id}:")
        for t in (parse(first) or [])[:6]:
            print(f"  {t.speaker}: {t.text[:80]}")

    second = next((r for r in rows if r.id == 1032), None)
    if second:
        print(f"\nfirst 6 turns of record {second.id}:")
        for t in (parse(second) or [])[:6]:
            print(f"  {t.speaker}: {t.text[:60]} ({len(t.text)})")

    third = next((r for r in rows if r.id == 843), None)
    if third:
        print(f"\nfirst 6 turns of record {third.id}:")
        for t in (parse(third) or [])[:6]:
            print(f"  {t.speaker}: {t.text[:80]}")

    fourth = next((r for r in rows if r.id == 1220), None)
    if fourth:
        print(f"\nfirst 6 turns of record {fourth.id}:")
        for t in (parse(fourth) or [])[:6]:
            print(f"  {t.speaker}: {t.text[:80]}")
