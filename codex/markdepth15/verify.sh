#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PROJ_NETWORK=OFF PYTHONDONTWRITEBYTECODE=1
GEO=${GEO:-$LOCAL}
shasum -a 256 -c SHA256SUMS >/dev/null
"$GEO" terrain.py | diff -u out.txt -
"$GEO" stress.py
"$GEO" stability.py
shasum -a 256 -c outputs.sha256
