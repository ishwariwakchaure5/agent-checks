#!/usr/bin/env bash
# Rebuild every dev result in results/ from the raw MAD dataset.
# Never touches the holdout split.
set -euo pipefail
cd "$(dirname "$0")"

URL="https://huggingface.co/datasets/mcemri/MAD/resolve/main/MAD_full_dataset.json"
FILE="data/MAD_full_dataset.json"
SHA="d636ac63dfc1c6af2d312e862f4b7d383b62d3898d431ccd0e7a79d21d85406f"

if [ ! -f "$FILE" ]; then
    echo "downloading the MAD dataset (about 200 MB)"
    curl -L --fail -o "$FILE" "$URL"
fi

echo "checking the dataset is the version these results were built on"
echo "$SHA  $FILE" | shasum -a 256 -c -

if [ ! -d .venv ]; then
    python3 -m venv .venv
fi
.venv/bin/pip install -q -e ".[dev]"

# run from the repo folder so this works even if the editable install is skipped
run() { PYTHONPATH=. .venv/bin/python -m agentchecks "$@"; }

.venv/bin/python -m pytest -q
run coverage
run eval --detector baselines
run eval --detector checks
run cost

echo "done. tables are in results/"
