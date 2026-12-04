from .base import TurnDetector, has_any

# what a successful code run or test run looks like in a trace
RAN_OK = ("exitcode: 0", "execution succeeded", "tests passed", "all tests pass")


class NoCheckRun(TurnDetector):
    """Weak or missing verification: no turn shows code or tests actually running cleanly."""

    name = "no_check_run"
    modes = ("verify.code_3_2", "verify.code_3_3")

    def fires(self, turns):
        for turn in turns:
            if has_any(turn.text.lower(), RAN_OK):
                return False
        return True
