#!/bin/sh
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
shasum -a 256 -c SHA256SUMS
python3 -B fit.py > fit.txt
python3 -B check.py > result.txt
shasum -a 256 -c SHA256SUMS
