#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
P=${PYTHON:-../env/bin/python}
shasum -a 256 -c SHA256SUMS >/dev/null
"$P" -c 'from broader import extra; d=extra(); assert sorted(x for a in d.values() for x in a)==open("coverage.txt").read().splitlines()' & a=$!
"$P" audit.py & b=$!
"$P" -c 'from get import screening;screening()'
"$P" data.py
"$P" flow.py & j=$!
"$P" robust.py & s=$!
wait "$j";wait "$s"
wait "$a";wait "$b"
"$P" check.py
git diff --exit-code -- '*.csv' '*.txt'
