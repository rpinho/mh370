#!/bin/sh
set -eu
export PROJ_NETWORK=OFF PYTHONDONTWRITEBYTECODE=1
PY=${PY:-../../env/bin/python}
shasum -a 256 -c INPUTS
"$PY" sweep.py > sweep.log
"$PY" certify.py --build > certify.log
"$PY" witness.py --build > witness.log
"$PY" controls.py > controls.log
cat certify.log witness.log controls.log
shasum -a 256 -c OUTPUTS
