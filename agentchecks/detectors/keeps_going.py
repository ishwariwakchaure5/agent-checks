from .base import TurnDetector
from .repetition import repeated_pairs

MAX_CODE_BLOCKS = 4  # this many code blocks means the agents kept rewriting


def code_blocks(turns):
    count = 0
    for turn in turns[1:]:
        count += turn.text.count("```") // 2
    return count


class KeepsGoing(TurnDetector):
    """Unaware of termination: the agents loop or keep producing code instead of stopping."""

    name = "keeps_going"
    modes = ("spec.termination_unaware",)

    def fires(self, turns):
        return repeated_pairs(turns) >= 1 or code_blocks(turns) >= MAX_CODE_BLOCKS
