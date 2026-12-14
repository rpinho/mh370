#!/bin/sh
set -eu
export PROJ_NETWORK=OFF PYTHONDONTWRITEBYTECODE=1
GEO=${GEO:-<local>/agy_swarm_1213/mh370_armada_residual_map/.venv/bin/python}
shasum -a 256 -c INPUTS.sha256
"$GEO" assess.py controls > controls.log
"$GEO" timing.py test > check2.log
"$GEO" assess.py study > results.log
"$GEO" timing.py run > timing.log
"$GEO" example.py > example.log
if test -e OUTPUTS.sha256; then shasum -a 256 -c OUTPUTS.sha256; fi
