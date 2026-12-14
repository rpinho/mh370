#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
shasum -a 256 -c INPUTS.sha256
py="${PYTHON:-python3}"
"$py" -B checks.py >checks.txt
"$py" -B maps.py >maps.txt
"$py" -B points.py >points.txt
"$py" -B verify.py >verify.txt
"$py" -B index_prior.py >index.txt
"$py" -B repair.py >repair.txt
"$py" -B lookup.py <anchors.csv >anchor_check.csv
