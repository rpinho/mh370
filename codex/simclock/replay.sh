#!/bin/sh
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
shasum -a 256 -c SHA256SUMS
python3 -B align.py > align.txt
python3 -B fit.py > fit.txt
python3 -B verify.py > verify.txt
python3 -B controls.py > controls.txt
python3 -B energy.py >energy.txt
shasum -a 256 -c SHA256SUMS
