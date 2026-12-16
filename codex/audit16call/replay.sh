#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c inputs.sha256 >/dev/null
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
py=${PYTHON:-python3}
"$py" fit.py
"$py" score.py
"$py" stress.py
"$py" rounded.py
"$py" check.py

shasum -a 256 -c inputs.sha256 >/dev/null
