import re

from ..trace import parse, usable
from .base import Detector

WORD = re.compile(r"\w+")
SHINGLE = 5  # words per shingle
MIN_SHINGLES = 5  # turns shorter than this are too small to compare
SAME = 0.8  # Jaccard overlap at which two turns count as the same step


def shingles(text):
    words = WORD.findall(text.lower())
    return {tuple(words[i : i + SHINGLE]) for i in range(len(words) - SHINGLE + 1)}


def repeated_pairs(turns):
    # number of turn pairs that share at least SAME of their shingles
    sets = [shingles(t.text) for t in turns]
    count = 0
    for i in range(len(sets)):
        for j in range(i):
            a, b = sets[i], sets[j]
            if len(a) < MIN_SHINGLES or len(b) < MIN_SHINGLES:
                continue
            if len(a & b) / len(a | b) >= SAME:
                count += 1
    return count


class Repetition(Detector):
    """Step repetition: fires when any two turns are near copies. Nothing is fitted."""

    name = "repetition"
    modes = ("spec.step_repetition",)

    def covers(self, system):
        return system in ("AG2", "ChatDev", "Magentic", "MetaGPT")

    def score(self, record, mode):
        if not usable(record):
            return 0.0
        return 1.0 if repeated_pairs(parse(record)) >= 1 else 0.0
