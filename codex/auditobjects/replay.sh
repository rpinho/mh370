#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
py=${PYTHON:-python3}
shasum -a 256 -c inputs.sha256 >/dev/null
mkdir -p out
"$py" transport.py inputs out
"$py" refscore.py inputs out
"$py" check.py
shasum -a 256 -c inputs.sha256 >/dev/null
