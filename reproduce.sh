#!/usr/bin/env bash
# Rebuild every dev result in results/ from the raw MAD dataset.
# Never touches the holdout split.
set -euo pipefail
cd "$(dirname "$0")"

URL="https://huggingface.co/datasets/mcemri/MAD/resolve/main/MAD_full_dataset.json"
FILE="data/MAD_full_dataset.json"
SHA="d636ac63dfc1c6af2d312e862f4b7d383b62d3898d431ccd0e7a79d21d85406f"

# sha256 of a file, on macOS or Linux
checksum() {
    if command -v sha256sum > /dev/null; then
        sha256sum "$1" | cut -d' ' -f1
    else
        shasum -a 256 "$1" | cut -d' ' -f1
    fi
}

if [ ! -f "$FILE" ]; then
    echo "downloading the MAD dataset (about 200 MB)"
    # https only, and the file only lands in data/ once its checksum matches
    curl -L --fail --proto '=https' --proto-redir '=https' -o "$FILE.part" "$URL"
    if [ "$(checksum "$FILE.part")" != "$SHA" ]; then
        rm -f "$FILE.part"
        echo "error: the downloaded file does not match the expected checksum" >&2
        exit 1
    fi
    mv "$FILE.part" "$FILE"
fi

echo "checking the dataset is the version these results were built on"
if [ "$(checksum "$FILE")" != "$SHA" ]; then
    echo "error: $FILE is not the version these results were built on" >&2
    echo "delete it and rerun this script to download the right one" >&2
    exit 1
fi

if [ ! -d .venv ]; then
    python3 -m venv .venv
fi
.venv/bin/pip install -q -e ".[dev,plot]"

# run from the repo folder so this works even if the editable install is skipped
run() { PYTHONPATH=. .venv/bin/python -m agentchecks "$@"; }

.venv/bin/python -m pytest -q
run coverage
run eval --detector baselines
run eval --detector checks
run cost
run plot
run site

echo "done. tables are in results/"
