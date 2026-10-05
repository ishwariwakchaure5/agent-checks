import random
from collections import defaultdict

from ..trace import parse, usable
from .base import Detector


class FlagAll(Detector):
    name = "flag_all"

    def score(self, record, mode):
        return 1.0


class RandomRate(Detector):
    name = "random"

    def __init__(self):
        self.rates = {}

    def fit(self, records):
        hits = defaultdict(int)
        total = defaultdict(int)
        for r in records:
            for mode, label in r.labels.items():
                total[(r.system, mode)] += 1
                hits[(r.system, mode)] += label
        self.rates = {k: hits[k] / total[k] for k in total}

    def score(self, record, mode):
        rate = self.rates.get((record.system, mode), 0.0)
        return 1.0 if random.Random(f"{record.id}-{mode}").random() < rate else 0.0


def best_cut(rows):
    # rows is [(length, label)]. Returns the cut with the highest F1 on these rows.
    rows = sorted(rows, reverse=True)
    pos = sum(1 for _, y in rows if y)
    if not pos:
        return float("inf")

    best_f1, best = 0.0, float("inf")
    tp = fp = 0
    for i, (length, y) in enumerate(rows):
        if y:
            tp += 1
        else:
            fp += 1
        if i + 1 < len(rows) and rows[i + 1][0] == length:
            continue  # keep ties on the same side of the cut
        f1 = 2 * tp / (2 * tp + fp + (pos - tp)) if tp else 0.0
        if f1 > best_f1:
            best_f1, best = f1, length - 1
    return best


class Threshold(Detector):
    """Fires when a per-(system, mode) feature is above a cut fitted on dev."""

    # the cut is tuned on the same records it is scored on in a dev run,
    # so these are optimistic baselines, not honest estimates.
    def __init__(self):
        self.cuts = {}
        self.systems = set()

    def feature(self, record):
        raise NotImplementedError

    def rows(self, records):
        return records

    def fit(self, records):
        groups = defaultdict(list)
        for r in self.rows(records):
            for mode, label in r.labels.items():
                groups[(r.system, mode)].append((self.feature(r), label))
        self.cuts = {k: best_cut(v) for k, v in groups.items()}
        self.systems = {system for system, _ in self.cuts}

    def covers(self, system):
        return system in self.systems

    def score(self, record, mode):
        cut = self.cuts.get((record.system, mode), float("inf"))
        return 1.0 if self.feature(record) > cut else 0.0


class Length(Threshold):
    name = "length"

    def feature(self, record):
        return len(record.text)


class ParsedThreshold(Threshold):
    """Same, but the feature comes from parsed turns. Unparsed records never fire."""

    def __init__(self):
        super().__init__()
        self.turns = {}

    def parsed(self, record):
        # every mode asks about the same record, and the long logs are slow to parse
        if record.id not in self.turns:
            self.turns[record.id] = parse(record) if usable(record) else None
        return self.turns[record.id]

    def rows(self, records):
        return [r for r in records if self.parsed(r) is not None]

    def score(self, record, mode):
        if self.parsed(record) is None:
            return 0.0
        return super().score(record, mode)


class TextLength(ParsedThreshold):
    name = "text_length"

    def feature(self, record):
        return sum(len(t.text) for t in self.parsed(record) or [])


class Turns(ParsedThreshold):
    name = "turns"

    def feature(self, record):
        return len(self.parsed(record) or [])
