# Results: what cheap code catches, and where it gives up

All numbers on this page are on the dev split (948 traces after removing duplicates). The holdout split has not been scored yet. It will be scored once, after the detectors are frozen, and both sets of numbers will be reported side by side.

Every number is per agent framework. Failure base rates differ a lot between frameworks (for code 3.3 it is 0.24 in AG2 and 0.56 in Magentic), so a pooled score mostly measures which frameworks are in the data.

## The question

For each agent failure mode, can a fixed rule in plain Python catch it, or do you need an LLM judge? And what does each option cost?

## Method

- Labels: the 14 MAST failure modes as annotated in MAD_full_dataset.json. 10 modes have enough positives to score. The other four (1.2 disobey role, 1.4 history loss, 2.1 conversation reset, 2.4 information withholding) have under 20 positives in almost every framework, so they are not scored.
- Frameworks scored: AG2, ChatDev, Magentic and MetaGPT. AppWorld, HyperAgent and OpenManus have 12 to 16 dev traces each, which is too few to score.
- Detectors: one fixed rule per mode over parsed turns. No rule is fitted to the labels. Thresholds were picked once, by looking at dev only.
- Comparison: each detector against flagging every trace (flag_all), on the same traces, with a paired bootstrap 95% interval. A detector counts as a gain only when it beats flag_all by at least 0.05 F1 and the interval stays above zero.
- A cell with fewer than 20 positive traces is not reported.

## Headline

- No mode is fully solved by cheap code.
- 10 of 30 framework cells show a real gain over flag_all.
- 6 of those 10 gains are in AG2, the framework whose traces contain clean code-execution output. ChatDev has none: its base rates are high and 88% of its raw text is re-sent prompts.
- Two detectors are worth keeping as cheap pre-filters: step repetition (1.3) and unaware of termination (1.5).
- An LLM judge on ChatDev costs about 140 times more per trace than on AG2, because the judge would read all of that repeated prompt text.

## Per mode

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="gains-dark.svg">
  <img alt="Heatmap of each detector's F1 gain over flagging every trace, per failure mode and framework." src="gains-light.svg">
</picture>

| mode | detector | the rule | gain over flag_all in | verdict |
| --- | --- | --- | --- | --- |
| 1.3 step repetition | repetition | two turns share 80% of their 5-word chunks | AG2, Magentic | useful pre-filter |
| 1.5 unaware of termination | keeps_going | a repeated turn, or 4+ code blocks | AG2, Magentic, MetaGPT | useful pre-filter |
| 2.2 no clarification | assumes | "assum..." appears 2+ times after the task | AG2 | needs a judge |
| 2.3 derailment | drift | under 30% of task words in the last 3 turns | MetaGPT | needs a judge |
| 2.5 ignored input | ignored_feedback | an issue is raised, then older work is repeated | none | needs a judge |
| 3.1 premature termination | gave_up | "unable", "cannot" and similar in the last 3 turns | AG2 | needs a judge |
| 3.2 verification (disputed id) | no_check_run | no turn shows a clean code or test run | AG2 | needs a judge |
| 3.3 verification (disputed id) | no_check_run | same rule | AG2 | needs a judge |
| 1.1 disobey task | none | no rule tried beat flag_all outside AG2 | none | needs a judge |
| 2.6 reasoning-action mismatch | none | no rule tried beat flag_all outside AG2 | none | needs a judge |

## Detector scores

F1 with precision (P) and recall (R). The gain column is F1 minus flag_all F1, with its 95% interval. "*" marks a gain that passes the test above.

| detector | system | P | R | F1 | flag_all F1 | gain |
| --- | --- | --- | --- | --- | --- | --- |
| repetition | AG2 | 0.92 | 0.26 | 0.407 | 0.201 | +0.206 [+0.039, +0.384] * |
| repetition | ChatDev | 0.73 | 0.95 | 0.826 | 0.800 | +0.026 [-0.006, +0.057] |
| repetition | Magentic | 0.91 | 0.82 | 0.862 | 0.718 | +0.144 [+0.059, +0.235] * |
| repetition | MetaGPT | 0.78 | 0.59 | 0.670 | 0.635 | +0.035 [-0.049, +0.116] |
| keeps_going | AG2 | 0.52 | 0.46 | 0.489 | 0.120 | +0.369 [+0.168, +0.539] * |
| keeps_going | ChatDev | 0.57 | 1.00 | 0.725 | 0.725 | +0.000 |
| keeps_going | Magentic | 0.46 | 0.81 | 0.586 | 0.474 | +0.112 [+0.021, +0.201] * |
| keeps_going | MetaGPT | 0.35 | 0.88 | 0.503 | 0.317 | +0.186 [+0.126, +0.239] * |
| assumes | AG2 | 0.45 | 0.30 | 0.364 | 0.162 | +0.202 [+0.039, +0.346] * |
| assumes | Magentic | 0.64 | 0.18 | 0.277 | 0.611 | -0.334 [-0.485, -0.171] |
| assumes | MetaGPT | 0.14 | 0.31 | 0.193 | 0.237 | -0.044 [-0.136, +0.043] |
| drift | AG2 | 0.09 | 0.56 | 0.159 | 0.125 | +0.034 [-0.023, +0.084] |
| drift | ChatDev | 0.63 | 0.25 | 0.354 | 0.622 | -0.267 [-0.398, -0.128] |
| drift | Magentic | 0.32 | 0.34 | 0.329 | 0.464 | -0.135 [-0.284, +0.019] |
| drift | MetaGPT | 0.39 | 0.41 | 0.400 | 0.272 | +0.128 [+0.005, +0.245] * |
| ignored_feedback | AG2 | 0.67 | 0.14 | 0.235 | 0.139 | +0.096 [-0.095, +0.282] |
| ignored_feedback | ChatDev | 0.29 | 0.38 | 0.330 | 0.415 | -0.085 [-0.213, +0.035] |
| ignored_feedback | Magentic | 0.39 | 0.50 | 0.441 | 0.366 | +0.074 [-0.083, +0.222] |
| ignored_feedback | MetaGPT | 0.61 | 0.15 | 0.239 | 0.610 | -0.370 [-0.470, -0.255] |
| gave_up | AG2 | 0.24 | 0.42 | 0.303 | 0.120 | +0.183 [+0.045, +0.316] * |
| gave_up | Magentic | 0.75 | 0.38 | 0.500 | 0.585 | -0.085 [-0.256, +0.077] |
| gave_up | MetaGPT | 0.22 | 0.10 | 0.141 | 0.365 | -0.224 [-0.343, -0.098] |
| no_check_run (3.2) | AG2 | 0.22 | 0.90 | 0.348 | 0.272 | +0.076 [+0.043, +0.107] * |
| no_check_run (3.3) | AG2 | 0.33 | 0.88 | 0.475 | 0.391 | +0.084 [+0.047, +0.117] * |

no_check_run fires on every ChatDev, Magentic and MetaGPT trace, because none of them print a clean run in a form the rule can see, so it scores exactly the same as flag_all there. ChatDev cells for assumes and gave_up are missing because ChatDev has fewer than 20 positives for those modes. Full tables with confidence intervals for every baseline are in [checks.md](checks.md) and [checks_gains.md](checks_gains.md).

## What the detectors miss

- repetition finds only 26% of AG2 repetition failures. When it fires it is right 92% of the time, so it is a good filter but not a full detector. AG2 repetitions are often rephrased rather than copied, and word-chunk overlap cannot see that.
- keeps_going catches most termination failures in ChatDev and MetaGPT, but fires on so many clean traces that its precision is 0.35 to 0.57.
- ignored_feedback, the most specific rule, did worse than the simpler repetition rule on the same mode. Writing a narrower rule does not by itself make it more accurate.
- On 3.3, an earlier word-list detector had a recall ceiling of 0.266, because only 105 of 394 positive traces contain any success-claim phrase at all.

## Cost: cheap code against an LLM judge

Deterministic detectors run in 0.2 to 12 ms per trace on a MacBook Air, with no API key.

An LLM judge making one call per trace for one mode, per 1,000 traces (tokens estimated as characters / 4, plus 1,000 prompt tokens and 200 answer tokens, at Anthropic API list prices of 2026-11-03):

| system | median tokens in | Haiku 5.5 | Sonnet 5.5 | Opus 5.5 |
| --- | --- | --- | --- | --- |
| AG2 | 2,082 | $0.33 | $6.64 | $13.28 |
| ChatDev | 113,388 | $46.81 | $233.27 | $466.54 |
| Magentic | 13,199 | $1.75 | $35.08 | $70.16 |
| MetaGPT | 3,340 | $0.51 | $10.16 | $20.31 |

Judging all 10 modes with separate calls costs 10 times these numbers. Two cheap ways to cut that, both untested here:

1. Strip the re-sent prompts before judging. On ChatDev the parsed turns are 12% of the raw text, so the judge bill there would drop by roughly 8 times.
2. Run the two pre-filters first and send only the traces they flag, or only the ones they do not, to the judge.

The full cost table is in [judge_cost.md](judge_cost.md).

## Limits

- The labels come from an LLM judge, not people. These detectors measure agreement with that judge, not ground truth.
- Codes 3.2 and 3.3 are reported under neutral ids, because the judge prompt and the MAST definitions name them the opposite way round.
- Thresholds were chosen by looking at dev. The holdout run is the honest test of whether they generalise.
- Token counts are estimates (characters / 4), not counts from a tokenizer.
- Three frameworks have too few traces to score at all.
