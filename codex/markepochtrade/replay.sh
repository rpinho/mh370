#!/bin/sh
set -eu
export PROJ_NETWORK=OFF PYTHONDONTWRITEBYTECODE=1
PY=${PY:-../../env/bin/python}
shasum -a 256 -c INPUTS
"$PY" upper.py > scan.log
"$PY" curves.py --build > upper.log
"$PY" lower.py --build > lower.log
"$PY" controls.py > controls.log
cat upper.log lower.log controls.log
shasum -a 256 -c OUTPUTS
