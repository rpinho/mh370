#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
shasum -a 256 -c SHA256SUMS
if [ "$#" -gt 0 ]; then
    python3 -B grab.py "$1"
    shasum -a 256 -c SHA256SUMS
fi
python3 -B controls.py
python3 -B summary.py
python3 -B models.py
python3 -B peercheck.py
python3 -B challenge.py
python3 -B comparator.py
python3 -B verify.py
shasum -a 256 -c SHA256SUMS
