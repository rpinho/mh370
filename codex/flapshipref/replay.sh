#!/bin/sh
set -eu
PY=${PYTHON:-../../env/bin/python}
for script in inputs controls solve stress identity turncheck jumpsensitivity
do
 "$PY" -B "$script.py"
done
git diff --exit-code -- '*.csv'
