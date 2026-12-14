#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
PY=${PY:-../env/bin/python}
shasum -a 256 -c SHA256SUMS
"$PY" test.py
"$PY" selectgdp.py
"$PY" flow.py
"$PY" test.py verify
"$PY" score.py
"$PY" paired.py
"$PY" checker.py
"$PY" region.py
"$PY" reliability.py
"$PY" jitter.py
"$PY" extreme.py
