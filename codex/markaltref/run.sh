#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
p=${PYTHON:-python3}
shasum -a 256 -c INPUTS
"$p" -B controls.py > controls.log
"$p" -B scan.py > scan.log
"$p" -B challenge.py > challenge.log
if [ -f OUTPUTS ]; then shasum -a 256 -c OUTPUTS; fi
