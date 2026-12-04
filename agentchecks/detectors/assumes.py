from .base import TurnDetector

MIN_ASSUMPTIONS = 2


class Assumes(TurnDetector):
    """Fail to ask for clarification: the agents fill gaps with assumptions instead."""

    name = "assumes"
    modes = ("align.no_clarification",)

    def fires(self, turns):
        count = 0
        for turn in turns[1:]:  # the first turn is the task itself
            count += turn.text.lower().count("assum")
        return count >= MIN_ASSUMPTIONS
