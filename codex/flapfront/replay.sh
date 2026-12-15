#!/bin/sh
set -eu
P="${PY:-../env/bin/python}"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
"$P" -B pins.py
"$P" -B select_tracks.py | diff - selected.txt
"$P" -B measure.py > measurements.txt & first=$!
"$P" -B linked.py & second=$!
wait "$first"
wait "$second"
"$P" -B controls.py > controls.txt
git diff --exit-code -- '*.csv' measurements.txt controls.txt
