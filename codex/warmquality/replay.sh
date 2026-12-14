#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c SHA256SUMS
python3 -B check.py > results.txt
python3 -B quality.py > extra.txt
python3 -B terrain.py > terrain.txt
shasum -a 256 -c SHA256SUMS
