#!/bin/sh
set -eu
cd "$(dirname "$0")"
unset PYTHONOPTIMIZE
export PROJ_NETWORK=OFF PYTHONDONTWRITEBYTECODE=1
GEO=${GEO:-<local>/agy_swarm_1213/mh370_armada_residual_map/.venv/bin/python}
sh build.sh
"$GEO" validate.py
shasum -a 256 -c SHA256SUMS
"$GEO" scan.py
for mode in base alt; do
  "$GEO" regions.py "$mode"
  "$GEO" extras.py "$mode"
done
"$GEO" native.py
"$GEO" refine.py
"$GEO" boundary.py >boundary.txt
"$GEO" checks.py >checks.txt
shasum -a 256 -c OUTPUTS
