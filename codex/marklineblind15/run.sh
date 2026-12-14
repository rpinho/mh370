#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
shasum -a 256 -c INPUTS.sha256
py="${PYTHON:-python3}"
"$py" -B controls.py > controls.txt
"$py" -B analyze.py > signals.txt
"$py" -B band.py > band.txt
"$py" -B phase.py > phase.txt
"$py" -B alias.py > alias.txt
"$py" -B basis.py > basis.txt
"$py" -B summary.py > summary.txt
