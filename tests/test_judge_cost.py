from agentchecks.data import Record
from agentchecks.judge_cost import call_cost, cost_rows


def test_cost_adds_input_and_output_tokens():
    # 1M tokens in at $2 plus 200 tokens out at $10 per million
    assert abs(call_cost("claude-sonnet-5-5", 1_000_000) - 2.002) < 1e-9


def test_long_haiku_prompts_use_the_higher_price():
    short = call_cost("claude-haiku-5-5", 100_000)
    long = call_cost("claude-haiku-5-5", 100_001)
    assert long > 4 * short


def test_one_row_per_system():
    rows = [Record(0, "A", "x" * 4000, {}), Record(1, "B", "x" * 8000, {})]
    out = cost_rows(rows)
    assert [r["system"] for r in out] == ["A", "B"]
    assert out[0]["median_tokens"] == 2000
