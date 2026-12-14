#!/bin/sh
set -eu
PY=${PYTHON:-../../env/bin/python}
export PYTHONPATH="${CODECS:-.deps}"
export PYTHONDONTWRITEBYTECODE=1
"$PY" verify.py
"$PY" controls.py
"$PY" freeze.py
"$PY" metrics.py
"$PY" closecheck.py
git diff --exit-code -- '*.csv'
