# agent-checks

agent-checks measures how much of an LLM judge's verdict about multi-agent failures plain deterministic code can reproduce. It uses the MAD traces (1,642 traces from 7 agent systems), labelled by an LLM judge with the 14 MAST failure modes. Every number is reported per agent system, because the base rate of a failure mode differs a lot between frameworks (for code 3.3 on dev it is 0.24 in AG2 and 0.56 in Magentic), and a pooled score mostly reflects which frameworks are in the data.

Status: Week 1 of 8 done (loader, metrics, baselines, CI).

## Run

```
git clone https://github.com/ishwariw-ship-it/agent-checks.git
cd agent-checks && python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
# download MAD_full_dataset.json (1,642 rows) from https://huggingface.co/datasets/mcemri/MAD and put it in data/
agentchecks eval --detector baselines
```
