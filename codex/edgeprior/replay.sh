#!/bin/sh
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
shasum -a 256 -c SHA256SUMS
python3 -B geometry.py >geom.txt
python3 -B sim.py >sim.txt
python3 -B bank.py >curve.txt
python3 -B stress.py >stress.txt
shasum -a 256 -c SHA256SUMS
