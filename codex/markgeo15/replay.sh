#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PROJ_NETWORK=OFF PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
GEO=${GEO:-$LOCAL}
sh build.sh
"$GEO" controls.py
shasum -a 256 -c SHA256SUMS
"$GEO" -u scan.py
"$GEO" -u analyze.py
"$GEO" clearance.py
"$GEO" -u narrow.py
"$GEO" overlay.py
"$GEO" audit.py
shasum -a 256 -c OUTPUTS
