#!/bin/sh
set -eu
export PYTHONPATH="${LIB:-../lib}"
export OPENBLAS_NUM_THREADS=1
P="${PY:-../env/bin/python}"
"$P" -B panel.py > panels.txt & p1=$!
"$P" -B movie.py > movie.txt & p2=$!
wait "$p1"
wait "$p2"
git diff --exit-code -- panels.txt movie.txt
