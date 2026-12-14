#!/bin/sh
set -eu
cd "$(dirname "$0")"
geo=${GEO:-<local>/agy_swarm_1213/mh370_armada_residual_map/.venv/bin/python}
export PROJ_NETWORK=OFF PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
shasum -a 256 -c SHA256SUMS
"$geo" run.py
shasum -a 256 -c RESULTS.sha256
