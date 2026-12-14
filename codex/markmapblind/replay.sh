#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PROJ_NETWORK=OFF PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
geo=${GEO:-<local>/agy_swarm_1213/mh370_armada_residual_map/.venv/bin/python}
pdf=${PDF:-$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3}
shasum -a 256 -c SHA256SUMS
"$pdf" pdf_check.py
"$geo" run.py
"$geo" audit.py
shasum -a 256 -c RESULTS.sha256
