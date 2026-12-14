#!/bin/sh
set -eu
P=${PYTHON:-../../env/bin/python}
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
shasum -a 256 -c SHA256SUMS >/dev/null
"$P" measure.py
"$P" controls.py & a=$!
"$P" referee.py
wait "$a"
"$P" review.py
git diff --exit-code -- '*.csv'
