#!/bin/sh
set -eu
python -B replay.py 0 > a.log &
job=$!
python -B replay.py 1 > b.log
wait "$job"
python -B audit.py > regenerated.json
cmp regenerated.json results.json
python -B lineage.py
git diff --exit-code --quiet lineage.csv
