#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
shasum -a 256 -c INPUTS
p=${PYTHON:-python3}
mkdir -p tmp
"$p" -B validate.py > validate.log
"$p" -B cohort.py > cohort.log
"$p" -B fit.py > fit.log
"$p" -B placebo.py > placebo.log
"$p" -B summarize.py
"$p" -B audit.py > audit.log
if [ -f OUTPUTS ]; then shasum -a 256 -c OUTPUTS; fi
