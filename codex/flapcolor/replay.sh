#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
P=${PYTHON:-../env/bin/python}
shasum -a 256 -c SHA256SUMS
"$P" paths.py
"$P" controls.py & control=$!
"$P" referee.py & referee=$!
"$P" cross.py & cross=$!
"$P" compare.py >baseline.txt & primary=$!
wait "$control"; wait "$referee"; wait "$cross"; wait "$primary"
cat baseline.txt
git diff --exit-code -- '*.csv' '*.txt'
