import statistics

# Anthropic API list prices in dollars per million tokens (input, output),
# as published on 2026-11-03. Haiku 5.5 costs more above 100K input tokens.
PRICES = {
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
}
HAIKU_LONG = (0.50, 2.50)
HAIKU_LIMIT = 100_000

CHARS_PER_TOKEN = 4  # rough rule of thumb for English text and code
PROMPT_TOKENS = 1_000  # the mode definition and instructions sent with each trace
ANSWER_TOKENS = 200  # a short verdict with one or two lines of reasoning


def trace_tokens(record):
    return len(record.text) / CHARS_PER_TOKEN + PROMPT_TOKENS


def call_cost(model, tokens_in):
    price_in, price_out = PRICES[model]
    if model == "claude-haiku-5-5" and tokens_in > HAIKU_LIMIT:
        price_in, price_out = HAIKU_LONG
    return (tokens_in * price_in + ANSWER_TOKENS * price_out) / 1_000_000


def cost_rows(records):
    # one row per system: what one judge call per trace costs for 1,000 traces
    out = []
    for system in sorted({r.system for r in records}):
        tokens = [trace_tokens(r) for r in records if r.system == system]
        row = {"system": system, "n": len(tokens), "median_tokens": statistics.median(tokens)}
        for model in PRICES:
            costs = [call_cost(model, t) for t in tokens]
            row[model] = 1000 * sum(costs) / len(costs)
        out.append(row)
    return out


COST_NOTE = (
    "Dollars for one judge call per trace for one failure mode, per 1,000 traces. "
    f"Tokens are estimated as characters / {CHARS_PER_TOKEN} plus {PROMPT_TOKENS} prompt "
    f"tokens in and {ANSWER_TOKENS} tokens out, at Anthropic API list prices of 2026-11-03. "
    "Judging all 10 modes separately costs 10 times this. The deterministic detectors "
    "cost nothing beyond a few milliseconds of laptop time per trace."
)


def cost_table(rows):
    head = ["system", "traces", "median tokens in"] + [f"{m} $/1k" for m in PRICES]
    out = ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)]
    for row in rows:
        cells = [row["system"], str(row["n"]), f"{row['median_tokens']:,.0f}"]
        cells += [f"{row[m]:.2f}" for m in PRICES]
        out.append("| " + " | ".join(cells) + " |")
    out += ["", COST_NOTE, ""]
    return "\n".join(out)
