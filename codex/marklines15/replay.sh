#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PROJ_NETWORK=OFF PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
GEO=${GEO:-<local>/agy_swarm_1213/mh370_armada_residual_map/.venv/bin/python}
mkdir -p tmp
shasum -a 256 -c SHA256SUMS
"$GEO" lattice.py
"$GEO" archive.py
"$GEO" outcomes.py >phase.txt
"$GEO" imagery.py
"$GEO" verify_tracks.py >tracks.txt
"$GEO" withheld.py >>tracks.txt
"$GEO" verify_image.py >images.txt
shasum -a 256 -c OUTPUTS
