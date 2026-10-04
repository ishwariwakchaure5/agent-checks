from agentchecks.trace import parse_ag2, parse_metagpt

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
