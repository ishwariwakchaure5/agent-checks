from .base import TurnDetector, has_any
from .repetition import same_step, shingles

ISSUE = (
    "issue",
    "bug",
    "incorrect",
    "missing",
    "does not handle",
    "doesn't handle",
    "should be",
    "overlook",
)


class IgnoredFeedback(TurnDetector):
    """Ignored input: someone raises an issue, and later work is a copy of work from before it."""

    name = "ignored_feedback"
    modes = ("align.ignored_input",)

    def fires(self, turns):
        sets = [shingles(t.text) for t in turns]
        for i, turn in enumerate(turns):
            if not has_any(turn.text.lower(), ISSUE):
                continue
            for later in range(i + 1, len(turns)):
                for before in range(i):
                    if same_step(sets[later], sets[before]):
                        return True
        return False
