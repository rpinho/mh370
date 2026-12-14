#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
shasum -a 256 -c RAW.SHA
python meta.py
python arc.py
python geometry.py
shasum -a 256 -c PRODUCTS.SHA
