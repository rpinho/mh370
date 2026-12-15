#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PROJ_NETWORK=OFF PYTHONDONTWRITEBYTECODE=1
GEO=${GEO:-$LOCAL}
shasum -a 256 -c INPUTS
"$GEO" controls.py
"$GEO" validate.py
"$GEO" assess.py
"$GEO" smooth.py
shasum -a 256 -c OUTPUTS
