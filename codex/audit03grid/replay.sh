#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c inputs.sha256 >/dev/null
export PYTHONDONTWRITEBYTECODE=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for job in own_arc landcheck wave compare pulses network_test between fine validate check; do
 "${PYTHON:-python3}" -u "$job.py"
done
shasum -a 256 -c tables.sha256

shasum -a 256 -c inputs.sha256 >/dev/null
