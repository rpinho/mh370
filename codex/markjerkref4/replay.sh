#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PROJ_NETWORK=OFF PYTHONDONTWRITEBYTECODE=1
GEO=${GEO:-<local>
shasum -a 256 -c INPUTS
"$GEO" controls.py
"$GEO" run.py 1 4 16
"$GEO" verify.py
shasum -a 256 -c OUTPUTS
