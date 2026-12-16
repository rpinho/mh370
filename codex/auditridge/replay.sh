#!/bin/sh
set -eu
cd "$(dirname "$0")"
shasum -a 256 -c inputs.sha256 >/dev/null
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 NPROC=${NPROC:-2}
python=${PYTHON:-python3}
case "${1:-tables}" in
 full)
 "$python" c0a_pekeris.py
 "$python" curtin.py
 "$python" curtin.py fine.json
 "$python" m2.py
 "$python" rio.py
 "$python" depth.py ;;
 smoke)
 "$python" c0a_pekeris.py
 "$python" -c 'import curtin as c; c.run(("legacy301.6",1046,5,1)); c.run(("legacy302.36",1046,5,1))' ;;
 tables) ;;
 *) exit 1 ;;
esac
"$python" summary.py

shasum -a 256 -c inputs.sha256 >/dev/null
