#!/bin/sh
set -eu
cd "$(dirname "$0")"
geo=${GEO:-$LOCAL}
export PROJ_NETWORK=OFF PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
mkdir -p tmp
clang++ -std=c++17 -Wall -Wextra -O3 -fPIC -shared coarse.cpp -o tmp/coarse.so
"$geo" controls.py
shasum -a 256 -c SHA256SUMS
"$geo" scan.py
"$geo" census.py
"$geo" refine.py
shasum -a 256 -c RESULTS.sha256
