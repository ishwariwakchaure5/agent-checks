from agentchecks.data import Record
from agentchecks.trace import (
    coverage,
    parse_ag2,
    parse_chatdev,
    parse_magentic,
    parse_metagpt,
)

ALICE = "{'content': ['hello', ''], 'role': 'user', 'name': 'alice'}"
BOB = "{'content': [\"it's fine\", ''], 'role': 'assistant', 'name': 'bob'}"
CAROL = "{'content': ['bye'], 'role': 'user', 'name': 'carol'}"


def test_three_dicts_joined_by_one_space():
    turns = parse_ag2(f"{ALICE} {BOB} {CAROL}")
    assert [t.speaker for t in turns] == ["alice", "bob", "carol"]
    assert turns[0].text == "hello\n"
    assert turns[1].text == "it's fine\n"
    assert turns[2].text == "bye"


def test_text_not_starting_with_brace_returns_none():
    assert parse_ag2("instance_id: abc\nproblem_statement: how many gifts?") is None


def test_broken_second_dict_returns_none():
    broken = "{'content': ['x', 'role': 'user', 'name': 'bob'}"
    assert parse_ag2(ALICE + " " + broken) is None


DASH = "-" * 80
LOG = f"""=== MetaGPT Agent Communication Log ===

[2025-03-31 13:01:12] FROM: Human TO: all
ACTION: metagpt.actions.add_requirement.UserRequirement
CONTENT:
write a fibonacci program
{DASH}

[2025-03-31 13:01:16] NEW MESSAGES:

SimpleCoder: 
def f():
    pass
{DASH}

[2025-03-31 13:01:31] NEW MESSAGES:

SimpleTester: 
import pytest
User: hello
{DASH}

[2025-03-31 13:01:39] NEW MESSAGES:

SimpleReviewer: looks fine
{DASH}


=== Communication Log Ended at 2025-03-31 13:01:39 ===
"""


def test_metagpt_requirement_and_three_blocks():
    turns = parse_metagpt(LOG)
    assert [t.speaker for t in turns] == ["Human", "SimpleCoder", "SimpleTester", "SimpleReviewer"]
    assert turns[0].text == "write a fibonacci program"
    assert turns[-1].text == "looks fine"
    assert "-" * 80 not in turns[-1].text
    assert "Communication Log Ended" not in turns[-1].text


def test_user_line_inside_a_block_makes_no_extra_turn():
    turns = parse_metagpt(LOG)
    assert len(turns) == 4
    assert "User: hello" in turns[2].text
    assert turns[2].speaker == "SimpleTester"


def test_no_new_messages_header_returns_none():
    assert parse_metagpt("CONTENT:\nsomething\n" + DASH) is None


MAG = """RUN.SH STARTING
pip install noise
Processing /autogen_python/packages/autogen-core
---------- user ----------
find the book
---------- WebSurfer ----------
Here is a screenshot of the page.
<image>
---------- MagenticOneOrchestrator ----------
try another platform
"""


def test_magentic_normal_case():
    turns = parse_magentic(MAG)
    assert [t.speaker for t in turns] == ["user", "WebSurfer", "MagenticOneOrchestrator"]
    assert turns[0].text == "find the book"
    assert turns[1].text == "Here is a screenshot of the page.\n<image>"
    assert turns[2].text == "try another platform"


def test_magentic_drops_noise_before_first_divider():
    turns = parse_magentic(MAG)
    assert len(turns) == 3
    for t in turns:
        assert "RUN.SH STARTING" not in t.text
        assert "pip install noise" not in t.text


def test_magentic_no_divider_returns_none():
    assert parse_magentic("RUN.SH STARTING\npip install noise\n") is None


def test_magentic_empty_body_stays_empty():
    turns = parse_magentic(
        "noise\n---------- user ----------\n---------- WebSurfer ----------\nhi\n"
    )
    assert [t.speaker for t in turns] == ["user", "WebSurfer"]
    assert turns[0].text == ""
    assert turns[1].text == "hi"


CD = """[2025-13-05 09:42:49 INFO] **[Preprocessing]**

**ChatDev Starts** (1)

[2025-13-05 09:42:51 INFO] Chief Product Officer: **Chief Product Officer<->Chief Executive Officer on : DemandAnalysis, turn 0**

[ChatDev is a software company powered by agents]
You are Chief Executive Officer. blah blah
To complete the task, I will give you instructions.]

the real product answer

[2025-13-05 09:42:51 INFO] flask app.py did not start for online log
[2025-13-05 09:42:52 INFO] Code Reviewer: **Code Reviewer<->Programmer on : CodeReviewComment, turn 0**

[ChatDev is a software company powered by agents]
You are Programmer. blah blah
To complete the task, I will give you instructions.]

the review comment

[2025-13-05 09:42:53 INFO] **[Seminar Conclusion]**:
"""


def test_chatdev_two_turns_with_right_speakers():
    turns = parse_chatdev(CD)
    assert [t.speaker for t in turns] == ["Chief Product Officer", "Code Reviewer"]
    assert turns[0].text == "the real product answer"
    assert turns[1].text == "the review comment"


def test_chatdev_speaker_comes_from_header_not_you_are_line():
    turns = parse_chatdev(CD)
    assert turns[1].speaker == "Code Reviewer"
    assert "Programmer" not in turns[1].speaker


def test_chatdev_role_prompt_is_removed():
    for t in parse_chatdev(CD):
        assert "ChatDev is a software company" not in t.text
        assert "You are" not in t.text
        assert "To complete the task" not in t.text


def test_chatdev_noise_line_is_in_no_body():
    for t in parse_chatdev(CD):
        assert "flask app.py did not start" not in t.text
        assert "Seminar Conclusion" not in t.text


def test_chatdev_no_header_returns_none():
    assert parse_chatdev("[2025-13-05 09:42:49 INFO] **[Preprocessing]**\nnothing here\n") is None


def test_chatdev_empty_message_stays_empty():
    one = (
        "[2025-13-05 09:42:52 INFO] Programmer: **Programmer<->Code Reviewer on : Coding, turn 0**\n"
        "\n[ChatDev is a software company powered by agents]\n"
        "You are Code Reviewer. blah\n"
        "To complete the task, I will give you instructions.]\n"
        "\n"
        "[2025-13-05 09:42:53 INFO] **[Seminar Conclusion]**:\n"
    )
    turns = parse_chatdev(one)
    assert [t.speaker for t in turns] == ["Programmer"]
    assert turns[0].text == ""


def test_coverage_row_values():
    parses = Record(0, "AG2", f"{ALICE} {BOB}", {})
    no_parser = Record(1, "AppWorld", "some flat log text", {})
    rows = {r["system"]: r for r in coverage([parses, no_parser])}

    ag2 = rows["AG2"]
    assert (ag2["n"], ag2["parsed"]) == (1, 1)
    assert (ag2["median"], ag2["low"], ag2["high"]) == (2, 2, 2)
    assert 0.0 < ag2["kept"] < 1.0

    app = rows["AppWorld"]
    assert (app["n"], app["parsed"]) == (1, 0)
    assert app["median"] is None and app["low"] is None
    assert app["kept"] is None
