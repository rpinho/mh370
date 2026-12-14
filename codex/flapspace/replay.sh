#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
P=${PYTHON:-../env/bin/python}
shasum -a 256 -c SHA256SUMS >/dev/null
"$P" controls.py >controls.txt & c=$!
"$P" resolution.py & r=$!
"$P" compare.py
"$P" independent.py
wait "$c"; wait "$r"
cat controls.txt
git diff --exit-code -- '*.csv' '*.txt'
