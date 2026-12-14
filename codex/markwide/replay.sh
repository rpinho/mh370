#!/bin/sh
set -eu
cd "$(dirname "$0")"
geo=${GEO:-<local>/agy_swarm_1213/mh370_armada_residual_map/.venv/bin/python}
export PROJ_NETWORK=OFF PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
mkdir -p tmp
clang++ -std=c++17 -Wall -Wextra -O3 -fPIC -shared coarse.cpp -o tmp/coarse.so
"$geo" controls.py
"$geo" sparse.py
shasum -a 256 -c SHA256SUMS
"$geo" scan.py
"$geo" census.py
"$geo" refine.py
"$geo" verify.py
shasum -a 256 -c RESULTS.sha256
