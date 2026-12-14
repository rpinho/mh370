#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PROJ_NETWORK=OFF PYTHONDONTWRITEBYTECODE=1
GEO=${GEO:-<local>/agy_swarm_1213/mh370_armada_residual_map/.venv/bin/python}
shasum -a 256 -c SHA256SUMS >/dev/null
"$GEO" match.py | diff -u expected.txt -
shasum -a 256 -c outputs.sha256
