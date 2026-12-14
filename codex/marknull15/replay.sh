#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PROJ_NETWORK=OFF PYTHONDONTWRITEBYTECODE=1
GEO=${GEO:-<local>/agy_swarm_1213/mh370_armada_residual_map/.venv/bin/python}
shasum -a 256 -c INPUTS
"$GEO" controls.py
"$GEO" optimizer_checks.py
"$GEO" search.py
"$GEO" witnesses.py
"$GEO" vertical.py
shasum -a 256 -c EXPECTED
