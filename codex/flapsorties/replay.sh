#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python maps.py
python registration.py
python dated.py
python model.py
python checks.py
shasum -a 256 -c SHA256SUMS
