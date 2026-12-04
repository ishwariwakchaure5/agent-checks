from .base import TurnDetector, has_any

GIVE_UP = (
    "unable",
    "cannot",
    "can't",
    "could not",
    "not able",
    "i'm sorry",
    "unfortunately",
)


class GaveUp(TurnDetector):
    """Premature termination: one of the last three turns says the agent could not do it."""

    name = "gave_up"
    modes = ("verify.premature_termination",)

    def fires(self, turns):
        for turn in turns[-3:]:
            if has_any(turn.text.lower(), GIVE_UP):
                return True
        return False
