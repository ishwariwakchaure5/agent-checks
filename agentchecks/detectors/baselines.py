import random
from collections import defaultdict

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


class Length(Detector):
    name = "length"

    # the threshold is tuned on the same records it is scored on in a dev run,
    # so this is an optimistic baseline, not an honest estimate.
    def __init__(self):
        self.cuts = {}

    def fit(self, records):
        groups = defaultdict(list)
        for r in records:
            for mode, label in r.labels.items():
                groups[(r.system, mode)].append((len(r.text), label))
        self.cuts = {k: best_cut(v) for k, v in groups.items()}

    def score(self, record, mode):
        cut = self.cuts.get((record.system, mode), float("inf"))
        return 1.0 if len(record.text) > cut else 0.0
