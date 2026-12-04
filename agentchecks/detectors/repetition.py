import re

from .base import TurnDetector

WORD = re.compile(r"\w+")
SHINGLE = 5  # words per shingle
MIN_SHINGLES = 5  # turns shorter than this are too small to compare
SAME = 0.8  # Jaccard overlap at which two turns count as the same step


def shingles(text):
    words = WORD.findall(text.lower())
    return {tuple(words[i : i + SHINGLE]) for i in range(len(words) - SHINGLE + 1)}


def same_step(a, b):
    # a and b are the shingle sets of two turns
    if len(a) < MIN_SHINGLES or len(b) < MIN_SHINGLES:
        return False
    return len(a & b) / len(a | b) >= SAME


def repeated_pairs(turns):
    # number of turn pairs that are near copies of each other
    sets = [shingles(t.text) for t in turns]
    count = 0
    for i in range(len(sets)):
        for j in range(i):
            if same_step(sets[i], sets[j]):
                count += 1
    return count


class Repetition(TurnDetector):
    """Step repetition: fires when any two turns are near copies."""

    name = "repetition"
    modes = ("spec.step_repetition",)

    def fires(self, turns):
        return repeated_pairs(turns) >= 1
