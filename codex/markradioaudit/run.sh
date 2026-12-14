#!/bin/sh
set -eu
py="${PYTHON:-python3}"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
shasum -a 256 -c INPUTS.sha256
for module in probes gates bounds resolve earliest floors stress witness outline crosscheck
do
    "$py" -B "$module.py"
done > results.txt
cat results.txt
