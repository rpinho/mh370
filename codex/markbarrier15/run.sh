#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
shasum -a 256 -c INPUTS.sha256
py="${PYTHON:-python3}"
mkdir -p tmp
clang++ -O3 -shared -fPIC -std=c++17 edge.cpp -o tmp/edge.so
"$py" -B checks.py > checks.txt
"$py" -B sample.py > sample.txt
"$py" -B stats.py > stats.txt
"$py" -B dense.py > dense.txt
"$py" -B review.py > review.txt
