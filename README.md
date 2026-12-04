# agent-checks

Can plain code catch multi-agent failures, or do you need an LLM judge?

Explore the results interactively: **[ishwariwakchaure5.github.io/agent-checks](https://ishwariwakchaure5.github.io/agent-checks/)**

agent-checks is a small Python library of deterministic detectors for agent failure modes, plus the measurement that says where they work. It is scored on the MAD dataset: 1,642 traces from 7 multi-agent frameworks, each labelled with the 14 MAST failure modes. Every number is reported per framework, never pooled, because a failure's base rate changes a lot between frameworks (code 3.3 is 0.24 in AG2 and 0.56 in Magentic) and a pooled score mostly measures which frameworks are in the data.

## Results so far (dev split)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/gains-dark.svg">
  <img alt="Heatmap of each detector's F1 gain over flagging every trace, per failure mode and framework. Most real gains are in AG2; ChatDev has none." src="results/gains-light.svg">
</picture>

- No failure mode is fully solved by cheap code.
- 10 of 30 framework-by-mode cells beat flagging every trace, using a paired bootstrap test.
- Two detectors are worth keeping as cheap pre-filters: step repetition, which has 0.91 precision and 0.82 recall on Magentic, and unaware of termination, which gains in 3 of 4 frameworks.
- 6 of the 10 gains are in AG2. ChatDev has none.
- An LLM judge costs about 140 times more per trace on ChatDev than on AG2 ($46.81 against $0.33 per 1,000 traces for one mode with Claude Haiku 5.5), because 88% of ChatDev's raw text is re-sent prompts.

| mode | gain over flag_all in | verdict |
| --- | --- | --- |
| 1.3 step repetition | AG2, Magentic | useful pre-filter |
| 1.5 unaware of termination | AG2, Magentic, MetaGPT | useful pre-filter |
| 2.2 no clarification | AG2 | needs a judge |
| 2.3 derailment | MetaGPT | needs a judge |
| 2.5 ignored input | none | needs a judge |
| 3.1 premature termination | AG2 | needs a judge |
| 3.2 / 3.3 verification | AG2 | needs a judge |
| 1.1 disobey task | none | needs a judge |
| 2.6 reasoning-action mismatch | none | needs a judge |

Full per-framework tables, what each detector misses, the judge cost comparison and the limits are in [results/results.md](results/results.md).

The holdout split (40% of traces) is sealed. It will be scored once, after the detectors are frozen, and both sets of numbers will be published.

## How it works

1. The loader reads MAD, drops 105 byte-identical duplicate traces, and keeps a fixed 60/40 dev/holdout split (seed 0). Duplicates are removed across the split too, so no holdout trace is a copy of a dev trace.
2. A parser splits AG2, ChatDev, Magentic and MetaGPT traces into turns and strips re-sent role prompts.
3. Each detector is one fixed rule over those turns. Nothing is fitted to the labels.
4. Each detector is compared with flag_all on the same traces, per framework, with a paired bootstrap 95% interval. A gain needs at least +0.05 F1 and an interval above zero.

## Layout

```
agentchecks/
  data.py          loading, dedupe, dev/holdout split
  trace.py         turn parsers for four frameworks
  metrics.py       precision, recall, F1, bootstrap intervals, paired gain test
  detectors/       baselines and one module per failure mode
  compare.py       gain of each detector over flag_all
  judge_cost.py    estimated LLM judge cost per framework
  report.py        markdown tables
results/           generated tables, plus the write-up in results.md
tests/             known-answer tests on hand-written traces
explore/           early one-off analysis scripts
```

## Reproduce

Needs Python 3.10 or newer. No GPU and no API key.

```
git clone https://github.com/ishwariwakchaure5/agent-checks.git
cd agent-checks
./reproduce.sh
```

reproduce.sh downloads the dataset from https://huggingface.co/datasets/mcemri/MAD, checks its SHA-256, runs the tests and rebuilds every dev table in results/. It never loads the holdout split.

Single commands, run from the repo folder:

```
python -m agentchecks list                         # every detector and the mode it targets
python -m agentchecks eval --detector checks       # all detectors against the baselines
python -m agentchecks eval --detector repetition   # one detector
python -m agentchecks eval --detector baselines    # flag_all, random, length, turns
python -m agentchecks coverage                     # how much of each framework parses
python -m agentchecks cost                         # estimated LLM judge cost
python -m agentchecks plot                         # redraw the heatmap (pip install -e ".[plot]")
```

## Reproducibility and safety

- The dataset is downloaded over HTTPS only and checked against a pinned SHA-256 before it is used.
- The holdout split cannot be scored by accident: it needs `--holdout --confirm-holdout`, and the tool refuses to score it a second time.
- The core library has no third-party dependencies. Test tools are pinned, and CI runs on Python 3.10 and 3.13 with a read-only token and actions pinned to exact commits.
- No API keys are needed or stored. The judge cost is estimated from published prices, not measured with paid calls.

## Limits

The labels come from an LLM judge, not people, so the detectors measure agreement with that judge. Codes 3.2 and 3.3 keep neutral ids because the judge prompt and the MAST definitions name them the opposite way round. Three frameworks have too few traces to score.
