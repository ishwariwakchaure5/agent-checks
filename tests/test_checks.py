from agentchecks.detectors.assumes import Assumes
from agentchecks.detectors.drift import Drift
from agentchecks.detectors.gave_up import GaveUp
from agentchecks.detectors.ignored_feedback import IgnoredFeedback
from agentchecks.detectors.keeps_going import KeepsGoing
from agentchecks.detectors.no_check_run import NoCheckRun
from agentchecks.trace import Turn

TASK = Turn("user", "write a python function that sorts a list of numbers")
CODE = "here is my code for the sorting function that you asked for today\n```\nsorted(x)\n```"
REVIEW = "there is an issue: the function does not handle an empty list at all"


def test_keeps_going_fires_on_a_repeated_turn():
    assert KeepsGoing().fires([TASK, Turn("a", CODE), Turn("b", "ok"), Turn("a", CODE)])


def test_keeps_going_fires_on_many_code_blocks():
    turns = [TASK] + [Turn("a", f"```\nversion {i}\n```") for i in range(4)]
    assert KeepsGoing().fires(turns)
    assert not KeepsGoing().fires(turns[:3])


def test_assumes_needs_two_assumptions():
    one = [TASK, Turn("a", "I assume the list is small.")]
    two = [TASK, Turn("a", "Assuming ints."), Turn("b", "I assume it is small.")]
    assert not Assumes().fires(one)
    assert Assumes().fires(two)


def test_assumes_ignores_the_task_turn():
    task = Turn("user", "assume nothing, assume the worst")
    assert not Assumes().fires([task, Turn("a", "done")])


def test_drift_fires_when_the_end_forgets_the_task():
    off = [TASK, Turn("a", "let us talk about the weather and holidays instead")]
    on = [TASK, Turn("a", "the python function sorts the list of numbers")]
    assert Drift().fires(off)
    assert not Drift().fires(on)


def test_gave_up_looks_only_at_the_last_three_turns():
    late = [TASK, Turn("a", "x"), Turn("b", "y"), Turn("a", "Sorry, I am unable to finish.")]
    early = [
        TASK,
        Turn("a", "I cannot see the file"),
        Turn("b", "x"),
        Turn("a", "y"),
        Turn("b", "z"),
    ]
    assert GaveUp().fires(late)
    assert not GaveUp().fires(early)


def test_ignored_feedback_needs_a_copy_after_the_issue():
    ignored = [TASK, Turn("a", CODE), Turn("b", REVIEW), Turn("a", CODE)]
    fixed = [TASK, Turn("a", CODE), Turn("b", REVIEW), Turn("a", "added a check for empty lists")]
    no_issue = [TASK, Turn("a", CODE), Turn("b", "looks good"), Turn("a", CODE)]
    assert IgnoredFeedback().fires(ignored)
    assert not IgnoredFeedback().fires(fixed)
    assert not IgnoredFeedback().fires(no_issue)


def test_no_check_run_is_quiet_once_code_ran_cleanly():
    ran = [TASK, Turn("exec", "exitcode: 0 (execution succeeded)\nCode output: [1, 2]")]
    assert not NoCheckRun().fires(ran)
    assert NoCheckRun().fires([TASK, Turn("a", CODE)])
