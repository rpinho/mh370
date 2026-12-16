#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
py=${PYTHON:-python3}
src=$1
raw=$2
kml=$3
oi=$4
arm=$5
shift 5
test "$#" = 4
cp geometry.sha256 geometry.expected
"$py" -u native.py "$src" "$@"
"$py" -u terrain.py "$src" "$raw" "$kml" "$oi"
cmp geometry.expected geometry.sha256
"$py" -u combine.py
"$py" -u repeat.py "$src" "$arm" "$kml"
"$py" -u crop.py "$kml" "$raw" "$@"
"$py" -u cell.py
sh replay.sh
