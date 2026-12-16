#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c inputs.sha256 >/dev/null
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
py=${PYTHON:-python3}
"$py" identity.py
"$py" compare.py
"$py" bathy.py ../audit02steps/gmrt_314s_326s_high.nc small/bathy_S32_33.tif

shasum -a 256 -c inputs.sha256 >/dev/null
