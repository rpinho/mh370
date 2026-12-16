#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c inputs.sha256 >/dev/null
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
py=${PYTHON:-python3}
"$py" selftest.py
"$py" score.py
shasum -a 256 -c scoring.sha256
"$py" check.py

shasum -a 256 -c inputs.sha256 >/dev/null
