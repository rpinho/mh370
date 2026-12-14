#!/bin/sh
set -eu
export PROJ_NETWORK=OFF PYTHONDONTWRITEBYTECODE=1
GEO=${GEO:-<local>/agy_swarm_1213/mh370_armada_residual_map/.venv/bin/python}
shasum -a 256 -c INPUTS.sha256
"$GEO" terminal.py > terminal.log
"$GEO" recovery.py >/dev/null
"$GEO" link.py > pilot.log
"$GEO" zoom.py >/dev/null
"$GEO" scenarios.py > scenarios.log
"$GEO" verify.py > verify.log
"$GEO" local.py > enclosure.log
if test -e OUTPUTS.sha256; then shasum -a 256 -c OUTPUTS.sha256; fi
