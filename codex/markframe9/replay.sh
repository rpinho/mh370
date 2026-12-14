#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PROJ_NETWORK=OFF PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
GEO=${GEO:-<local>
shasum -a 256 -c SHA256SUMS
"$GEO" plane.py
"$GEO" audit.py >result.txt
shasum -a 256 -c OUTPUTS
