#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
P="${PY:-../env/bin/python}"
"$P" -B solve.py > solver.txt
"$P" -B classify.py > audit.txt & one=$!
"$P" -B bounds.py > summary.txt & two=$!
"$P" -B repeat.py > repeat.txt
"$P" -B mixture.py > grid.txt
wait "$one"
wait "$two"
git diff --exit-code -- solver.txt audit.txt summary.txt scores.csv full.csv noise.csv acceptance.csv cap.csv repeat.txt grid.txt grid.csv
