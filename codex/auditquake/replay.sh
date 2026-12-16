#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c inputs.sha256 >/dev/null
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
py=${PYTHON:-python3}
"$py" bearings.py
"$py" control.py check
shasum -a 256 -c tables.sha256

shasum -a 256 -c inputs.sha256 >/dev/null
