| system | traces | median tokens in | claude-haiku-5-5 $/1k | claude-sonnet-5-5 $/1k | claude-opus-5-5 $/1k |
| --- | --- | --- | --- | --- | --- |
| AG2 | 375 | 2,082 | 0.33 | 6.64 | 13.28 |
| AppWorld | 16 | 9,738 | 1.34 | 26.71 | 53.42 |
| ChatDev | 153 | 113,388 | 46.81 | 233.27 | 466.54 |
| HyperAgent | 16 | 18,084 | 10.17 | 75.35 | 150.71 |
| Magentic | 116 | 13,199 | 1.75 | 35.08 | 70.16 |
| MetaGPT | 260 | 3,340 | 0.51 | 10.16 | 20.31 |
| OpenManus | 12 | 11,480 | 1.64 | 32.78 | 65.56 |

Dollars for one judge call per trace for one failure mode, per 1,000 traces. Tokens are estimated as characters / 4 plus 1000 prompt tokens in and 200 tokens out, at Anthropic API list prices of 2026-11-03. Judging all 10 modes separately costs 10 times this. The deterministic detectors cost nothing beyond a few milliseconds of laptop time per trace.
