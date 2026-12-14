#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
shasum -a 256 -c RAW.SHA
python -c "from daily import *; decode(); controls()"
python bounded.py
python challenge.py
python contour.py
python bound.py
python calendar_archive.py
python delta.py
python hatch.py
python windows.py
python verify.py
python selftest.py
shasum -a 256 -c PRODUCTS.SHA
