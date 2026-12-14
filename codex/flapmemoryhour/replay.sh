#!/bin/sh
set -eu
export PYTHONPATH=../../flapcoastref/src/.deps
export PYTHONDONTWRITEBYTECODE=1
PY=${PYTHON:-../../env/bin/python}
"$PY" -c 'from io_gdp import verify; verify()'
"$PY" model.py
"$PY" report.py
"$PY" nulls.py
"$PY" fourfix.py
"$PY" stress.py
"$PY" normal.py
"$PY" lag.py
git diff --exit-code -- '*.csv'
