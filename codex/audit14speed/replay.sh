#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c inputs.sha256 >/dev/null
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
py=${PYTHON:-python3}
if [ "${1:-}" = "--refit" ]; then
  for s in 0 10 5 2.5 1.25; do "$py" fit.py "$s"; done
fi
"$py" analyze.py
"$py" within.py
"$py" event.py
"$py" drop.py
"$py" check.py
shasum -a 256 -c tables.sha256

shasum -a 256 -c inputs.sha256 >/dev/null
