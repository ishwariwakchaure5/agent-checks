import hashlib
import json
import sys
from collections import namedtuple
from dataclasses import dataclass
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

Mode = namedtuple("Mode", "id desc")

# the judge prompt names 3.2 "No or Incorrect Verification" and 3.3 "Weak Verification";
# definitions.txt says the opposite, so these two ids stay neutral until we test it.
MODES = {
    "1.1": Mode("spec.disobey_task", "Disobey Task Specification"),
    "1.2": Mode("spec.disobey_role", "Disobey Role Specification"),
    "1.3": Mode("spec.step_repetition", "Step Repetition"),
    "1.4": Mode("spec.history_loss", "Loss of Conversation History"),
    "1.5": Mode("spec.termination_unaware", "Unaware of Termination Conditions"),
    "2.1": Mode("align.conversation_reset", "Conversation Reset"),
    "2.2": Mode("align.no_clarification", "Fail to Ask for Clarification"),
    "2.3": Mode("align.derailment", "Task Derailment"),
    "2.4": Mode("align.info_withholding", "Information Withholding"),
    "2.5": Mode("align.ignored_input", "Ignored Other Agent's Input"),
    "2.6": Mode("align.reasoning_action_mismatch", "Action-Reasoning Mismatch"),
    "3.1": Mode("verify.premature_termination", "Premature Termination"),
    "3.2": Mode("verify.code_3_2", "disputed, see note above"),
    "3.3": Mode("verify.code_3_3", "disputed, see note above"),
}


@dataclass
class Record:
    id: int
    system: str
    text: str
    labels: dict


def annotated(data, order):
    # the rows of `order` that carry labels, in order
    out = []
    dropped = 0
    for i in order:
        ann = data[i]["mast_annotation"]
        blank = [c for c, v in ann.items() if v is None]
        if len(blank) == len(ann):
            dropped += 1
            continue
        if blank:
            raise ValueError(f"record {i} is part-annotated, missing {blank}")
        labels = {MODES[c].id: int(v) for c, v in ann.items()}
        out.append(Record(i, data[i]["mas_name"], data[i]["trace"]["trajectory"], labels))
    return out, dropped


def text_key(record):
    return hashlib.sha256(record.text.encode()).hexdigest()


def load_records(split="dev"):
    if split not in ("dev", "holdout", "all"):
        raise ValueError(f"split must be dev, holdout or all, got {split!r}")
    if split != "dev":
        print(f"warning: {split} includes holdout rows", file=sys.stderr)

    path = DATA / "MAD_full_dataset.json"
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found. Run ./reproduce.sh, or download MAD_full_dataset.json "
            "from https://huggingface.co/datasets/mcemri/MAD into data/"
        )
    data = json.loads(path.read_text())
    dev_ix, hold_ix = json.loads((DATA / "split.json").read_text())
    both = set(dev_ix) & set(hold_ix)
    if both:
        raise ValueError(f"dev and holdout overlap on {len(both)} indices")
    if sorted(dev_ix + hold_ix) != list(range(len(data))):
        raise ValueError(f"split must cover rows 0..{len(data) - 1} exactly once")
    order = {"dev": dev_ix, "holdout": hold_ix, "all": sorted(dev_ix + hold_ix)}[split]

    rows, dropped = annotated(data, order)
    if dropped:
        print(f"dropped {dropped} unannotated records")

    # a holdout text that also occurs in dev is not a fresh trace, so drop it
    skip = set()
    if split == "holdout":
        dev_rows, _ = annotated(data, dev_ix)
        skip = {text_key(r) for r in dev_rows}

    pairs = [(text_key(r), r) for r in rows]
    lowest = {}
    for key, record in pairs:
        if key not in skip and record.id < lowest.get(key, record.id + 1):
            lowest[key] = record.id

    kept = [r for key, r in pairs if lowest.get(key) == r.id]
    if len(rows) - len(kept):
        print(f"dropped {len(rows) - len(kept)} duplicate copies")
    return kept


if __name__ == "__main__":
    rows = load_records("dev")
    systems = sorted({r.system for r in rows})
    dev_ix, hold_ix = json.loads((DATA / "split.json").read_text())
    print(f"split sizes: dev {len(dev_ix)}, holdout {len(hold_ix)}")
    print(f"dev records: {len(rows)}")
    print("\nrecords per system:")
    for s in systems:
        print(f"  {s:12} {sum(1 for r in rows if r.system == s):>5}")
    print("\npositives per mode per system:")
    print(f"{'mode':35}" + "".join(f"{s[:9]:>11}" for s in systems))
    for code in sorted(MODES):
        mid = MODES[code].id
        cells = "".join(f"{sum(r.labels[mid] for r in rows if r.system == s):>11}" for s in systems)
        print(f"{code} {mid:33}"[:35] + cells)
