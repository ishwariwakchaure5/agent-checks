from agentchecks.trace import parse_ag2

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
