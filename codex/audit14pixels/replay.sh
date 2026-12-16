#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c inputs.sha256 >/dev/null
PYTHON=${PYTHON:-python3}
export PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
"$PYTHON" detail.py
"$PYTHON" review.py
"$PYTHON" tests.py
shasum -a 256 -c tables.sha256

shasum -a 256 -c inputs.sha256 >/dev/null
