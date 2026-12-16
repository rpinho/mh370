#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c inputs.sha256 >/dev/null
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
run() { "${PYTHON:-python3}" "$1.py"; }
run source
run extended
if [ "${1:-}" = --refit ]; then
  run refit
  run extend
  run bridge
fi
for name in scores counts summarize origins confirm report linkcheck paired bench direct stock stocktotals stockcheck validate; do run "$name"; done
shasum -a 256 -c tables.sha256

shasum -a 256 -c inputs.sha256 >/dev/null
