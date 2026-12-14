#!/bin/sh
set -eu
cd "$(dirname "$0")"
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -c "from study import lat, classes; assert len(lat)==21 and len(classes)==12"
python simulate.py
python controls.py
python study.py
git diff --exit-code HEAD -- '*.csv' controls.json
