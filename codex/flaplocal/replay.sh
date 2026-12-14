#!/bin/sh
set -eu
P=${PYTHON:-../../env/bin/python}
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
cc -O2 -fPIC -shared rk.c -o rk.so
"$P" alternative.py & a=$!
"$P" run.py
"$P" score.py
"$P" controls.py >checks.txt
wait "$a"
"$P" verify.py
cat checks.txt
git diff --exit-code -- '*.csv' '*.txt'
