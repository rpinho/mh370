#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
ROOT="${ROOT:-../..}"
export ROOT
RECEIPT="$(pwd)/INPUTS.sha256"
shasum -a 256 -c SHA256SUMS >/dev/null
(cd "$ROOT";shasum -a 256 -c "$RECEIPT") >/dev/null
python timing.py > results.txt
python refine.py > ink.txt
python controls.py > checks.txt
shasum -a 256 -c SHA256SUMS
cat results.txt ink.txt checks.txt
