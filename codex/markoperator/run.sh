#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
shasum -a 256 -c INPUTS.sha256
py="${ENV:-.reg}/bin/python"
"$py" -B measure.py > results.txt
"$py" -B checks.py >> results.txt
"$py" -B evidence.py >> results.txt
cat results.txt
