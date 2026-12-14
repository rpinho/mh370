#!/bin/sh
set -eu
export PROJ_NETWORK=OFF PYTHONDONTWRITEBYTECODE=1
PY=${PY:-../../env/bin/python}
shasum -a 256 -c INPUTS
"$PY" radio.py > geometry.log
"$PY" optimize.py
"$PY" kernel.py
"$PY" controls.py > regression.log
cat regression.log
shasum -a 256 -c OUTPUTS
