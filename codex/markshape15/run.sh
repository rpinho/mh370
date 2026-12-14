#!/bin/sh
set -eu
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
shasum -a 256 -c INPUTS.sha256
py="${PYTHON:-python3}"
"$py" -B controls.py > controls.txt
"$py" -B analysis.py > main.txt
"$py" -B extra.py > extended.txt
"$py" -B direction.py > direction.txt
"$py" -B edges.py
"$py" -B figure.py
cat controls.txt main.txt extended.txt direction.txt
