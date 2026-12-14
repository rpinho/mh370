#!/bin/sh
set -eu
PY=${PY:-../env/bin/python}
export PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c SHA256SUMS
"$PY" referee.py
"$PY" rough.py
"$PY" rays.py
"$PY" blind.py
"$PY" verify.py
"$PY" padding.py
