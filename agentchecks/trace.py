import ast
import re
import statistics
from dataclasses import dataclass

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


def coverage(records):
    # one row per system; None where there is no parser for it
    out = []
    for name in sorted({r.system for r in records}):
        sub = [r for r in records if r.system == name]
        good = [(r, parse(r)) for r in sub if usable(r)]
        row = {"system": name, "n": len(sub), "parsed": len(good)}
        row |= dict.fromkeys(("median", "low", "high", "kept"))
        if good:
            sizes = sorted(len(turns) for _, turns in good)
            raw = sum(len(r.text) for r, _ in good)
            text = sum(len(t.text) for _, turns in good for t in turns)
            row.update(
                median=statistics.median(sizes),
                low=sizes[0],
                high=sizes[-1],
                kept=text / raw if raw else 0.0,
            )
        out.append(row)
    return out
